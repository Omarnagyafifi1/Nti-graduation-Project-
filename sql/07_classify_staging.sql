USE [ImpactGraph_Staging];
GO
CREATE VIEW [rejected].[cdr_data_disconnect_reasons] AS SELECT r.* FROM [raw].[cdr_data_disconnect_reasons] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_data_disconnect_reasons' AND d.record_primary_key = r.[disconnect_reason_code]);
GO
CREATE VIEW [validated].[cdr_data_disconnect_reasons] AS SELECT r.* FROM [raw].[cdr_data_disconnect_reasons] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_data_disconnect_reasons' AND d.record_primary_key = r.[disconnect_reason_code]);
GO
CREATE VIEW [rejected].[cdr_call_failure_reasons] AS SELECT r.* FROM [raw].[cdr_call_failure_reasons] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_call_failure_reasons' AND d.record_primary_key = r.[failure_code]);
GO
CREATE VIEW [validated].[cdr_call_failure_reasons] AS SELECT r.* FROM [raw].[cdr_call_failure_reasons] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_call_failure_reasons' AND d.record_primary_key = r.[failure_code]);
GO
CREATE VIEW [rejected].[cdr_apn_profiles] AS SELECT r.* FROM [raw].[cdr_apn_profiles] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_apn_profiles' AND d.record_primary_key = r.[apn_id]);
GO
CREATE VIEW [validated].[cdr_apn_profiles] AS SELECT r.* FROM [raw].[cdr_apn_profiles] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_apn_profiles' AND d.record_primary_key = r.[apn_id]);
GO
CREATE VIEW [rejected].[inv_areas] AS SELECT r.* FROM [raw].[inv_areas] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'inv_areas' AND d.record_primary_key = r.[area_id]);
GO
CREATE VIEW [validated].[inv_areas] AS SELECT r.* FROM [raw].[inv_areas] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'inv_areas' AND d.record_primary_key = r.[area_id]);
GO
CREATE VIEW [rejected].[network_metric_thresholds] AS SELECT r.* FROM [raw].[network_metric_thresholds] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'network_metric_thresholds' AND d.record_primary_key = r.[threshold_id]);
GO
CREATE VIEW [validated].[network_metric_thresholds] AS SELECT r.* FROM [raw].[network_metric_thresholds] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'network_metric_thresholds' AND d.record_primary_key = r.[threshold_id]);
GO
CREATE VIEW [rejected].[pipeline_audit_log] AS SELECT r.* FROM [raw].[pipeline_audit_log] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'pipeline_audit_log' AND d.record_primary_key = r.[run_id]);
GO
CREATE VIEW [validated].[pipeline_audit_log] AS SELECT r.* FROM [raw].[pipeline_audit_log] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'pipeline_audit_log' AND d.record_primary_key = r.[run_id]);
GO
CREATE VIEW [rejected].[cdr_network_types] AS SELECT r.* FROM [raw].[cdr_network_types] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_network_types' AND d.record_primary_key = r.[network_type_id]);
GO
CREATE VIEW [validated].[cdr_network_types] AS SELECT r.* FROM [raw].[cdr_network_types] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_network_types' AND d.record_primary_key = r.[network_type_id]);
GO
CREATE VIEW [rejected].[cdr_wifi_disconnect_reasons] AS SELECT r.* FROM [raw].[cdr_wifi_disconnect_reasons] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_wifi_disconnect_reasons' AND d.record_primary_key = r.[disconnect_reason_code]);
GO
CREATE VIEW [validated].[cdr_wifi_disconnect_reasons] AS SELECT r.* FROM [raw].[cdr_wifi_disconnect_reasons] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_wifi_disconnect_reasons' AND d.record_primary_key = r.[disconnect_reason_code]);
GO
CREATE VIEW [rejected].[cdr_wifi_auth_failure_reasons] AS SELECT r.* FROM [raw].[cdr_wifi_auth_failure_reasons] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_wifi_auth_failure_reasons' AND d.record_primary_key = r.[auth_failure_code]);
GO
CREATE VIEW [validated].[cdr_wifi_auth_failure_reasons] AS SELECT r.* FROM [raw].[cdr_wifi_auth_failure_reasons] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_wifi_auth_failure_reasons' AND d.record_primary_key = r.[auth_failure_code]);
GO
CREATE VIEW [rejected].[crm_customers] AS SELECT r.* FROM [raw].[crm_customers] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'crm_customers' AND d.record_primary_key = r.[customer_id]);
GO
CREATE VIEW [validated].[crm_customers] AS SELECT r.* FROM [raw].[crm_customers] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'crm_customers' AND d.record_primary_key = r.[customer_id]);
GO
CREATE VIEW [rejected].[inv_sites] AS SELECT r.* FROM [raw].[inv_sites] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'inv_sites' AND d.record_primary_key = r.[site_id]);
GO
CREATE VIEW [validated].[inv_sites] AS SELECT r.* FROM [raw].[inv_sites] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'inv_sites' AND d.record_primary_key = r.[site_id]);
GO
CREATE VIEW [rejected].[crm_contracts] AS SELECT r.* FROM [raw].[crm_contracts] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'crm_contracts' AND d.record_primary_key = r.[contract_id]);
GO
CREATE VIEW [validated].[crm_contracts] AS SELECT r.* FROM [raw].[crm_contracts] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'crm_contracts' AND d.record_primary_key = r.[contract_id]);
GO
CREATE VIEW [rejected].[crm_subscriptions] AS SELECT r.* FROM [raw].[crm_subscriptions] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'crm_subscriptions' AND d.record_primary_key = r.[subscription_id]);
GO
CREATE VIEW [validated].[crm_subscriptions] AS SELECT r.* FROM [raw].[crm_subscriptions] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'crm_subscriptions' AND d.record_primary_key = r.[subscription_id]);
GO
CREATE VIEW [rejected].[crm_complaints] AS SELECT r.* FROM [raw].[crm_complaints] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'crm_complaints' AND d.record_primary_key = r.[complaint_id]);
GO
CREATE VIEW [validated].[crm_complaints] AS SELECT r.* FROM [raw].[crm_complaints] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'crm_complaints' AND d.record_primary_key = r.[complaint_id]);
GO
CREATE VIEW [rejected].[inv_towers] AS SELECT r.* FROM [raw].[inv_towers] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'inv_towers' AND d.record_primary_key = r.[tower_id]);
GO
CREATE VIEW [validated].[inv_towers] AS SELECT r.* FROM [raw].[inv_towers] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'inv_towers' AND d.record_primary_key = r.[tower_id]);
GO
CREATE VIEW [rejected].[cdr_call_records] AS SELECT r.* FROM [raw].[cdr_call_records] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_call_records' AND d.record_primary_key = r.[call_id]);
GO
CREATE VIEW [validated].[cdr_call_records] AS SELECT r.* FROM [raw].[cdr_call_records] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_call_records' AND d.record_primary_key = r.[call_id]);
GO
CREATE VIEW [rejected].[cdr_data_sessions] AS SELECT r.* FROM [raw].[cdr_data_sessions] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_data_sessions' AND d.record_primary_key = r.[session_id]);
GO
CREATE VIEW [validated].[cdr_data_sessions] AS SELECT r.* FROM [raw].[cdr_data_sessions] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_data_sessions' AND d.record_primary_key = r.[session_id]);
GO
CREATE VIEW [rejected].[crm_contract_sla_targets] AS SELECT r.* FROM [raw].[crm_contract_sla_targets] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'crm_contract_sla_targets' AND d.record_primary_key = r.[sla_target_id]);
GO
CREATE VIEW [validated].[crm_contract_sla_targets] AS SELECT r.* FROM [raw].[crm_contract_sla_targets] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'crm_contract_sla_targets' AND d.record_primary_key = r.[sla_target_id]);
GO
CREATE VIEW [rejected].[crm_interactions] AS SELECT r.* FROM [raw].[crm_interactions] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'crm_interactions' AND d.record_primary_key = r.[interaction_id]);
GO
CREATE VIEW [validated].[crm_interactions] AS SELECT r.* FROM [raw].[crm_interactions] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'crm_interactions' AND d.record_primary_key = r.[interaction_id]);
GO
CREATE VIEW [rejected].[inv_cells] AS SELECT r.* FROM [raw].[inv_cells] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'inv_cells' AND d.record_primary_key = r.[cell_id]);
GO
CREATE VIEW [validated].[inv_cells] AS SELECT r.* FROM [raw].[inv_cells] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'inv_cells' AND d.record_primary_key = r.[cell_id]);
GO
CREATE VIEW [rejected].[inv_network_assets] AS SELECT r.* FROM [raw].[inv_network_assets] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'inv_network_assets' AND d.record_primary_key = r.[asset_id]);
GO
CREATE VIEW [validated].[inv_network_assets] AS SELECT r.* FROM [raw].[inv_network_assets] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'inv_network_assets' AND d.record_primary_key = r.[asset_id]);
GO
CREATE VIEW [rejected].[network_metrics] AS SELECT r.* FROM [raw].[network_metrics] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'network_metrics' AND d.record_primary_key = r.[metric_id]);
GO
CREATE VIEW [validated].[network_metrics] AS SELECT r.* FROM [raw].[network_metrics] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'network_metrics' AND d.record_primary_key = r.[metric_id]);
GO
CREATE VIEW [rejected].[network_incidents] AS SELECT r.* FROM [raw].[network_incidents] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'network_incidents' AND d.record_primary_key = r.[incident_id]);
GO
CREATE VIEW [validated].[network_incidents] AS SELECT r.* FROM [raw].[network_incidents] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'network_incidents' AND d.record_primary_key = r.[incident_id]);
GO
CREATE VIEW [rejected].[cdr_call_events] AS SELECT r.* FROM [raw].[cdr_call_events] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_call_events' AND d.record_primary_key = r.[event_id]);
GO
CREATE VIEW [validated].[cdr_call_events] AS SELECT r.* FROM [raw].[cdr_call_events] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_call_events' AND d.record_primary_key = r.[event_id]);
GO
CREATE VIEW [rejected].[cdr_wifi_sessions] AS SELECT r.* FROM [raw].[cdr_wifi_sessions] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_wifi_sessions' AND d.record_primary_key = r.[wifi_session_id]);
GO
CREATE VIEW [validated].[cdr_wifi_sessions] AS SELECT r.* FROM [raw].[cdr_wifi_sessions] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_wifi_sessions' AND d.record_primary_key = r.[wifi_session_id]);
GO
CREATE VIEW [rejected].[cdr_data_usage_records] AS SELECT r.* FROM [raw].[cdr_data_usage_records] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_data_usage_records' AND d.record_primary_key = r.[usage_record_id]);
GO
CREATE VIEW [validated].[cdr_data_usage_records] AS SELECT r.* FROM [raw].[cdr_data_usage_records] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_data_usage_records' AND d.record_primary_key = r.[usage_record_id]);
GO
CREATE VIEW [rejected].[cdr_data_session_events] AS SELECT r.* FROM [raw].[cdr_data_session_events] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_data_session_events' AND d.record_primary_key = r.[event_id]);
GO
CREATE VIEW [validated].[cdr_data_session_events] AS SELECT r.* FROM [raw].[cdr_data_session_events] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_data_session_events' AND d.record_primary_key = r.[event_id]);
GO
CREATE VIEW [rejected].[inv_asset_status_history] AS SELECT r.* FROM [raw].[inv_asset_status_history] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'inv_asset_status_history' AND d.record_primary_key = r.[status_history_id]);
GO
CREATE VIEW [validated].[inv_asset_status_history] AS SELECT r.* FROM [raw].[inv_asset_status_history] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'inv_asset_status_history' AND d.record_primary_key = r.[status_history_id]);
GO
CREATE VIEW [rejected].[sla_measurements] AS SELECT r.* FROM [raw].[sla_measurements] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'sla_measurements' AND d.record_primary_key = r.[measurement_id]);
GO
CREATE VIEW [validated].[sla_measurements] AS SELECT r.* FROM [raw].[sla_measurements] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'sla_measurements' AND d.record_primary_key = r.[measurement_id]);
GO
CREATE VIEW [rejected].[cdr_wifi_usage_records] AS SELECT r.* FROM [raw].[cdr_wifi_usage_records] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_wifi_usage_records' AND d.record_primary_key = r.[usage_record_id]);
GO
CREATE VIEW [validated].[cdr_wifi_usage_records] AS SELECT r.* FROM [raw].[cdr_wifi_usage_records] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_wifi_usage_records' AND d.record_primary_key = r.[usage_record_id]);
GO
CREATE VIEW [rejected].[cdr_wifi_auth_events] AS SELECT r.* FROM [raw].[cdr_wifi_auth_events] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_wifi_auth_events' AND d.record_primary_key = r.[auth_event_id]);
GO
CREATE VIEW [validated].[cdr_wifi_auth_events] AS SELECT r.* FROM [raw].[cdr_wifi_auth_events] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'cdr_wifi_auth_events' AND d.record_primary_key = r.[auth_event_id]);
GO
CREATE VIEW [rejected].[sla_breaches] AS SELECT r.* FROM [raw].[sla_breaches] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'sla_breaches' AND d.record_primary_key = r.[breach_id]);
GO
CREATE VIEW [validated].[sla_breaches] AS SELECT r.* FROM [raw].[sla_breaches] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'sla_breaches' AND d.record_primary_key = r.[breach_id]);
GO
CREATE VIEW [rejected].[sla_breach_evidence] AS SELECT r.* FROM [raw].[sla_breach_evidence] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'sla_breach_evidence' AND d.record_primary_key = r.[evidence_id]);
GO
CREATE VIEW [validated].[sla_breach_evidence] AS SELECT r.* FROM [raw].[sla_breach_evidence] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'sla_breach_evidence' AND d.record_primary_key = r.[evidence_id]);
GO
CREATE VIEW [rejected].[sla_penalties] AS SELECT r.* FROM [raw].[sla_penalties] r WHERE EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'sla_penalties' AND d.record_primary_key = r.[penalty_id]);
GO
CREATE VIEW [validated].[sla_penalties] AS SELECT r.* FROM [raw].[sla_penalties] r WHERE NOT EXISTS (SELECT 1 FROM [raw].[dq_issues] d WHERE d.table_name = 'sla_penalties' AND d.record_primary_key = r.[penalty_id]);
GO
