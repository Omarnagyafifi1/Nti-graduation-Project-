# Source database

ImpactGraph_Source contains 34 source tables across crm, cdr, inventory, monitoring and audit. CRM owns contracts and targets. Monitoring owns network observations and SLA results. No additional database, classification views or quality ledger tables are created.

## Loading source data

1. Run python scripts/generate_ddl.py. Execute scripts 01 to 05 in order against a fresh target in SSMS or sqlcmd. Earlier installations with stricter constraints require a fresh source target. The scripts never drop existing objects.
2. Use python scripts/generate_data.py to create source files if needed. The default configuration injects defects into 30% of the rows. Existing generated files can be reused without regeneration.
3. Run python scripts/load_sqlserver.py from the project root. The loader checks the SHA-256 hashes of the 34 source files using the manifest. It writes the configured CSV or Parquet files in output/data directly to the domain tables and preserves every row. The optional CSV export folder is a separate copy.
4. Build downstream ETL against these tables. Only primary keys and SQL types are enforced. Non-key fields allow nulls. Foreign keys and business uniqueness remain logical expectations in config/schema.json. Non-unique indexes support joins, including joins that reveal missing parents. No rows are filtered, repaired or assigned a quality label by SQL.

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
