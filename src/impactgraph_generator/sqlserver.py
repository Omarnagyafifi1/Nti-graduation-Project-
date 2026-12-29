import os
import json
from .pipeline import digest
from pathlib import Path
import sqlalchemy as sa
from .config import SCHEMA, arrow, check
from .storage import paths, read, raw_schema


def ordered():
    done = set()
    while len(done) < len(SCHEMA):
        ready = [
            t
            for t, x in SCHEMA.items()
            if t not in done and all(not f or f in done for _, _, f in x.values())
        ]
        check(ready, "Cyclic schema")
        yield from ready
        done.update(ready)


DOMAINS = {
    "crm": "crm",
    "cdr": "cdr",
    "inv": "inventory",
    "network": "monitoring",
    "sla": "monitoring",
    "pipeline": "audit",
}


def source_name(table):
    prefix, short = table.split("_", 1)
    local = short if prefix in ("crm", "cdr", "inv") else table
    return f"[{DOMAINS[prefix]}].[{local}]"


def ddl(c, directory="sql"):
    b = c["database"]
    db = b["database"]
    root = Path(directory)
    root.mkdir(exist_ok=True, parents=True)
    scripts = {
        "01_create_database": [
            f"IF DB_ID(N'{db}') IS NULL EXEC(N'CREATE DATABASE [{db}]')"
        ],
        "02_create_schemas": [
            f"IF SCHEMA_ID(N'{s}') IS NULL EXEC(N'CREATE SCHEMA [{s}]')"
            for s in sorted(set(DOMAINS.values()))
        ],
        "03_create_tables": [],
        "04_create_constraints": [],
        "05_create_indexes": [],
    }
    for t in ordered():
        name = source_name(t)
        pk = next(iter(SCHEMA[t]))
        # Preserve source defects for downstream ETL. Only row identity is enforced.
        fields = ",\n  ".join(
            f"[{col}] {typ} " + ("NOT NULL" if col == pk else "NULL")
            for col, (typ, _, _) in SCHEMA[t].items()
        )
        scripts["03_create_tables"].append(f"CREATE TABLE {name} (\n  {fields}\n)")
        scripts["04_create_constraints"].append(
            f"ALTER TABLE {name} ADD CONSTRAINT [PK_{t}] PRIMARY KEY ([{pk}])"
        )
        for col, (_, _, parent) in SCHEMA[t].items():
            if parent:
                scripts["05_create_indexes"].append(
                    f"CREATE INDEX [IX_{t}_{col}] ON {name} ([{col}])"
                )
    for key, items in scripts.items():
        prefix = "USE [master]" if key.startswith("01") else f"USE [{db}]"
        (root / (key + ".sql")).write_text(
            ";\nGO\n".join([prefix] + items) + ";\nGO\n", encoding="utf8"
        )


def engine(c):
    b = c["database"]
    trusted = b["authentication"]["type"] == "windows"
    opts = dict(
        driver=b["driver"],
        Encrypt="yes" if b["encrypt"] else "no",
        TrustServerCertificate="yes" if b["trust_server_certificate"] else "no",
    )
    url = sa.URL.create(
        "mssql+pyodbc",
        username=None if trusted else os.environ["DB_USERNAME"],
        password=None if trusted else os.environ["DB_PASSWORD"],
        host=b["server"],
        database=b["database"],
        query=opts,
    )
    return sa.create_engine(
        url, fast_executemany=True, connect_args={"timeout": b["connection_timeout"]}
    )


def bulk(c):
    # Verify transport integrity only. No filtering, repairs or dependency on clean files.
    manifest_path = Path(c["output"]["directory"]).parent / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf8"))
    for table in SCHEMA:
        path = paths(c, table)[1]
        check(
            digest(path) == manifest["files"]["raw/" + table]["sha256"],
            f"Source file changed: {path}",
        )
    db = engine(c)
    try:
        with db.begin() as conn:
            insert_batches(c, conn)
    except sa.exc.DBAPIError as exc:
        raise RuntimeError(
            "Load rolled back. Files preserved. Check constraints, credentials and disk space. For Express 10 GB capacity errors use an appropriately licensed larger edition."
        ) from exc
    finally:
        db.dispose()


def insert_batches(c, conn):
    for table in ordered():
        fields = raw_schema(arrow(table))
        path = paths(c, table)[1]
        columns = ", ".join("[" + k + "]" for k in fields.names)
        placeholders = ", ".join("?" for _ in fields)
        sql = f"INSERT INTO {source_name(table)} ({columns}) VALUES ({placeholders})"
        for batch in read(path, fields, c["generation"]["batch_size"]):
            conn.exec_driver_sql(
                sql, list(zip(*(v.to_pylist() for v in batch.columns)))
            )
