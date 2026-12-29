# ImpactGraph | Egyptian telecom simulation

[Step-by-step SQL Server ingestion guide](docs/INGESTION_GUIDE.md) | [Read-only verification query](docs/verify_source.sql)

Use this project to trace a degraded tower through calls, complaints and business service agreements. The default run produces 3,000,000 logical source rows across 34 tables. Each row has two representations. Load `output/data` into the source database. Keep `output/clean` for local comparison. Never concatenate them as separate observations.

[Schema decisions](docs/SCHEMA_RECONCILIATION_REPORT.md) | [Generation design](docs/DATA_GENERATION_DESIGN.md) | [Quality rules](docs/DATA_QUALITY_DESIGN.md)

## Run from the project root

Use Python 3.11 or newer. For a new environment, install the system Microsoft ODBC Driver 18 for SQL Server if loading, then set up Python. On Windows with Python 3.12 registered, use

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/prepare_geography.py
python -m pytest -q
python scripts/generate_ddl.py
python scripts/generate_data.py --config config/config.yaml
python scripts/validate_data.py
```

The geography step downloads the public GeoNames Egypt archive once. If the download times out, save [EG.zip](https://download.geonames.org/export/dump/EG.zip) in the project root and supply the local archive as `python scripts/prepare_geography.py EG.zip`. Source data and local reference files stay outside Git. The SQL folder contains schema definitions only.

Alternatively run `python scripts/run_all.py` to write DDL, generate files and validate. Neither generation command loads a database. Both overwrite matching files. Use a separate output parent directory for each run to preserve reports. A 10,000-row test needs only a change to generation.total_records and a new output.directory such as sample/data. The generation, validation, DDL and loading commands accept --config. The geography and CSV utilities have separate arguments.

## Configuration and processing

[config/config.yaml](config/config.yaml) supplies dates, deterministic seed, phone prefixes, batch size, concurrent writer limit, output, logging, scenario shares, geography, SQL Server and quality settings. [config/schema.json](config/schema.json) defines ordered fields as SQL type, nullable flag and optional parent table. The first column is the primary key. A change in column order requires corresponding tuple updates.

* Weighted mode allocates fixed dictionaries, topology, customer and service counts, with the metric table absorbing whole-row rounding. The plan is logged before generation. Explicit mode requires a complete counts mapping. Copy counts from the manifest, set tables.distribution_mode to explicit, and keep their sum equal to generation.total_records. See [design](docs/DATA_GENERATION_DESIGN.md) for dependencies.
* The generator uses NumPy to allocate weighted locations and defect masks, and seeded Faker selections from transliterated Egyptian name lists. The customer is the account holder. The registered phone is stored as VARCHAR(20) with 11 digits starting 010, 011, 012 or 015. Choose international for +20 with the initial zero removed. No real subscriber list is used. Synthetic numbers can coincide with assigned numbers. Never call or message them.
* Geography spans all 27 governorates. Regions follow the requested grouping. Population-inspired weights are adjustable in reference order. Sites reuse approximate populated-place coordinates. See [sources](docs/GEOGRAPHIC_REFERENCE_SOURCES.md).
* All source DATETIME2 values use naive Africa/Cairo local wall time. Report execution timestamps include the Cairo offset. Generated business values and defect selection are deterministic with the same configuration and package versions. Execution timestamps and injected_timestamp record the run and will change.
* Run `python scripts/export_csv.py` after a default Parquet run to create and verify CSV copies under `output/csv`. Choose output.format csv for UTF-8, headers, empty nulls, ISO dates and timestamps. Import phone fields as strings, including in Excel. Choose parquet for typed dates, millisecond timestamps and DECIMAL(18,4). Compression options are snappy, zstd, gzip and none. CSV is uncompressed.
* PyArrow writes one file per table per representation. Batches limit memory, with shared identity arrays, relational indexes and row masks held independently of batch size. The worker pool overlaps clean and raw serialization. More workers than concurrent writes confer little benefit. Review throughput in `output/generation_report.json` and logs/generator.log. Validation runs separately from generation timing.

## Reading a scenario

Run this query in ImpactGraph_Source.

Join sla_breaches.measurement_id to sla_measurements and follow sla_target_id to crm_contract_sla_targets. The example below finds matching incidents in the source. Missing or invalid references can cause inner joins to omit rows.

```sql
SELECT TOP (20) b.breach_id, m.period_start, m.actual_value, m.target_value,
       i.tower_id, i.start_timestamp, a.governorate, a.city
