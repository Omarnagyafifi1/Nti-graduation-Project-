"""One-shot source ingestion and local backup commands."""

import argparse
from contextlib import closing
import json
import re
import sys

import pyodbc

import database as db
from impactgraph_generator.source_schema import SCHEMA, check, source_name
from raw import COUNTS, batches, fingerprint, preflight, snapshot


def insert_table(cursor, table, digest):
    # One bound JSON parameter per batch avoids millions of SQL round trips.
    # Read strings at full width so the target table rejects accidental truncation.
    columns = SCHEMA[table]
    names = ", ".join(f"[{col}]" for col in columns)
    fields = []
    for index, (column, (kind, _, _)) in enumerate(columns.items()):
        sql_type = "NVARCHAR(MAX)" if "CHAR" in kind else kind
        fields.append(f"[{column}] {sql_type} '$[{index}]'")
    sql = (
        f"INSERT INTO {source_name(table)} WITH (TABLOCK) ({names}) "
        f"SELECT {names} FROM OPENJSON(CAST(? AS nvarchar(max))) WITH ({', '.join(fields)})"
    )
    for batch in batches(table, digest):
        rows = list(zip(*(column.to_pylist() for column in batch.columns)))
        payload = json.dumps(rows, default=str, allow_nan=False, separators=(",", ":"))
        cursor.execute(sql, payload)
    print(f"Loaded {source_name(table)}: {COUNTS[table]:,}")


def load(cursor):
    files = snapshot()
    digest = fingerprint(files)
    new_database = cursor.execute("SELECT DB_ID(?)", db.DB).fetchval() is None
    db.ddl(cursor, 1)
    if new_database:
        cursor.execute(f"ALTER DATABASE [{db.DB}] SET RECOVERY SIMPLE")
    cursor.execute(f"USE [{db.DB}]")
    previous = db.marker(cursor)
    db.ensure_login(cursor)
    if previous == digest:
        print("UNCHANGED: already committed. No rows replaced.")
        return
    refresh = previous is not None
    if not refresh:
        check(
            cursor.execute(
                "SELECT COUNT(*) FROM sys.tables WHERE is_ms_shipped = 0"
            ).fetchval()
            == 0,
            "Unmanaged source tables found. Refusing to replace existing data.",
        )
    preflight(files)
    if refresh:
        db.backup(cursor)
    with db.transaction(cursor):
        if refresh:
            for table in COUNTS:
                cursor.execute(f"TRUNCATE TABLE {source_name(table)}")
        else:
            for step in (2, 3, 4, 5):
                db.ddl(cursor, step)
        for table, file_hash in files.items():
            insert_table(cursor, table, file_hash)
        db.check_counts(cursor)
        db.grant_reader(cursor)
        check(files == snapshot(), "CSV files changed before commit.")
        db.save_marker(cursor, digest, refresh)
    print(
        f"COMMITTED: {sum(COUNTS.values()):,} rows across {len(COUNTS)} tables in {db.DB}."
    )


def verify():
    """Compare typed values in primary-key order using only reader permissions."""
    files = snapshot()
    with closing(db.connect(db.READER, db.DB)) as conn:
        cursor = conn.cursor()
        for table, file_hash in files.items():
            columns = ", ".join(f"[{name}]" for name in SCHEMA[table])
            cursor.execute(f"SELECT {columns} FROM {source_name(table)} ORDER BY 1")
            seen = 0
            for block in batches(table, file_hash):
                expected = zip(*(column.to_pylist() for column in block.columns))
                rows = cursor.fetchmany(len(block))
                check(len(rows) == len(block), f"Missing rows in {table}.")
                for row, original in zip(rows, expected):
                    seen += 1
                    check(
                        tuple(row) == original,
                        f"Value mismatch in {table}, row {seen}.",
                    )
            check(cursor.fetchone() is None, f"Unexpected additional rows in {table}.")
            print(f"Matched {table}: {seen:,}")
    check(snapshot() == files, "Files changed during verification.")
    print(f"VERIFIED: all {sum(COUNTS.values()):,} source rows match the CSVs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action")
    commands.add_parser("load")
    commands.add_parser("check")
    commands.add_parser("verify")
    commands.add_parser("backup")
    restore = commands.add_parser("restore")
    restore.add_argument("filename")
    restore.add_argument("--as-source", action="store_true")
    args = parser.parse_args()
    if args.action == "check":
        preflight(snapshot())
        return
    if args.action == "verify":
        verify()
        return
    pyodbc.pooling = False
    with closing(db.connect()) as conn:
        cursor = conn.cursor()
        db.acquire(cursor)
        print("SQL ready. Operation:", args.action or "load")
        if args.action == "backup":
            db.backup(cursor)
        elif args.action == "restore":
            db.restore(cursor, args.filename, args.as_source)
        else:
            load(cursor)


if __name__ == "__main__":
    try:
        main()
    except pyodbc.Error as exc:
        # Driver messages can contain row values. Log only state and native error codes.
        codes = re.findall(r"\((\d+)\)", str(exc))
        print(
            f"FAILED: SQL state {exc.args[0]}, codes {codes}. See the Docker guide.",
            file=sys.stderr,
        )
        sys.exit(1)
    except (OSError, KeyError, ValueError) as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
