"""Opt in to a rollback-only DDL and bulk insert check in SQL Server tempdb."""

import os, re, uuid
import pytest
from impactgraph_generator.config import load
from impactgraph_generator.pipeline import generate
from impactgraph_generator.sqlserver import ddl, engine, insert_batches, ordered


@pytest.mark.skipif(
    os.getenv("IMPACTGRAPH_SQL_TEST") != "1", reason="SQL Server opt-in"
)
def test_live(tmp_path):
    c = load()
    schema = "ig" + uuid.uuid4().hex
    c["database"].update(database="tempdb", schema=schema)
    c["generation"]["total_records"] = 10000
    c["output"]["directory"] = str(tmp_path / "data")
    generate(c)
    ddl(c, tmp_path)
    db = engine(c)
    with db.connect() as conn:
        transaction = conn.begin()
        try:
            for path in sorted(tmp_path.glob("0[2-5]*.sql")):
                for sql in re.split(r"(?im)^GO\s*$", path.read_text()):
                    if sql.strip():
                        conn.exec_driver_sql(
                            sql.replace("[raw]", f"[{schema}_raw]").replace(
                                "N'raw'", f"N'{schema}_raw'"
                            )
                        )
            insert_batches(c, conn, schema, False)
            insert_batches(c, conn, schema + "_raw", True)
            for s in [schema, schema + "_raw"]:
                assert (
                    sum(
                        conn.exec_driver_sql(
                            f"SELECT COUNT_BIG(*) FROM [{s}].[{t}]"
                        ).scalar()
                        for t in ordered()
                    )
                    == 10000
                )
        finally:
            transaction.rollback()
        assert conn.exec_driver_sql(f"SELECT SCHEMA_ID(N'{schema}')").scalar() is None
    db.dispose()
