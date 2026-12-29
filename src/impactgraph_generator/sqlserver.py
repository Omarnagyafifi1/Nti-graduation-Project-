import os, re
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


def ddl(c, directory="sql"):
    b = c["database"]
    db = b["database"]
    schema = b["schema"]
    check(schema.lower() != "raw", "Reserve raw schema for ingestion")
    root = Path(directory)
    root.mkdir(exist_ok=True, parents=True)
    scripts = {
        "01_create_database": [
            f"IF DB_ID(N'{db}') IS NULL EXEC(N'CREATE DATABASE [{db}]')"
        ],
        "02_create_schemas": [
            f"IF SCHEMA_ID(N'{s}') IS NULL EXEC(N'CREATE SCHEMA [{s}]')"
            for s in (schema, "raw")
        ],
        "03_create_tables": [],
        "04_create_constraints": [],
        "05_create_indexes": [],
    }
    for t in ordered():
        x = SCHEMA[t]
        name = f"[{schema}].[{t}]"
        for s in [schema, "raw"]:
            fields = ",\n  ".join(
                f"[{k}] {typ} " + ("NULL" if null or s == "raw" else "NOT NULL")
                for k, (typ, null, _) in x.items()
            )
            scripts["03_create_tables"].append(
                f"CREATE TABLE [{s}].[{t}] (\n  {fields}\n)"
            )
        constraints = scripts["04_create_constraints"]
        constraints.append(
            f"ALTER TABLE {name} ADD CONSTRAINT [PK_{t}] PRIMARY KEY ([{next(iter(x))}])"
        )
        for k, (_, _, fk) in x.items():
            if fk:
                constraints.append(
                    f"ALTER TABLE {name} ADD CONSTRAINT [FK_{t}_{k}] FOREIGN KEY ([{k}]) REFERENCES [{schema}].[{fk}] ([{next(iter(SCHEMA[fk]))}])"
                )
                scripts["05_create_indexes"].append(
                    f"CREATE INDEX [IX_{t}_{k}] ON {name} ([{k}])"
                )
        unique = {
            "crm_customers": "phone_number",
            "sla_measurements": "contract_id, sla_target_id, period_start, period_end",
        }.get(t)
        if unique:
            constraints.append(
                f"ALTER TABLE {name} ADD CONSTRAINT [UQ_{t}] UNIQUE ({unique})"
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


def bulk(c, raw=False):
    schema = "raw" if raw else c["database"]["schema"]
    db = engine(c)
    try:
        with db.begin() as conn:
            insert_batches(c, conn, schema, raw)
    except sa.exc.DBAPIError as exc:
        raise RuntimeError(
            "Load rolled back. Files preserved. Check constraints, credentials and disk space. For Express 10 GB capacity errors use an appropriately licensed larger edition."
        ) from exc
    finally:
        db.dispose()


def insert_batches(c, conn, schema, raw):
    for t in ordered():
        fields = arrow(t)
        path = paths(c, t)[int(raw)]
        columns = ", ".join("[" + k + "]" for k in fields.names)
        sql = (
            f"INSERT INTO [{schema}].[{t}] ({columns}) VALUES ("
            + ", ".join("?" for _ in fields)
            + ")"
        )
        for batch in read(
            path, raw_schema(fields) if raw else fields, c["generation"]["batch_size"]
        ):
            conn.exec_driver_sql(
                sql, list(zip(*(v.to_pylist() for v in batch.columns)))
            )
