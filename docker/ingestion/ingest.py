"""Load the three independent source databases from a read-only CSV delivery."""

import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from uuid import uuid4

import psycopg
from psycopg import sql

from database import DBS, READER, ddl, name, tables
from raw import COUNTS, RAW, batches, check, fingerprint, preflight, snapshot

ARCHIVE = Path("/backups")


def connect(database, reader=False):
    return psycopg.connect(
        host="postgres",
        dbname=database,
        connect_timeout=15,
        user=READER if reader else "postgres",
        autocommit=True,
        password=os.environ["IMPACTGRAPH_PASSWORD" if reader else "POSTGRES_PASSWORD"],
    )


def setup(admin):
    pw = os.environ["IMPACTGRAPH_PASSWORD"]
    check(
        len(pw) >= 12 and pw != os.environ["POSTGRES_PASSWORD"],
        "Use distinct strong credentials.",
    )
    if not admin.execute(
        "SELECT 1 FROM pg_roles WHERE rolname=%s", (READER,)
    ).fetchone():
        admin.execute(
            sql.SQL("CREATE ROLE impactgraph_reader LOGIN PASSWORD {}").format(
                sql.Literal(pw)
            )
        )
    with connect("postgres", True):
        pass
    for db in DBS:
        if not admin.execute(
            "SELECT 1 FROM pg_database WHERE datname=%s", (db,)
        ).fetchone():
            admin.execute(f"CREATE DATABASE {db}")
            admin.execute(f"REVOKE ALL ON DATABASE {db} FROM PUBLIC")
        admin.execute(f"GRANT CONNECT ON DATABASE {db} TO {READER}")


def tool(*args):
    subprocess.run(
        [args[0], "-h", "postgres", "-U", "postgres", "-w", *args[1:]],
        env={**os.environ, "PGPASSWORD": os.environ["POSTGRES_PASSWORD"]},
        check=True,
    )


def backup(conns):
    stamp = (
        datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid4().hex[:8]
    )
    size = sum(
        c.execute("SELECT pg_database_size(current_database())").fetchone()[0]
        for c in conns.values()
    )
    check(
        shutil.disk_usage(ARCHIVE).free > size + 1024**3, "Insufficient backup space."
    )
    folder = ARCHIVE / (stamp + ".partial")
    folder.mkdir()
    for db in conns:
        path = folder / (db + ".dump")
        tool("pg_dump", "-Fc", "-f", str(path), db)
        tool("pg_restore", "--file=/dev/null", str(path))
    folder.rename(ARCHIVE / stamp)
    print("VERIFIED backup", stamp)


def restore(admin, stamp):
    check(
        re.fullmatch(r"[0-9]{8}T[0-9]{6}Z_[a-f0-9]{8}", stamp), "Invalid backup name."
    )
    for db in DBS:
        check((ARCHIVE / stamp / (db + ".dump")).is_file(), "Incomplete backup set.")
        check(
            not admin.execute(
                "SELECT 1 FROM pg_database WHERE datname=%s", (db + "_restored",)
            ).fetchone(),
            "Refusing to overwrite an existing restore.",
        )
    for db in DBS:
        target = db + "_restored"
        admin.execute(f"CREATE DATABASE {target}")
        tool(
            "pg_restore",
            "--single-transaction",
            "-d",
            target,
            str(ARCHIVE / stamp / (db + ".dump")),
        )
        with connect(target, True) as conn:
            counts(conn, db)
        print("RESTORED", target)


def counts(conn, db):
    for t in tables(db):
        n = conn.execute(f"SELECT count(*) FROM {name(t)}").fetchone()[0]
        check(n == COUNTS[t], f"Count mismatch in {db}.{name(t)}")


