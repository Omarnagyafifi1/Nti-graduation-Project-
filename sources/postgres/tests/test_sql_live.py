"""Exercise source DDL inside an isolated rollback-only tempdb transaction."""

import os, re, uuid
import pytest
from impactgraph_generator.config import load
from impactgraph_generator.pipeline import generate
from impactgraph_generator.sqlserver import (
    ddl,
    engine,
    insert_batches,
    ordered,
    source_name,
    DOMAINS,
)


@pytest.mark.skipif(
    os.getenv("IMPACTGRAPH_SQL_TEST") != "1", reason="SQL Server opt-in"
)
def test_live(tmp_path):
    c = load()
    prefix = "ig" + uuid.uuid4().hex + "_"
    c["generation"]["total_records"] = 10000
    c["output"]["directory"] = str(tmp_path / "data")
    generate(c)
    ddl(c, tmp_path)
    c["database"]["database"] = "tempdb"
    db = engine(c)
    schemas = set(DOMAINS.values())

    class Isolated:
        def exec_driver_sql(self, sql, *args):
            for name in schemas:
                sql = sql.replace(f"[{name}]", f"[{prefix}{name}]").replace(
                    f"N'{name}'", f"N'{prefix}{name}'"
                )
            return conn.exec_driver_sql(sql, *args)

    with db.connect() as conn:
        transaction = conn.begin()
        try:
            test = Isolated()
            for path in sorted(tmp_path.glob("0[2-5]*.sql")):
                for sql in re.split(r"(?im)^GO\s*$", path.read_text()):
                    if sql.strip() and not sql.strip().startswith("USE "):
                        test.exec_driver_sql(sql)
            insert_batches(c, test)
            assert (
                sum(
                    test.exec_driver_sql(
                        f"SELECT COUNT_BIG(*) FROM {source_name(t)}"
                    ).scalar()
                    for t in ordered()
                )
                == 10000
            )
            for condition in [
                "customer_id < 0",
                "call_status IS NULL",
                "call_end_time < call_start_time",
                "originating_msisdn LIKE '019%'",
            ]:
                assert (
                    test.exec_driver_sql(
                        f"SELECT COUNT(*) FROM [cdr].[call_records] WHERE {condition}"
                    ).scalar()
                    > 0
                )
        finally:
            transaction.rollback()
        for name in schemas:
            assert (
                conn.exec_driver_sql(f"SELECT SCHEMA_ID(N'{prefix}{name}')").scalar()
                is None
            )
    db.dispose()
