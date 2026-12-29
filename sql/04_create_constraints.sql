USE [ImpactGraph_Source];
GO
ALTER TABLE [cdr].[data_disconnect_reasons] ADD CONSTRAINT [PK_cdr_data_disconnect_reasons] PRIMARY KEY ([disconnect_reason_code]);
GO
ALTER TABLE [cdr].[call_failure_reasons] ADD CONSTRAINT [PK_cdr_call_failure_reasons] PRIMARY KEY ([failure_code]);
GO
ALTER TABLE [cdr].[apn_profiles] ADD CONSTRAINT [PK_cdr_apn_profiles] PRIMARY KEY ([apn_id]);
GO
ALTER TABLE [inventory].[areas] ADD CONSTRAINT [PK_inv_areas] PRIMARY KEY ([area_id]);
GO
ALTER TABLE [monitoring].[network_metric_thresholds] ADD CONSTRAINT [PK_network_metric_thresholds] PRIMARY KEY ([threshold_id]);
GO
ALTER TABLE [audit].[pipeline_audit_log] ADD CONSTRAINT [PK_pipeline_audit_log] PRIMARY KEY ([run_id]);
GO
ALTER TABLE [cdr].[network_types] ADD CONSTRAINT [PK_cdr_network_types] PRIMARY KEY ([network_type_id]);
GO
ALTER TABLE [cdr].[wifi_disconnect_reasons] ADD CONSTRAINT [PK_cdr_wifi_disconnect_reasons] PRIMARY KEY ([disconnect_reason_code]);
GO
ALTER TABLE [cdr].[wifi_auth_failure_reasons] ADD CONSTRAINT [PK_cdr_wifi_auth_failure_reasons] PRIMARY KEY ([auth_failure_code]);
GO
ALTER TABLE [crm].[customers] ADD CONSTRAINT [PK_crm_customers] PRIMARY KEY ([customer_id]);
GO
ALTER TABLE [inventory].[sites] ADD CONSTRAINT [PK_inv_sites] PRIMARY KEY ([site_id]);
GO
ALTER TABLE [crm].[contracts] ADD CONSTRAINT [PK_crm_contracts] PRIMARY KEY ([contract_id]);
GO
ALTER TABLE [crm].[subscriptions] ADD CONSTRAINT [PK_crm_subscriptions] PRIMARY KEY ([subscription_id]);
GO
ALTER TABLE [crm].[complaints] ADD CONSTRAINT [PK_crm_complaints] PRIMARY KEY ([complaint_id]);
GO
ALTER TABLE [inventory].[towers] ADD CONSTRAINT [PK_inv_towers] PRIMARY KEY ([tower_id]);
GO
ALTER TABLE [cdr].[call_records] ADD CONSTRAINT [PK_cdr_call_records] PRIMARY KEY ([call_id]);
GO
ALTER TABLE [cdr].[data_sessions] ADD CONSTRAINT [PK_cdr_data_sessions] PRIMARY KEY ([session_id]);
GO
ALTER TABLE [crm].[contract_sla_targets] ADD CONSTRAINT [PK_crm_contract_sla_targets] PRIMARY KEY ([sla_target_id]);
GO
ALTER TABLE [crm].[interactions] ADD CONSTRAINT [PK_crm_interactions] PRIMARY KEY ([interaction_id]);
GO
ALTER TABLE [inventory].[cells] ADD CONSTRAINT [PK_inv_cells] PRIMARY KEY ([cell_id]);
GO
ALTER TABLE [inventory].[network_assets] ADD CONSTRAINT [PK_inv_network_assets] PRIMARY KEY ([asset_id]);
GO
ALTER TABLE [monitoring].[network_metrics] ADD CONSTRAINT [PK_network_metrics] PRIMARY KEY ([metric_id]);
GO
ALTER TABLE [monitoring].[network_incidents] ADD CONSTRAINT [PK_network_incidents] PRIMARY KEY ([incident_id]);
GO
ALTER TABLE [cdr].[call_events] ADD CONSTRAINT [PK_cdr_call_events] PRIMARY KEY ([event_id]);
GO
ALTER TABLE [cdr].[wifi_sessions] ADD CONSTRAINT [PK_cdr_wifi_sessions] PRIMARY KEY ([wifi_session_id]);
GO
ALTER TABLE [cdr].[data_usage_records] ADD CONSTRAINT [PK_cdr_data_usage_records] PRIMARY KEY ([usage_record_id]);
GO
ALTER TABLE [cdr].[data_session_events] ADD CONSTRAINT [PK_cdr_data_session_events] PRIMARY KEY ([event_id]);
GO
ALTER TABLE [inventory].[asset_status_history] ADD CONSTRAINT [PK_inv_asset_status_history] PRIMARY KEY ([status_history_id]);
GO
ALTER TABLE [monitoring].[sla_measurements] ADD CONSTRAINT [PK_sla_measurements] PRIMARY KEY ([measurement_id]);
GO
ALTER TABLE [cdr].[wifi_usage_records] ADD CONSTRAINT [PK_cdr_wifi_usage_records] PRIMARY KEY ([usage_record_id]);
GO
ALTER TABLE [cdr].[wifi_auth_events] ADD CONSTRAINT [PK_cdr_wifi_auth_events] PRIMARY KEY ([auth_event_id]);
GO
ALTER TABLE [monitoring].[sla_breaches] ADD CONSTRAINT [PK_sla_breaches] PRIMARY KEY ([breach_id]);
GO
ALTER TABLE [monitoring].[sla_breach_evidence] ADD CONSTRAINT [PK_sla_breach_evidence] PRIMARY KEY ([evidence_id]);
GO
ALTER TABLE [monitoring].[sla_penalties] ADD CONSTRAINT [PK_sla_penalties] PRIMARY KEY ([penalty_id]);
GO
