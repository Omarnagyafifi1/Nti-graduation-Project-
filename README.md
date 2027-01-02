# ImpactGraph

## Run the three PostgreSQL sources

Open [sources/postgres](sources/postgres) for the standalone source project. From the repository root, run these commands in PowerShell.

```powershell
Set-Location sources/postgres
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

Set two distinct passwords in this folder's `.env`. Place the 34 extracted CSVs directly in `sources/postgres/raw/`. Run the following from the same terminal.

```powershell
docker compose up -d --build
docker compose logs -f --tail 10 ingest
```

Wait for `COMMITTED` or `UNCHANGED`. Connect to `127.0.0.1:15432` as `impactgraph_reader` using `IMPACTGRAPH_PASSWORD`. See the [DBeaver and recovery guide](sources/postgres/docs/DOCKER.md).

| Database | Tables | Source schemas |
|---|---:|---|
| impactgraph_cdr | 14 | cdr |
| impactgraph_crm | 6 | crm, including contracts and contract_sla_targets |
| impactgraph_network | 14 | inventory, monitoring and audit |

The monitoring schema contains `sla_measurements`, `sla_breaches`, `sla_breach_evidence` and `sla_penalties`. Read each database through its own connection.

## Platform scaffold

The root Compose project below has its own warehouse and legacy SQL Server integration. Its optional CDC and JDBC templates still target SQL Server. Starting the PostgreSQL sources does not register connectors or start the platform.

**Telecom incident correlation and customer impact intelligence**

ImpactGraph connects tower performance, call records and complaints to show where a network incident happened, who it affected and which service commitments are at risk.

**On-premises setup in code.** This branch contains seven Dockerfiles, Compose networks and storage, connection templates and the interfaces for future jobs. The diagram shows the target system. The pipeline, CDC registration, Airflow schedules and dashboards are still to be implemented.

[File tree](#file-tree) · [Setup and networks](infra/README.md) · [Source routes](config/routes.json) · [Recovery plan](#recovery-plan) · [Acceptance cases](tests/acceptance.md)

[![ImpactGraph on-premises data flow with direct Kafka events, SQL Server CDC and batch ingestion](assets/impactgraph-platform.png)](assets/impactgraph-platform.png)

## How data enters the platform

The [existing SQL Server project](https://github.com/Omarnagyafifi1/Nti-graduation-Project-/tree/18566fdf84772231496e68dff602c25e3a9a1066) owns one database, `ImpactGraph_Source`. Both SQL routes read that database. The platform has its own Compose project and volumes.

| Route | Input | Planned path after the historical load |
| --- | --- | --- |
| Direct Kafka | New tower metrics and completed calls | Python → local SQLite outbox → `network.metrics` and `cdr.call_records` → Spark Structured Streaming |
| CDC | Inserts, updates and deletes in `crm.complaints` and `monitoring.network_incidents` | SQL Server Agent and CDC → Debezium on Kafka Connect → two Kafka topics → Spark Structured Streaming |
| Batch | 30 tables including towers, customers, contracts and SLA targets | Airflow schedules a finite Spark JDBC extraction from SQL Server |

Load all 34 tables once with writers paused. Verify the baseline and the CDC start position before releasing new writes. After cutover each dataset has one owner in [routes.json](config/routes.json). New direct events bypass SQL Server. The simulator only needs SQL write access for complaints and incidents. The optional source network by itself grants no database credentials.

## File tree

```text
ImpactGraph/
├── README.md                         Platform map, ownership and recovery
├── compose.yaml                      Seven services, profiles, networks and volumes
├── compose.source.yaml               Optional link to the existing SQL Server network
├── .env.example                      Empty secret fields and local defaults
├── .dockerignore                     Limit the files sent to Docker builds
├── .gitattributes                    Linux line endings for container files
├── .gitignore                        Exclude credentials, raw data and runtime state
├── docker/
│   ├── kafka/
│   │   └── Dockerfile                Single KRaft broker image
│   ├── connect/
│   │   ├── Dockerfile                Debezium Connect worker
│   │   └── check-connect.sh          Check the SQL Server connector plugin
│   ├── simulator/
│   │   ├── Dockerfile                Python client with persistent outbox path
│   │   └── requirements.txt          Kafka and SQL Server client packages
│   ├── spark/
│   │   ├── Dockerfile                Spark client with bundled drivers
│   │   └── pom.xml                   Spark Kafka, SQL Server and PostgreSQL dependencies
│   ├── postgres/
│   │   ├── Dockerfile                PostgreSQL warehouse and metadata server
│   │   └── init.sh                   Create databases, roles and schemas on first boot
│   ├── airflow/
│   │   └── Dockerfile                Local scheduler and UI with DAG placeholders
│   └── superset/
│       ├── Dockerfile                BI image with PostgreSQL driver
│       ├── start.sh                  Migrate metadata, initialize roles and start web UI
│       └── superset_config.py        Metadata connection and application secret
├── config/
│   └── routes.json                   Historical, direct, CDC and recurring table lists
├── infra/
│   ├── README.md                     Profiles, DNS, port map and future startup steps
│   └── debezium/
│       └── sqlserver.json.example    Two-table CDC template with placeholders
├── src/
│   └── impactgraph/
│       ├── __init__.py               Package boundary with no startup side effects
│       ├── simulator.py              Plan synthetic incident rounds and SQL changes
│       ├── outbox.py                 Track pending event IDs and broker acknowledgements
│       ├── producer.py               Send the two direct feeds to Kafka
│       ├── stream.py                 Decode direct and CDC messages, checkpoint each query
│       ├── batch.py                  Extract snapshots and verify manifests
│       ├── quality.py                Classify duplicates and invalid records
│       ├── correlation.py            Link incident evidence and count affected entities
│       ├── sla.py                    Evaluate contract targets for each period
│       ├── warehouse.py              Publish verified data and log the transaction
│       └── recovery.py               Plan bounded replays and reconcile the result
├── dags/
│   ├── batch_load.py                 Planned baseline and scheduled load workflow
│   └── reprocess.py                  Planned recovery workflow for a selected range
├── sql/
│   ├── source/
│   │   └── cdc_preflight.sql         SQL Server readiness checklist
│   └── warehouse/
│       ├── 01_staging.sql            Raw provenance and quarantine fields
│       ├── 02_dimensions.sql         Shared dimensions and historical versions
│       ├── 03_facts.sql              Five fact grains and two incident bridges
│       ├── 04_operations.sql         Run, attempt and publication records
│       └── 05_reporting.sql          Read-only reporting views
├── tools/
│   ├── init_env.py                   Generate a private .env once
│   └── check_network.py              Probe DNS and TCP from a client container
├── tests/
│   └── acceptance.md                 Failure scenarios and expected results
└── assets/
    ├── impactgraph-platform.png      Full-resolution platform diagram
    └── NOTICE.md                     Icon credits and license
