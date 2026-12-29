# Source and staging layout

ImpactGraph_Source has four business schemas and a separate technical audit schema. CRM owns contracts and targets. Monitoring owns network observations and SLA results. The source database uses clean data so SQL Server can enforce the cross-domain keys. File names remain stable for existing consumers. For example, cdr_call_records.csv loads into cdr.call_records. Keep the original identifier in the issue ledger and staging tables.

## Upgrade

1. Replace the former database.schema setting with database.staging_database and set database.database to the new source name. Choose distinct, fresh targets. Existing dbo and raw installations are left intact.
2. Generate the seven scripts with python scripts/generate_ddl.py and execute them in order in SSMS. Script 01 creates both databases if absent. Scripts 02 to 05 build the source. Scripts 06 and 07 build staging and views.
3. Regenerate data with python scripts/generate_data.py to enforce successful Wi-Fi authentication coverage and unique customer start times within each service. For CSV copies of the Parquet run, use python scripts/export_csv.py.
4. Load clean files with python scripts/load_sqlserver.py and staging with python scripts/load_sqlserver.py --raw. Each destination must be empty before its first load. Neither script truncates an existing table.

## Row classification

ImpactGraph_Staging.raw contains the 34 original table names plus dq_issues, a technical ledger outside source row counts. The rejected and validated schemas have views of the raw tables. EXISTS on table name and primary key prevents duplicate issues from multiplying rows. Validated means no injected issue on that row. A related parent can still be rejected. Use the clean source for referentially complete analysis. These views rely on the simulator's ledger and do not independently detect arbitrary real-world errors.

For each staging table the raw count equals the validated count plus the rejected count. Check this in ImpactGraph_Staging after the raw load.

```sql
SELECT (SELECT COUNT_BIG(*) FROM raw.cdr_call_records) AS all_calls,
       (SELECT COUNT_BIG(*) FROM validated.cdr_call_records) AS unaffected,
       (SELECT COUNT_BIG(*) FROM rejected.cdr_call_records) AS affected
```

## File stem to source table

File stem | Source table
---|---
cdr_data_disconnect_reasons | cdr.data_disconnect_reasons
cdr_call_failure_reasons | cdr.call_failure_reasons
cdr_apn_profiles | cdr.apn_profiles
inv_areas | inventory.areas
network_metric_thresholds | monitoring.network_metric_thresholds
pipeline_audit_log | audit.pipeline_audit_log
cdr_network_types | cdr.network_types
cdr_wifi_disconnect_reasons | cdr.wifi_disconnect_reasons
cdr_wifi_auth_failure_reasons | cdr.wifi_auth_failure_reasons
crm_customers | crm.customers
inv_sites | inventory.sites
crm_contracts | crm.contracts
crm_subscriptions | crm.subscriptions
crm_complaints | crm.complaints
inv_towers | inventory.towers
cdr_call_records | cdr.call_records
cdr_data_sessions | cdr.data_sessions
crm_contract_sla_targets | crm.contract_sla_targets
crm_interactions | crm.interactions
inv_cells | inventory.cells
inv_network_assets | inventory.network_assets
network_metrics | monitoring.network_metrics
network_incidents | monitoring.network_incidents
cdr_call_events | cdr.call_events
cdr_wifi_sessions | cdr.wifi_sessions
cdr_data_usage_records | cdr.data_usage_records
cdr_data_session_events | cdr.data_session_events
inv_asset_status_history | inventory.asset_status_history
sla_measurements | monitoring.sla_measurements
cdr_wifi_usage_records | cdr.wifi_usage_records
cdr_wifi_auth_events | cdr.wifi_auth_events
sla_breaches | monitoring.sla_breaches
sla_breach_evidence | monitoring.sla_breach_evidence
sla_penalties | monitoring.sla_penalties