def marker(conn, db):
    value = conn.execute(
        "SELECT obj_description(oid,'pg_namespace') FROM pg_namespace WHERE nspname=%s",
        (DBS[db][0],),
    ).fetchone()
    if value is None:
        check(
            not conn.execute(
                "SELECT 1 FROM pg_tables WHERE schemaname NOT IN ('pg_catalog','information_schema') LIMIT 1"
            ).fetchone(),
            f"Unmanaged database {db}.",
        )
        return None
    check(
        re.fullmatch("impactgraph:[0-9a-f]{64}", value[0] or ""),
        f"Unmanaged schema in {db}.",
    )
    return value[0]


def load(conns):
    files = snapshot()
    previous = {db: marker(c, db) for db, c in conns.items()}
    desired = {
        db: "impactgraph:" + fingerprint({t: files[t] for t in tables(db)})
        for db in DBS
    }
    changed = [db for db in DBS if previous[db] != desired[db]]
    if not changed:
        print("UNCHANGED: all three source deliveries already loaded.")
        return
    preflight(files)
    if any(previous[db] for db in changed):
        backup({db: c for db, c in conns.items() if previous[db]})
    with ExitStack() as stack:
        for db in changed:
            conn = conns[db]
            stack.enter_context(conn.transaction())
            conn.execute("SET LOCAL lock_timeout='30s'")
            if previous[db]:
                conn.execute("TRUNCATE " + ", ".join(name(t) for t in tables(db)))
            else:
                for statement in ddl(db):
                    conn.execute(statement)
            for t in tables(db):
                data = (RAW / (t + ".csv")).read_bytes()
                check(hashlib.sha256(data).hexdigest() == files[t], f"Changed file {t}")
                with conn.cursor() as cur, cur.copy(
                    f"COPY {name(t)} FROM STDIN WITH (FORMAT csv, HEADER MATCH)"
                ) as copy:
                    for i in range(0, len(data), 1024**2):
                        copy.write(data[i : i + 1024**2])
                print("Copied", db, name(t), COUNTS[t])
            counts(conn, db)
            conn.execute(
                sql.SQL("COMMENT ON SCHEMA {} IS {}").format(
                    sql.Identifier(DBS[db][0]), sql.Literal(desired[db])
                )
            )
        check(snapshot() == files, "Files changed during load.")
    print("COMMITTED", ", ".join(changed))


def verify():
    files = snapshot()
    for db in DBS:
        with connect(db, True) as conn, conn.transaction():
            conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            for t in tables(db):
                with conn.cursor(name="compare_rows") as cur:
                    cur.execute(f"SELECT * FROM {name(t)} ORDER BY 1")
                    for block in batches(t, files[t]):
                        expected = zip(*(col.to_pylist() for col in block.columns))
                        check(
                            cur.fetchmany(len(block)) == list(expected),
                            f"Mismatch in {db}.{name(t)}",
                        )
                    check(cur.fetchone() is None, f"Extra rows in {t}")
            print("VERIFIED", db, len(tables(db)), sum(COUNTS[t] for t in tables(db)))
    check(files == snapshot(), "Files changed during verification.")


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "action",
        choices=["load", "verify", "check", "backup", "restore"],
        default="load",
        nargs="?",
    )
    p.add_argument("stamp", nargs="?")
    args = p.parse_args()
    if args.action == "check":
        return preflight(snapshot())
    if args.action == "verify":
        return verify()
    with ExitStack() as stack:
        admin = stack.enter_context(connect("postgres"))
        check(
            admin.execute("SELECT pg_try_advisory_lock(874025)").fetchone()[0],
            "Job already active.",
        )
        setup(admin)
        if args.action == "restore":
            return restore(admin, args.stamp or "")
        conns = {db: stack.enter_context(connect(db)) for db in DBS}
        if args.action == "backup":
            check(all(marker(c, db) for db, c in conns.items()), "Incomplete source.")
            return backup(conns)
        load(conns)


if __name__ == "__main__":
    try:
        main()
    except psycopg.Error as e:
        sys.exit(f"FAILED: {type(e).__name__} SQLSTATE {e.sqlstate}")
    except (ValueError, OSError, subprocess.CalledProcessError) as e:
        sys.exit(f"FAILED: {e}")
