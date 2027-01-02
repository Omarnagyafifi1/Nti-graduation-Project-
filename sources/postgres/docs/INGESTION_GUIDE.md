# ImpactGraph | Load the source database on Windows

**Using Docker Desktop with the team's raw CSVs?** Follow the [Docker guide](DOCKER.md). This page covers the native Windows generator and loader only.

Load 34 SQL Server tables with 3,000,000 synthetic rows, including 900,000 rows with intentional defects. The team can then develop ETL against the original source values. This guide uses PowerShell for Python commands and SQL Server Management Studio (SSMS) for SQL.

**Already have a populated database?** Start at [Step 5](#5-check-the-target-before-loading). If the counts match, skip the load. Never run the loader again just to check its status.

| Starting point | Route |
|---|---|
| New computer, no files | Follow Steps 1–7, choosing 4A. |
| Original files and generation manifest from a teammate | Follow Steps 1–3, choose 4B, then Steps 5–7. |
| Only a CSV archive or exported CSV directory | See 4C before copying files. |
| Tables already created in SSMS | Skip the creation scripts in Step 5. Check the existing tables first. |
| Only need to inspect a completed load | Open [verify_source.sql](verify_source.sql) in SSMS and follow Step 7. No Python required. |

## 1. Install the tools and get the right branch

Install [Git for Windows](https://git-scm.com/download/win), [Python](https://www.python.org/downloads/windows/) 3.11 or newer, [SQL Server](https://www.microsoft.com/en-us/sql-server/sql-server-downloads) 2019 or newer, [SSMS](https://learn.microsoft.com/en-us/ssms/install/install) and [Microsoft ODBC Driver 18 for SQL Server](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server). The commands below use 64-bit Python 3.12. SSMS is a client. You also need access to a running SQL Server Database Engine.

For a shared server, ask the database owner for a dedicated empty source database and permission to create the required objects, insert rows and read the results. The first SQL script needs database creation permission only when creating a new database. Check free space on both the output drive and the SQL Server data and transaction log drives.

Open **PowerShell** in the folder where you keep projects. For a fresh checkout run

```powershell
git clone --branch feature/egyptian-telecom-generator --single-branch https://github.com/Omarnagyafifi1/Nti-graduation-Project-.git ImpactGraph
Set-Location ImpactGraph
git branch --show-current
Get-ChildItem scripts
```

If you already have the branch, open PowerShell at its root. Check that `requirements.txt`, `config`, `scripts`, `sql` and `src` are visible. The repository excludes datasets, credentials, environments, logs and local geographic files.

## 2. Prepare Python and the geography reference

Run each command from the repository root. Stop if a command fails. Using the environment's Python directly avoids PowerShell activation policy issues.

```powershell
py -3.12 --version
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -c "import pyodbc; print(pyodbc.drivers())"
& $py scripts/prepare_geography.py
Test-Path data/reference/egypt_geography.json
& $py -m pytest -q
```

Look for **ODBC Driver 18 for SQL Server**, **27 governorates**, a True file check and no failed tests. The live SQL test is opt-in, so one skipped test is normal. In a new PowerShell window, return to the repository root and set `$py` again.

The geography file is required even when reusing source files because the configuration module reads it on import. If the download times out, save the [GeoNames Egypt archive](https://download.geonames.org/export/dump/EG.zip) as `EG.zip` in the repository root. Run `& $py scripts/prepare_geography.py EG.zip` and repeat the checks. See [reference sources](GEOGRAPHIC_REFERENCE_SOURCES.md).

## 3. Point the loader and SSMS at the same instance

1. In SSMS choose **Connect → Database Engine**. Enter your server name. For a local Express installation try `localhost\SQLEXPRESS`. For a default local instance use `localhost`. For a remote instance use the name or host and port supplied by its owner.
2. Choose Windows Authentication if supported. Use encryption. For a local development instance with a self-signed certificate, match the local trust setting below. Use a trusted certificate and set trust_server_certificate to false for shared servers with a valid certificate.
3. Open **New Query** and run the following before creating anything.

```sql
SELECT @@SERVERNAME AS server_name, SYSTEM_USER AS login_name,
       DB_NAME() AS current_database, DB_ID(N'ImpactGraph_Source') AS source_id;
```

A null source_id can mean the database is absent or your account cannot see it. Confirm permissions on shared servers. The initial database may be master.

Make a private configuration copy once. Keep using that copy for every command that accepts `--config`.

```powershell
$cfg = "config/config.local.yaml"
if (-not (Test-Path $cfg)) { Copy-Item config/config.yaml $cfg }
notepad $cfg
```

Edit the existing database block in the copy. Keep all other sections. YAML single quotes preserve one backslash. The original double-quoted example escapes it with two.

```yaml
database:
  engine: mssql
  driver: "ODBC Driver 18 for SQL Server"
  server: 'localhost\SQLEXPRESS'
  database: ImpactGraph_Source
  authentication:
    type: windows
    username: ""
    password: ""
  encrypt: true
  trust_server_certificate: true
  connection_timeout: 30
```

For Windows authentication, run PowerShell as the Windows account that has database access. For SQL authentication, set `type: sql_server`, leave both credential fields empty and enter the credentials in the current PowerShell session only.

```powershell
$cred = Get-Credential -Message "SQL Server login"
$env:DB_USERNAME = $cred.UserName
$env:DB_PASSWORD = $cred.GetNetworkCredential().Password
```

Do not paste credentials into Git, screenshots or command history. Close the session or clear the variables after loading. If you reopen PowerShell, restore `$py`, `$cfg` and any required credentials.

## 4. Choose one input route

### 4A. Generate the default files locally

Keep these settings in the private copy. Edit individual keys in their existing sections.

| Key | Default | Meaning |
|---|---|---|
| generation.total_records | 3000000 | Combined source count across all tables |
| generation.random_seed | 42 | Reproducible scenario selection |
| generation.batch_size | 10000 | Rows per batch |
| data_quality.enabled | true | Preserve intentional defects |
| data_quality.issue_percentage | 30 | Percentage of distinct affected rows |
| output.format | parquet | Use csv here instead for native CSV generation |
| output.directory | output/data | Loader input directory |

```powershell
& $py scripts/generate_data.py --config $cfg
if ($LASTEXITCODE -ne 0) { throw "Generation or validation failed" }
Get-Content output/validation.json
```

Generation also validates the files. Look for PASS, 3,000,000 source rows, 900,000 affected rows and 27 governorates. Several issues can affect the same record. The issue count can exceed 900,000. To repeat full file validation, run `& $py scripts/validate_data.py --config $cfg`.

A smaller rehearsal can use 10,000 rows, a separate directory such as `sample/data`, and a separate empty database. Keep the same date range. Replace output paths in the examples accordingly. Generation overwrites matching files, so preserve any run you need before generating again.

### 4B. Reuse a teammate's original generator output

Obtain **the 34 original raw files and the matching output/manifest.json** through an approved file share. Obtain the non-secret generation settings for that run. Keep each original filename and match output.format to the files. Keep this layout relative to the repository root.

```text
output/
  manifest.json
  data/
    crm_customers.parquet
    cdr_call_records.parquet
    ... 32 more source files
```

The loader checks SHA-256 hashes against the raw entries in the manifest. It does not require the clean folder, issue ledger or reports. Full file validation separately requires the complete generator output. If you received only the load package, skip generate_data.py, validate_data.py and run_all.py. Continue to the input check below.

### 4C. Understand the CSV options

* **Native CSV** is supported. Set output.format to csv before generation in 4A, or reuse the original CSV generation manifest and 34 files as in 4B.
* **Exported CSV** from `scripts/export_csv.py` is a separate representation. Its CSV manifest lists row counts and is incompatible with the loader's checksum manifest. A standalone raw.zip also lacks the original manifest. For the exact shared run, request the original 4B package. For a fresh equivalent simulation, generate native CSV using 4A.
* Do not rename Parquet files to CSV or resave source files in Excel. Doing so can change hashes, remove phone leading zeros and alter dates. For manual inspection import phone columns as text.

### Check the input before continuing

For the default directory, this PowerShell check should print 34 files and 3,000,000 rows. Use the manifest from the same run.

```powershell
$m = Get-Content output/manifest.json -Raw | ConvertFrom-Json
$files = Get-ChildItem output/data -File -Filter "*.$($m.format)"
[pscustomobject]@{
    Format = $m.format
    Files = $files.Count
    SourceRows = $m.total_source_records
    Affected = $m.affected_records
}
if ($files.Count -ne 34) { throw "Check the input folder and format" }
```

Only `output/data` is loaded by default. Never combine it with `output/clean` or append the issue ledger. The [table mapping](SQL_DOMAINS.md) explains why `inv_towers.parquet` loads into `inventory.towers` and `sla_measurements.parquet` into `monitoring.sla_measurements`.

## 5. Check the target before loading

**Existing tables** � Select the intended database using the SSMS database dropdown and run [verify_source.sql](verify_source.sql). It is read-only. If all 34 tables show zero rows, proceed to Step 6. If all counts already match, skip the load and continue to Step 7. If only some tables exist or rows are present unexpectedly, stop and investigate with the owner. Use a fresh database for an independent run. The loader inserts rows and has no resume, merge or truncate mode.

**Fresh installation** � The checked-in SQL targets ImpactGraph_Source. If you changed the database name, regenerate the scripts first and inspect the USE statements. This updates local SQL files. Keep machine-specific edits out of commits.

```powershell
& $py scripts/generate_ddl.py --config $cfg
```

In SSMS, use **File → Open → File** for each script in the table. Check the server in each query window. Execute the entire file with **F5** and check Messages before continuing. If the database was already provisioned and is empty, start at 02.

| Order | Script | Expected result |
|---|---|---|
| 01 | [Create database](../sql/01_create_database.sql) | Creates the configured database if absent |
| 02 | [Create schemas](../sql/02_create_schemas.sql) | crm, cdr, inventory, monitoring, audit |
| 03 | [Create tables](../sql/03_create_tables.sql) | 34 source tables |
| 04 | [Create constraints](../sql/04_create_constraints.sql) | 34 primary keys |
| 05 | [Create indexes](../sql/05_create_indexes.sql) | Non-unique indexes for joins |

Refresh **Databases** in Object Explorer. Select the source database, open a new query and check its structure.

```sql
SELECT DB_NAME() AS selected_database, SCHEMA_NAME(schema_id) AS domain,
       COUNT(*) AS table_count
FROM sys.tables
WHERE is_ms_shipped = 0
GROUP BY schema_id
ORDER BY domain;

SELECT COUNT(*) AS primary_keys FROM sys.key_constraints WHERE type = 'PK';
SELECT COUNT(*) AS foreign_keys FROM sys.foreign_keys;
```

Expect audit 1, cdr 14, crm 6, inventory 6 and monitoring 7. The dedicated source has 34 primary keys and zero enforced foreign keys. Non-key fields accept nulls. These choices preserve malformed references, missing values and duplicate business records for downstream ETL. Run [verify_source.sql](verify_source.sql) before inserting to confirm all tables are empty.

## 6. Load once

Return to PowerShell at the project root. Check that the server and database in the local YAML match the ones you inspected. Run the following command **once**.

```powershell
& $py scripts/load_sqlserver.py --config $cfg
if ($LASTEXITCODE -ne 0) { throw "Load failed. Check the database before retrying." }
Write-Host "Loader finished. Verify the committed rows in SSMS."
```

The loader checks file hashes, then uses SQLAlchemy and pyodbc to send batches in one transaction. It does not execute the DDL, filter rows, or clean values. Neither generate_data.py nor run_all.py loads SQL Server. The load may be quiet for several minutes. Leave PowerShell open and do not start a second copy. Queries against the tables may wait for the transaction.

After SQL authentication, clear session credentials.

```powershell
Remove-Item Env:DB_USERNAME, Env:DB_PASSWORD -ErrorAction SilentlyContinue
Remove-Variable cred -ErrorAction SilentlyContinue
```

## 7. Verify the committed rows

Use a **new SSMS query window** on the intended instance. Select the source database and execute [verify_source.sql](verify_source.sql) in full. This checks persisted counts independently of the Python process.

1. Confirm the connected server and selected database in the first result.
2. The second result lists all 34 tables using COUNT_BIG. For the default run every difference should be zero, every status MATCH and total_rows 3,000,000. The total repeats on each line. Do not sum that column. For custom runs compare actual_rows with the counts in your manifest using the [file mapping](SQL_DOMAINS.md).
3. The final result checks four examples of intentional call defects. A positive count is expected with the default settings. These checks overlap and do not establish the overall percentage.

For orientation the default plan has 87,937 customers, 364,311 calls, 640,685 call events and 464,808 network metrics. Inspect a few records without modifying them.

```sql
SELECT TOP (10) customer_id, full_name, phone_number
FROM crm.customers ORDER BY customer_id;
SELECT TOP (10) call_id, customer_id, call_start_time, call_end_time
FROM cdr.call_records WHERE call_end_time < call_start_time ORDER BY call_id;
```

Once the counts match, the source is ready for ETL. Record the run configuration, manifest and verification results privately. The database has no injected issue labels. Teams can use the separate local ledger later to evaluate their ETL rules.

## Troubleshooting

| Symptom | What to check |
|---|---|
| py or Python version unavailable | Use the installed Python 3.11+ executable to create the environment. Verify the path with `& $py --version`. |
| Missing module or geography JSON | Check the current folder, install requirements with the same interpreter and repeat Step 2. |
| ODBC IM002 or driver not listed | Install Driver 18 with the same architecture as Python, reopen PowerShell and repeat the driver check. |
| 08001, instance not found or timeout | Connect in SSMS first. Check instance name, service state, network access and YAML backslash quoting. |
| Login failed, 18456 or database unavailable | Check authentication mode, Windows identity, SQL environment variables, database name and permissions. |
| Certificate verification failed | Check the server name and certificate chain. Use the local development trust setting only for an instance you control. |
| Missing manifest or file changed | Restore matching original files and manifest together. Do not bypass integrity checks or substitute the export manifest. |
| Object already exists or duplicate primary key | Stop. Check the selected database and count rows before retrying. Do not rerun table creation over existing tables. |
| Foreign key or unexpected null rejection | Check whether the target uses an older restrictive layout. Use the current scripts on a fresh authorized target. |
| Interrupted command, disk full or transaction log full | Check free space, edition capacity and SQL logs. Let rollback finish. Reconnect and check counts before a retry. Never assume a disconnected client implies an empty database. |
| All counts appear correct but the data looks clean | Check the issue percentage in the original run, the target database and the call defect query. File counts alone cannot distinguish two runs of equal size. |

For additional context see [generator settings](../GENERATOR.md), [quality rules](DATA_QUALITY_DESIGN.md) and [schema decisions](SCHEMA_RECONCILIATION_REPORT.md).
