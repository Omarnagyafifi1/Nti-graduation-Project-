"""Local SQL Server administration, sharing one session lock across operations."""

import hashlib
import os
import re
import shutil
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import pyodbc

from impactgraph_generator.source_schema import DOMAINS, ROOT, check, source_name
from raw import COUNTS

DB = "ImpactGraph_Source"
READER = "impactgraph_reader"
WORK = Path("/var/opt/impactgraph-backups")
ARCHIVE = Path("/backups")
MARKER = "ImpactGraph.RawSHA256"


def connect(user="sa", database="master"):
    key = "MSSQL_SA_PASSWORD" if user == "sa" else "IMPACTGRAPH_PASSWORD"
    password = os.environ[key].replace("}", "}}")
    return pyodbc.connect(
        "DRIVER={ODBC Driver 18 for SQL Server};SERVER=tcp:db,1433;"
        f"DATABASE={database};UID={user};PWD={{{password}}};"
        "Encrypt=yes;TrustServerCertificate=yes;ConnectRetryCount=0;",
        autocommit=True,
        timeout=15,
    )


def acquire(cursor):
    cursor.execute(
        """
        SET NOCOUNT ON;
        SET XACT_ABORT ON;
        SET LOCK_TIMEOUT 30000;
        DECLARE @rc int;
        EXEC @rc = sys.sp_getapplock @Resource=N'ImpactGraph.Source',
            @LockMode='Exclusive', @LockOwner='Session', @LockTimeout=0;
        SELECT @rc;
    """
    )
    check(cursor.fetchval() >= 0, "Another load, backup or restore is already running.")


@contextmanager
def transaction(cursor):
    cursor.execute("BEGIN TRANSACTION")
    try:
        yield
        cursor.execute("COMMIT TRANSACTION")
    except BaseException:
        cursor.execute("IF XACT_STATE() <> 0 ROLLBACK TRANSACTION")
        raise


def ddl(cursor, step):
    (path,) = (ROOT / "sql").glob(f"{step:02d}_*.sql")
    for batch in re.split(r"(?im)^GO\s*$", path.read_text(encoding="utf-8-sig")):
        if batch.strip():
            cursor.execute(batch)


def ensure_login(cursor):
    password = os.environ["IMPACTGRAPH_PASSWORD"]
    check(
        password != os.environ["MSSQL_SA_PASSWORD"],
        "Use separate admin and reader passwords.",
    )
    check(
        12 <= len(password) <= 128 and password.isascii(),
        "Use 12-128 ASCII characters for the reader password.",
    )
    # SQL Server does not accept a parameter marker directly in CREATE LOGIN.
    cursor.execute(
        """
        IF SUSER_ID(N'impactgraph_reader') IS NULL
        BEGIN
            DECLARE @pw nvarchar(128) = ?;
            DECLARE @stmt nvarchar(512) = N'CREATE LOGIN [impactgraph_reader] WITH PASSWORD = '
                + QUOTENAME(@pw, '''') + N', CHECK_POLICY = ON, CHECK_EXPIRATION = OFF';
            EXEC sys.sp_executesql @stmt;
        END
    """,
        password,
    )
    with closing(connect(READER)):
        pass


def grant_reader(cursor):
    cursor.execute(
        """
        IF USER_ID(N'impactgraph_reader') IS NULL
            CREATE USER [impactgraph_reader] FOR LOGIN [impactgraph_reader];
        ELSE
            ALTER USER [impactgraph_reader] WITH LOGIN = [impactgraph_reader];
    """
    )
    for domain in sorted(set(DOMAINS.values())):
        cursor.execute(f"GRANT SELECT ON SCHEMA::[{domain}] TO [{READER}]")


def marker(cursor):
    return cursor.execute(
        """
        SELECT CONVERT(varchar(64), value) FROM sys.extended_properties
        WHERE class = 0 AND name = ?
    """,
        MARKER,
    ).fetchval()


def save_marker(cursor, digest, refresh):
    action = "update" if refresh else "add"
    cursor.execute(
        f"EXEC sys.sp_{action}extendedproperty @name=?, @value=?", MARKER, digest
    )


