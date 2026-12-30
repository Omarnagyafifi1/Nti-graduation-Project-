# ImpactGraph on Docker Desktop

Each teammate runs one private SQL Server 2025 Developer instance for local development and testing. The source database is isolated from Windows SQL Server and SQL Express. The loader reads a complete CSV export directly. You need neither the Python generator nor its original geography, Parquet or manifest files.

## 1. Set up the folder once

Install Git and [Docker Desktop with WSL 2](https://docs.docker.com/desktop/features/wsl/) on Windows x64. Start Docker Desktop in Linux container mode. Allow space on both the Docker disk and your project drive for the images, SQL files, transaction log and backups. Running this environment accepts the SQL Server development and Microsoft ODBC driver license terms. See the [Microsoft container quickstart](https://learn.microsoft.com/en-us/sql/linux/install-upgrade/quickstart-install-docker?view=sql-server-ver17) and [ODBC driver installation](https://learn.microsoft.com/en-us/sql/connect/odbc/linux-mac/installing-the-microsoft-odbc-driver-for-sql-server?view=sql-server-ver17).

From PowerShell, clone the Docker branch. If you already have this branch, open its root directory in VS Code.

```powershell
git clone --branch feature/docker-sqlserver-source --single-branch https://github.com/Omarnagyafifi1/Nti-graduation-Project-.git ImpactGraph
cd ImpactGraph
docker version
docker compose version
```

Confirm that both Docker client and server respond. In File Explorer, copy the manually extracted `raw` folder into the project. The layout must be as follows.

```text
ImpactGraph/
  docker-compose.yml
  .env.example
  raw/
    cdr_call_records.csv
    crm_customers.csv
    inv_areas.csv
    network_metrics.csv
    ... and the remaining 30 CSVs
```

Use the 34 individual CSVs directly in `raw/`. Avoid a nested `raw/raw/` directory. Exclude the clean export and issue report. Run these commands in the VS Code PowerShell terminal in the folder containing `docker-compose.yml`.

```powershell
(Get-ChildItem .\raw -File -Filter *.csv).Count
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

The count must be 34. Edit **only `.env`** for a standard setup. Keep the single quotes around each password.

| Key | Value to set |
|---|---|
| `MSSQL_SA_PASSWORD` | Private SQL administrator password for initial setup, ingestion and recovery |
| `IMPACTGRAPH_PASSWORD` | A different password for your daily `impactgraph_reader` login |
| `SQL_PORT` | Use `1433` if free, otherwise choose an unused port such as `14330` |

Use long, unique passwords of 12–128 ASCII characters with upper and lower case, numbers and a symbol. Avoid embedded single quotes. Never paste passwords in scripts, issues or screenshots. Docker administrators on your machine can inspect container settings. Keep `.env` private and avoid sharing rendered Compose configuration. Changing this file alone cannot rotate an existing SQL login. Keep the original values for an existing volume.

## 2. Start and check the result

```powershell
docker compose up -d
docker compose logs -f --tail 10 ingest
```

The first run downloads images, builds the loader and creates `ImpactGraph_Source`. No SQL scripts need to be run by hand. Check the **latest** result. Use Ctrl+C to leave log viewing.

| Latest message | Meaning |
|---|---|
| `SQL ready` | The engine accepts connections. Loading can still be in progress. |
| `COMMITTED` | The transaction succeeded after checking all 34 table counts. |
| `UNCHANGED` | The CSV file hashes match the last committed load. Local edits remain. |
| `FAILED` | Read the error, fix the cause and run the start command again. |

`docker compose ps -a` should show a healthy `db` and an `ingest` job that exited with code 0 after success. To validate files without touching SQL, run `docker compose run --rm --no-deps ingest check` after building the loader.

## 3. Connect from SSMS

Use **Database Engine** with the following settings.

| Setting | Value |
|---|---|
| Server name | `127.0.0.1,1433` or `127.0.0.1,14330` when `SQL_PORT=14330` |
| Authentication | SQL Server Authentication |
| Login | `impactgraph_reader` |
| Password | The value of `IMPACTGRAPH_PASSWORD`, without the surrounding quotes |
| Connect to database | `ImpactGraph_Source` |
| Encrypt | Mandatory |
| Trust server certificate | Checked for this local container |

Select **Connect**. Open [verify_source.sql](verify_source.sql), select `ImpactGraph_Source` and execute. The standard delivery should show 34 matches, 3,000,000 rows and nonzero defect examples. The sample checks overlap. The generator reports 900,000 affected rows for the original delivery. The loader preserves these values for later ETL.

The login can read `crm`, `cdr`, `inventory`, `monitoring` and `audit`. For an ETL tool running on Windows, use the same connection and read into a separate destination. Within this Compose network the database address is `db,1433`. Keep the administrator login out of dashboards and ETL jobs.

For a full read-only comparison, run `docker compose run --rm ingest verify` after ingestion finishes. It reads every row in primary-key order with the daily login and compares typed values, including nulls, with the files. It stops at the first difference, including intentional local edits.

## 4. Restart or refresh

```powershell
docker compose stop
docker compose up -d
```

A named volume holds SQL data across container recreation. `docker compose down` removes the containers and retains the volume. **Adding `-v` deletes the database volume.** Avoid volume pruning. Run `docker compose up -d --build` after pulling changes to the loader or its schema files.

The job checks SHA-256 hashes when you run the start command. Editing files while SQL is running does not trigger a background reload. Finish copying the entire delivery before starting. Avoid concurrent writes and long-running queries during a refresh.

- Unchanged files skip ingestion. Manual database edits alone do not trigger a refresh.
- Any changed CSV triggers validation of the entire set, a verified backup and a full replacement. A successful refresh **replaces local edits to source rows**. An application lock prevents competing jobs.
- The loader checks filenames, headers, types, consecutive source IDs and the [per-table counts](../config/source_counts.json) for the standard export. An intentionally resized dataset needs a matching reviewed count file and a rebuild. The standard SSMS report compares with the original counts.
- Missing files, changed bytes during loading, a failed backup or a failed transaction stop the job. The previous committed fingerprint and data remain available. A database with existing unmanaged tables is never automatically adopted.
- SQL scripts create the source tables, primary keys and indexes on first use. There is no staging layer, cleaning, deduplication or foreign-key repair. This setup does not migrate existing schema definitions.

## 5. Back up and recover

To make an extra backup while SQL Server is running, run

```powershell
docker compose run --rm ingest backup
Get-ChildItem .\backups -Filter *.bak
```

Wait for `VERIFIED backup`. SQL Server writes a compressed full backup with checksums to a separate Linux work volume. After SQL verification, the loader copies the file to `backups/` on Windows, checks both SHA-256 digests and publishes the final name. The job checks for space for the allocated data size plus 1 GiB of headroom on each filesystem. Allow extra room for the transaction log, Docker Desktop disk growth and restore files. New development databases use simple recovery. Keep a protected copy of important backups on another drive. The project never automatically deletes completed backups. Monitor free space before refreshing.

To rehearse recovery, replace the filename below with the exact basename printed by the backup command.

```powershell
docker compose run --rm ingest restore ImpactGraph_Source_20250101T120000Z_0123abcd.bak
```

The default restore creates a separate `ImpactGraph_Restored` database. Select it in SSMS and run the same verification script. The command refuses to overwrite an existing target.

For disaster recovery into **a fresh, empty environment**, prepare the same branch, `.env`, the matching `raw/` files and a trusted backup in `backups/`. Start only the engine before restoring.

```powershell
docker compose up -d db
docker compose run --rm --build ingest restore ImpactGraph_Source_20250101T120000Z_0123abcd.bak --as-source
```

Check `ImpactGraph_Source` before the next normal startup. If the files differ from the restored fingerprint, the next normal startup will automatically refresh the rows.

## 6. Troubleshoot

| Symptom | Action |
|---|---|
| Docker client cannot reach the engine | Start Docker Desktop, enable Linux containers and check `docker version`. |
| Port already allocated | Change only `SQL_PORT` and rerun `docker compose up -d`. Use the same port in SSMS. |
| Unhealthy database or SQL error 18456 | Check `docker compose logs --tail 50 db`, password complexity and the original passwords for this volume. |
| Missing, malformed or unexpected CSV | Confirm the exact folder layout and restore the complete original export. Run the offline check. |
| SQL errors 3201, 3013, 112 or 3634 | Check backup directory access, free space and engine logs. Keep the existing volume intact. |
| SQL errors 9002 or 1105 | Free sufficient Docker storage for both data and the transaction log before retrying. |
| Concurrent job or lock timeout | Let the existing job finish, close blocking queries and retry. |
| SSMS connects to the wrong instance | Use the numeric loopback address, comma and configured port. Check `SELECT @@SERVERNAME, DB_NAME();`. |

## 7. Maintainer tests

With Python 3.12 and the project requirements installed, run `python -m pytest -q tests/test_ingestion.py` for offline tests. Run `python tests/docker_smoke.py` for the opt-in Docker integration test with the standard export. It reads two rows per CSV into an isolated project with temporary credentials and storage. It tests initial load, persistence, unchanged startup, invalid input, failed backup, transactional rollback, refresh, restore and overwrite protection. It removes only its temporary project when finished.