FROM monitoring.sla_breaches AS b
JOIN monitoring.sla_measurements AS m ON b.measurement_id = m.measurement_id
JOIN monitoring.sla_breach_evidence AS e ON e.breach_id = b.breach_id
JOIN monitoring.network_incidents AS i ON e.evidence_type = 'Incident'
 AND e.source_record_id = i.incident_id
JOIN inventory.towers AS t ON t.tower_id = i.tower_id
JOIN inventory.sites AS s ON s.site_id = t.site_id
JOIN inventory.areas AS a ON a.area_id = s.area_id
ORDER BY b.breach_id
```

Match complaints by area and time and calls by tower and time. These joins indicate correlation. The schema does not identify a serving cell or prove causality. See [model limitations](docs/ASSUMPTIONS_AND_LIMITATIONS.md).

## Quality and verification

The issue ledger (`output/dq_issues.parquet` in the default run) is technical metadata. Group by table_name and record_primary_key to count affected rows. Refer to [quality design](docs/DATA_QUALITY_DESIGN.md). Set data_quality.enabled to false for identical clean and raw values. Validation reads both copies, verifies checksums, types, keys, text, dates, topology, scenario links, contractual outcomes and raw differences. JSON and Markdown geographic reports describe the clean baseline. Reports and ledger are excluded from source totals. A changed file, inadequate geography count, inconsistent total or unsupported configuration raises an error. After an interrupted run regenerate the affected output set before relying on reports.

## Optional SQL Server loading

Use SQL Server 2019 or newer with ODBC Driver 18 installed for the Python architecture. Inspect the DDL and run sql/01 through 05 in order in SSMS or sqlcmd against a fresh target. Only the database and schema creation steps check for existence. The remaining scripts assume new tables. GO separates batches in the client. No production SQL scripts are automatically executed by Python.

Windows authentication is the default. For SQL credentials set database.authentication.type to sql_server and supply DB_USERNAME and DB_PASSWORD through the process environment. Leave configuration credential strings empty. Use a trusted server certificate and disable trust_server_certificate outside local testing.

```powershell
python scripts/load_sqlserver.py
```

The loader checks the source files against their manifest and writes all rows from output/data directly to ImpactGraph_Source in one transaction with SQLAlchemy and pyodbc fast_executemany. It preserves the injected defects. Use an empty target. The clean comparison files and the issue ledger remain local and are never loaded. See the [SQL mapping](docs/SQL_DOMAINS.md). For connection errors verify the instance name, TCP or local protocol, permissions, certificate and installed driver. Express versions with a 10 GB relational limit can exhaust space as tables and indexes grow. A failed transaction rolls back and leaves source files intact. Use an appropriately sized edition. Developer Edition is for development and testing only.

The optional live pytest uses five isolated schemas in tempdb and rolls back the table creation and the 10,000-row source load. It requires permission to create schemas there. Set IMPACTGRAPH_SQL_TEST=1 in the test environment to enable it.

## Code map

The scripts directory holds the CLI entry points. Under src/impactgraph_generator, config.py validates and plans, model.py builds shared mappings, operations.py generates inventory, CRM, network, SLA and audit, and cdr.py builds sessions and children. quality.py handles injection, storage.py handles files, pipeline.py writes reports, validate.py and lineage.py check the saved data, and sqlserver.py creates DDL and loads batches. Tests live under tests/.
