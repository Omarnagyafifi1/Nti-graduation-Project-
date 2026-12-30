# ImpactGraph

[Docker setup and recovery](docs/DOCKER.md) | [Native Windows ingestion](docs/INGESTION_GUIDE.md) | [Verification SQL](docs/verify_source.sql)

**Telecom Incident Correlation & Customer Impact Intelligence**

ImpactGraph brings network performance metrics, Call Detail Records (CDRs), and customer complaints together to help telecom teams detect network incidents, understand who is affected, and track service quality against business-customer SLAs.

[Synthetic telecom generator](GENERATOR.md) includes setup, validation, CSV export and optional SQL Server loading. All datasets are generated locally.

## Run the source locally with Docker

Use Docker Desktop in Linux container mode. Extract the team's 34 CSV files directly into `raw/` beside `docker-compose.yml`. Copy `.env.example` to `.env`, set two different strong passwords and choose an available port. Run the following in the repository folder.

```powershell
docker compose up -d
docker compose logs -f ingest
```

Wait for `COMMITTED` or `UNCHANGED`. In SSMS connect to `127.0.0.1,1433` (or your configured port) using SQL Server Authentication, `impactgraph_reader`, the `IMPACTGRAPH_PASSWORD` value and database `ImpactGraph_Source`. Trust the local container certificate.

The standard delivery contains 3,000,000 rows and preserves the source defects for ETL exercises. Starting with a changed CSV bundle automatically backs up and replaces the source rows, including local edits. Read the [Docker guide](docs/DOCKER.md) before refreshing or restoring.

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

## How it works

1. **Collect** source data from network performance metrics, CDRs, and complaint records.
2. **Prepare** the data by validating, cleaning, and transforming it into a consistent format.
3. **Correlate** abnormal network conditions and related customer events using time, tower ID, and geographic proximity.
4. **Measure impact** by identifying affected locations and towers, failed calls, and relevant complaints.
5. **Audit and recover** pipeline executions, recording run and task status, timestamps, and error details to support investigation and reprocessing.
6. **Monitor SLAs** by comparing observed service availability and incident resolution times with each business customer's contractual commitments.
7. **Explore** the resulting operational picture through a unified dashboard.

## Key capabilities

### Incident correlation and customer impact

ImpactGraph is designed to connect network anomalies with events from other data sources. Correlated incidents can be reviewed alongside affected towers and locations, failed calls, and customer complaints to help teams assess severity and prioritize response.

### Pipeline auditing and recovery

Pipeline audit history is intended to make execution outcomes traceable. It records successful and failed runs or tasks, relevant timing, and error details. Recovery workflows can use this history to identify failed work and reprocess it without losing visibility into previous attempts.

### Business-customer SLA monitoring

SLA monitoring evaluates service quality against the commitments associated with each business customer. The dashboard is intended to highlight:

- Service availability over the relevant measurement period.
- Incident resolution times compared with contractual targets.
- SLA breaches and incidents requiring attention.

Availability calculations, measurement windows, exclusions, and resolution-time targets must follow the applicable customer contract; they should not be assumed to be identical for every customer.

### Interactive dashboard

The planned dashboard provides a unified view of:

- Network incidents, locations, and severity.
- Affected towers, failed calls, and complaints.
- Pipeline execution status, errors, and recovery history.
- Business-customer availability and resolution-time compliance.

## Data domains

| Source | Intended use |
| --- | --- |
| Network performance metrics | Detect abnormal service or network conditions |
| Call Detail Records (CDRs) | Measure call failures and correlate customer impact |
| Customer complaints | Add customer-reported symptoms and impact context |
| Tower and geographic data | Relate events by network location and proximity |
| Business-customer contracts | Define SLA targets and applicable measurement rules |
| Pipeline audit logs | Track executions, failures, errors, and reprocessing |

## Project structure and setup

The repository is being initialized. Source layout, supported technologies, configuration, and run instructions will be documented here once they are established. No implementation or runnable setup is available yet.

## Roadmap

- Define source data schemas and validation rules.
- Implement ingestion, cleaning, and transformation for the source datasets.
- Develop network anomaly detection and event correlation.
- Add customer-impact measurements and incident severity.
- Implement pipeline audit logging and failed-task recovery.
- Add contract-aware business-customer SLA evaluation.
- Build the interactive dashboard and document deployment and usage.

## Data handling

Operational records such as CDRs and complaint data may contain sensitive or identifying information. Use authorized data, minimize personal data, and apply appropriate access controls, retention limits, and anonymization or pseudonymization before using real customer records.