def check_counts(cursor):
    for table, expected in COUNTS.items():
        count = cursor.execute(
            f"SELECT COUNT_BIG(*) FROM {source_name(table)}"
        ).fetchval()
        check(count == expected, f"Count mismatch in {table}: {count} vs {expected}.")


def complete(cursor, statement):
    # BACKUP and RESTORE send intermediate messages. Closing the cursor before
    # the final result set may cancel work or mask a later error.
    cursor.execute(statement)
    while cursor.nextset():
        pass


def require_space(folder, size):
    check(
        shutil.disk_usage(folder).free > size + 1024**3,
        f"Insufficient space on {folder}. Free space before retrying.",
    )


def copy_verified(source, target):
    with source.open("rb") as src, target.open("xb") as dst:
        shutil.copyfileobj(src, dst, length=1024**2)
        dst.flush()
        os.fsync(dst.fileno())
    with source.open("rb") as src, target.open("rb") as dst:
        check(
            hashlib.file_digest(src, "sha256").digest()
            == hashlib.file_digest(dst, "sha256").digest(),
            "Backup copy failed SHA-256 verification.",
        )


def backup(cursor):
    # SQL Server needs native filesystem operations unavailable on Windows bind mounts.
    # Write and verify on Linux, then publish the verified copy on the host.
    size = cursor.execute(
        """
        SELECT SUM(CAST(size AS bigint)) * 8192 FROM sys.master_files
        WHERE database_id=DB_ID(?) AND type=0
    """,
        DB,
    ).fetchval()
    check(size, "Create the source before taking a backup.")
    for folder in (ARCHIVE, WORK):
        require_space(folder, size)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    name = f"{DB}_{stamp}_{uuid4().hex[:8]}.bak"
    path = WORK / name
    partial = ARCHIVE / (name + ".partial")
    try:
        complete(
            cursor,
            f"BACKUP DATABASE [{DB}] TO DISK=N'{path}' WITH COPY_ONLY, CHECKSUM, COMPRESSION",
        )
        complete(cursor, f"RESTORE VERIFYONLY FROM DISK=N'{path}' WITH CHECKSUM")
        require_space(ARCHIVE, path.stat().st_size)
        copy_verified(path, partial)
        partial.rename(ARCHIVE / name)
    finally:
        path.unlink(missing_ok=True)
        partial.unlink(missing_ok=True)
    print(f"VERIFIED backup: backups/{name}")
    return name


def restore(cursor, name, as_source):
    check(
        re.fullmatch(r"ImpactGraph_Source_[0-9]{8}T[0-9]{6}Z_[a-f0-9]{8}\.bak", name),
        "Supply the backup filename printed by the backup command, without a directory.",
    )
    target = DB if as_source else "ImpactGraph_Restored"
    check(
        cursor.execute("SELECT DB_ID(?)", target).fetchval() is None,
        f"{target} already exists. Refusing to overwrite a database.",
    )
    archive = ARCHIVE / name
    check(archive.is_file() and not archive.is_symlink(), "Backup file not found.")
    require_space(WORK, archive.stat().st_size)
    path = WORK / f"restore_{uuid4().hex}.bak"
    try:
        copy_verified(archive, path)
        restore_file(cursor, target, path)
    finally:
        path.unlink(missing_ok=True)


def restore_file(cursor, target, path):
    complete(cursor, f"RESTORE VERIFYONLY FROM DISK=N'{path}' WITH CHECKSUM")
    header = cursor.execute(f"RESTORE HEADERONLY FROM DISK=N'{path}'").fetchone()
    check(
        header.DatabaseName == DB and header.BackupType == 1,
        "Expected a full source backup.",
    )
    ensure_login(cursor)
    complete(
        cursor,
        f"""
        RESTORE DATABASE [{target}] FROM DISK=N'{path}'
        WITH CHECKSUM, RECOVERY,
        MOVE N'{DB}' TO N'/var/opt/mssql/data/{target}.mdf',
        MOVE N'{DB}_log' TO N'/var/opt/mssql/data/{target}_log.ldf'
    """,
    )
    cursor.execute(f"USE [{target}]")
    grant_reader(cursor)
    check(marker(cursor), "Backup has no committed dataset fingerprint.")
    check_counts(cursor)
    print(f"RESTORED and verified {target}.")
