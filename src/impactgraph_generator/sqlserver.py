import os
from .quality import ISSUES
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
    stage = b["staging_database"]
    root = Path(directory)
    root.mkdir(exist_ok=True, parents=True)
    scripts = {
        "01_create_database": [
            f"IF DB_ID(N'{target}') IS NULL EXEC(N'CREATE DATABASE [{target}]')"
            for target in (db, stage)
        ],
        "02_create_schemas": [
            f"IF SCHEMA_ID(N'{s}') IS NULL EXEC(N'CREATE SCHEMA [{s}]')"
            for s in sorted(set(DOMAINS.values()))
        ],
        "03_create_tables": [],
        "04_create_constraints": [],
        "05_create_indexes": [],
        "06_create_staging": [
            f"IF SCHEMA_ID(N'{s}') IS NULL EXEC(N'CREATE SCHEMA [{s}]')"
            for s in ("raw", "rejected", "validated")
        ],
        "07_classify_staging": [],
    }
    scripts["06_create_staging"].extend(
        [
            "CREATE TABLE [raw].[dq_issues] ([issue_id] BIGINT PRIMARY KEY, [table_name] VARCHAR(128) NOT NULL, [record_primary_key] BIGINT NOT NULL, [column_name] VARCHAR(128), [issue_type] VARCHAR(64), [issue_description] NVARCHAR(512), [severity] VARCHAR(32), [injected_timestamp] DATETIME2(3))",
            "CREATE INDEX [IX_dq_record] ON [raw].[dq_issues] ([table_name],[record_primary_key])",
        ]
    )
    for t in ordered():
        x = SCHEMA[t]
        name = source_name(t)
        for status, op in (("rejected", "EXISTS"), ("validated", "NOT EXISTS")):
            scripts["07_classify_staging"].append(
                f"CREATE VIEW [{status}].[{t}] AS SELECT r.* FROM [raw].[{t}] r "
                f"WHERE {op} (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = '{t}' AND d.record_primary_key = r.[{next(iter(x))}])"
            )
        for step, dest in [
            ("03_create_tables", name),
            ("06_create_staging", f"[raw].[{t}]"),
        ]:
            fields = ",\n  ".join(
                f"[{k}] {typ} "
                + ("NULL" if null or step == "06_create_staging" else "NOT NULL")
                for k, (typ, null, _) in x.items()
            )
            scripts[step].append(f"CREATE TABLE {dest} (\n  {fields}\n)")
        constraints = scripts["04_create_constraints"]
        constraints.append(
            f"ALTER TABLE {name} ADD CONSTRAINT [PK_{t}] PRIMARY KEY ([{next(iter(x))}])"
        )
        for k, (_, _, fk) in x.items():
            if fk:
                constraints.append(
                    f"ALTER TABLE {name} ADD CONSTRAINT [FK_{t}_{k}] FOREIGN KEY ([{k}]) REFERENCES {source_name(fk)} ([{next(iter(SCHEMA[fk]))}])"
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
        prefix = (
            "USE [master]"
            if key.startswith("01")
            else f"USE [{stage if key.startswith(('06','07')) else db}]"
        )
        (root / (key + ".sql")).write_text(
            ";\nGO\n".join([prefix] + items) + ";\nGO\n", encoding="utf8"
        )


def engine(c, raw=False):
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
        database=b["staging_database" if raw else "database"],
        query=opts,
    )
    return sa.create_engine(
        url, fast_executemany=True, connect_args={"timeout": b["connection_timeout"]}
    )


def bulk(c, raw=False):
    db = engine(c, raw)
    try:
        with db.begin() as conn:
            insert_batches(c, conn, raw)
    except sa.exc.DBAPIError as exc:
        raise RuntimeError(
            "Load rolled back. Files preserved. Check constraints, credentials and disk space. For Express 10 GB capacity errors use an appropriately licensed larger edition."
        ) from exc
    finally:
        db.dispose()


def insert_batches(c, conn, raw):
    def write(name, fields, path):
        columns = ", ".join("[" + k + "]" for k in fields.names)
        sql = (
            f"INSERT INTO {name} ({columns}) VALUES ("
            + ", ".join("?" for _ in fields)
            + ")"
        )
        for batch in read(path, fields, c["generation"]["batch_size"]):
            conn.exec_driver_sql(
                sql, list(zip(*(v.to_pylist() for v in batch.columns)))
            )

    for t in ordered():
        fields = arrow(t)
        write(
            f"[raw].[{t}]" if raw else source_name(t),
            raw_schema(fields) if raw else fields,
            paths(c, t)[int(raw)],
        )
    if raw:
        output = c["output"]
        write(
            "[raw].[dq_issues]",
            ISSUES,
            Path(output["directory"]).parent / ("dq_issues." + output["format"]),
        )