```

The modules in `src/impactgraph/` define function signatures and deliberately raise `NotImplementedError`. The DAG files register no tasks. The SQL files under `sql/` are design notes. The separate [PostgreSQL initializer](docker/postgres/init.sh) provisions empty schemas and accounts when a fresh platform database starts.

## Warehouse design

Spark will keep Parquet input by route, validate records and isolate rejects. The PostgreSQL design uses four schemas. Data moves from `stg` to the dimensional model in `dw`, with publication history in `ops`. Superset reads verified views in `mart`.

Use Kimball stars for the first release. Each fact has a clear grain, one metric observation, completed call, complaint lifecycle, incident lifecycle or SLA result per contract, target and period. Shared time, geography, tower and customer dimensions let reports compare these processes. Separate incident-to-tower and incident-to-evidence bridges prevent calls and complaints from multiplying in a join.

A single wide table would mix grains. A separate Data Vault core would add hubs, links, satellites and a second transformation into reporting marts. Reconsider that extra layer if independently changing source systems need a unified, historized integration model. For the current sources, versioned dimensions, retained inputs and publication logs cover the planned reporting and replay needs.

## Recovery plan

| Failure | State to preserve | How to resume safely |
| --- | --- | --- |
| Direct send interrupted | Outbox and stable event IDs | Retry unacknowledged IDs and deduplicate before publication. |
| Connect or SQL Server unavailable | SQL Server CDC retention, LSN, Connect offsets and schema history | Resume from saved offsets. If the position expired, record the gap and reconcile a controlled backfill. A current snapshot cannot recreate every missed change. |
| Kafka or Spark interrupted | Broker log, per-query checkpoints and raw Parquet | Resume each query separately. Replay archived ranges if offsets expired. Block publication for uncovered gaps. |
| Batch extraction incomplete | Snapshot ID, manifest, counts and checksums | Retry missing partitions from the same snapshot or replace the entire snapshot. Keep the last verified release visible. |
| Invalid input or processing failure | Quarantine reason, raw input and rule version | Correct the rule or source, replay only the affected range and compare counts. |
| Warehouse commit or DAG retry | Stable publication key and per-attempt history | Check for an existing commit before merging. Commit the publication record and data together. |
| Dashboard or host loss | Verified release, metadata, secrets and independent backups | Restore and verify before reopening dashboards. Display the last successful refresh time. |

The recovery table describes implementation requirements. One host and one Kafka broker have a shared failure risk. Named volumes help with container replacement. Host loss requires independently stored backups and a tested restore.

## The problem

Telecom operational data is often split across separate systems. An unusual network metric, a spike in failed calls, and a set of customer complaints may all point to the same incident, but are difficult to connect when analyzed independently. This delays detection and makes it harder to quantify customer impact, prioritize response, and demonstrate SLA compliance.

## Goals

- Combine network metrics, CDRs, and customer complaints into a consistent, analysis-ready view.
- Detect abnormal network conditions and correlate related events by time, tower, and geographic location.
- Quantify impact using affected towers, failed calls, and related customer complaints.
- Track pipeline runs and task outcomes in audit logs, including failures and error details.
- Support controlled recovery and reprocessing of failed pipeline tasks.
- Evaluate business-customer service availability and incident resolution against contractual SLA terms.
- Present incidents, customer impact, pipeline health, recovery history, and SLA compliance in an interactive dashboard.

## Data handling

Operational records such as CDRs and complaint data may contain sensitive or identifying information. Use authorized data, minimize personal data, and apply appropriate access controls, retention limits, and anonymization or pseudonymization before using real customer records.
