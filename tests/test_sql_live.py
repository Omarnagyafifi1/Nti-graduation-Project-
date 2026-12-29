"""Exercise source and staging DDL inside an isolated rollback-only tempdb transaction."""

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
    schemas = set(DOMAINS.values()) | {"raw", "rejected", "validated"}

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
            for path in sorted(tmp_path.glob("0[2-7]*.sql")):
                for sql in re.split(r"(?im)^GO\s*$", path.read_text()):
                    if sql.strip() and not sql.strip().startswith("USE "):
                        test.exec_driver_sql(sql)
            for raw in (False, True):
                insert_batches(c, test, raw)
            for schema, expected in [
                ("source", 10000),
                ("raw", 10000),
                ("rejected", 3000),
                ("validated", 7000),
            ]:
                tables = [
                    source_name(t) if schema == "source" else f"[{schema}].[{t}]"
                    for t in ordered()
                ]
                assert (
                    sum(
                        test.exec_driver_sql(
                            f"SELECT COUNT_BIG(*) FROM {name}"
                        ).scalar()
                        for name in tables
                    )
                    == expected
                )
            assert (
                test.exec_driver_sql(
                    "SELECT COUNT(*) FROM [cdr].[call_records] r JOIN [crm].[customers] c ON c.customer_id=r.customer_id JOIN [inventory].[towers] t ON r.tower_id=t.tower_id WHERE c.phone_number=r.originating_msisdn"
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
