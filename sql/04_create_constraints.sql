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
ALTER TABLE [crm].[customers] ADD CONSTRAINT [FK_crm_customers_area_id] FOREIGN KEY ([area_id]) REFERENCES [inventory].[areas] ([area_id]);
GO
ALTER TABLE [crm].[customers] ADD CONSTRAINT [UQ_crm_customers] UNIQUE (phone_number);
GO
ALTER TABLE [inventory].[sites] ADD CONSTRAINT [PK_inv_sites] PRIMARY KEY ([site_id]);
GO
ALTER TABLE [inventory].[sites] ADD CONSTRAINT [FK_inv_sites_area_id] FOREIGN KEY ([area_id]) REFERENCES [inventory].[areas] ([area_id]);
GO
ALTER TABLE [crm].[contracts] ADD CONSTRAINT [PK_crm_contracts] PRIMARY KEY ([contract_id]);
GO
ALTER TABLE [crm].[contracts] ADD CONSTRAINT [FK_crm_contracts_customer_id] FOREIGN KEY ([customer_id]) REFERENCES [crm].[customers] ([customer_id]);
GO
ALTER TABLE [crm].[contracts] ADD CONSTRAINT [FK_crm_contracts_service_area_id] FOREIGN KEY ([service_area_id]) REFERENCES [inventory].[areas] ([area_id]);
GO
ALTER TABLE [crm].[subscriptions] ADD CONSTRAINT [PK_crm_subscriptions] PRIMARY KEY ([subscription_id]);
GO
ALTER TABLE [crm].[subscriptions] ADD CONSTRAINT [FK_crm_subscriptions_customer_id] FOREIGN KEY ([customer_id]) REFERENCES [crm].[customers] ([customer_id]);
GO
ALTER TABLE [crm].[complaints] ADD CONSTRAINT [PK_crm_complaints] PRIMARY KEY ([complaint_id]);
GO
ALTER TABLE [crm].[complaints] ADD CONSTRAINT [FK_crm_complaints_customer_id] FOREIGN KEY ([customer_id]) REFERENCES [crm].[customers] ([customer_id]);
GO
ALTER TABLE [crm].[complaints] ADD CONSTRAINT [FK_crm_complaints_area_id] FOREIGN KEY ([area_id]) REFERENCES [inventory].[areas] ([area_id]);
GO
ALTER TABLE [inventory].[towers] ADD CONSTRAINT [PK_inv_towers] PRIMARY KEY ([tower_id]);
GO
ALTER TABLE [inventory].[towers] ADD CONSTRAINT [FK_inv_towers_site_id] FOREIGN KEY ([site_id]) REFERENCES [inventory].[sites] ([site_id]);
GO
ALTER TABLE [cdr].[call_records] ADD CONSTRAINT [PK_cdr_call_records] PRIMARY KEY ([call_id]);
GO
ALTER TABLE [cdr].[call_records] ADD CONSTRAINT [FK_cdr_call_records_customer_id] FOREIGN KEY ([customer_id]) REFERENCES [crm].[customers] ([customer_id]);
GO
ALTER TABLE [cdr].[call_records] ADD CONSTRAINT [FK_cdr_call_records_tower_id] FOREIGN KEY ([tower_id]) REFERENCES [inventory].[towers] ([tower_id]);
GO
ALTER TABLE [cdr].[call_records] ADD CONSTRAINT [FK_cdr_call_records_failure_code] FOREIGN KEY ([failure_code]) REFERENCES [cdr].[call_failure_reasons] ([failure_code]);
GO
ALTER TABLE [cdr].[call_records] ADD CONSTRAINT [FK_cdr_call_records_initial_tower_id] FOREIGN KEY ([initial_tower_id]) REFERENCES [inventory].[towers] ([tower_id]);
GO
ALTER TABLE [cdr].[call_records] ADD CONSTRAINT [FK_cdr_call_records_network_type_id] FOREIGN KEY ([network_type_id]) REFERENCES [cdr].[network_types] ([network_type_id]);
GO
ALTER TABLE [cdr].[data_sessions] ADD CONSTRAINT [PK_cdr_data_sessions] PRIMARY KEY ([session_id]);
GO
ALTER TABLE [cdr].[data_sessions] ADD CONSTRAINT [FK_cdr_data_sessions_customer_id] FOREIGN KEY ([customer_id]) REFERENCES [crm].[customers] ([customer_id]);
GO
ALTER TABLE [cdr].[data_sessions] ADD CONSTRAINT [FK_cdr_data_sessions_tower_id] FOREIGN KEY ([tower_id]) REFERENCES [inventory].[towers] ([tower_id]);
GO
ALTER TABLE [cdr].[data_sessions] ADD CONSTRAINT [FK_cdr_data_sessions_apn_id] FOREIGN KEY ([apn_id]) REFERENCES [cdr].[apn_profiles] ([apn_id]);
GO
ALTER TABLE [cdr].[data_sessions] ADD CONSTRAINT [FK_cdr_data_sessions_disconnect_reason_code] FOREIGN KEY ([disconnect_reason_code]) REFERENCES [cdr].[data_disconnect_reasons] ([disconnect_reason_code]);
GO
ALTER TABLE [cdr].[data_sessions] ADD CONSTRAINT [FK_cdr_data_sessions_initial_tower_id] FOREIGN KEY ([initial_tower_id]) REFERENCES [inventory].[towers] ([tower_id]);
GO
ALTER TABLE [cdr].[data_sessions] ADD CONSTRAINT [FK_cdr_data_sessions_network_type_id] FOREIGN KEY ([network_type_id]) REFERENCES [cdr].[network_types] ([network_type_id]);
GO
ALTER TABLE [crm].[contract_sla_targets] ADD CONSTRAINT [PK_crm_contract_sla_targets] PRIMARY KEY ([sla_target_id]);
GO
ALTER TABLE [crm].[contract_sla_targets] ADD CONSTRAINT [FK_crm_contract_sla_targets_contract_id] FOREIGN KEY ([contract_id]) REFERENCES [crm].[contracts] ([contract_id]);
GO
ALTER TABLE [crm].[interactions] ADD CONSTRAINT [PK_crm_interactions] PRIMARY KEY ([interaction_id]);
GO
ALTER TABLE [crm].[interactions] ADD CONSTRAINT [FK_crm_interactions_customer_id] FOREIGN KEY ([customer_id]) REFERENCES [crm].[customers] ([customer_id]);
GO
ALTER TABLE [crm].[interactions] ADD CONSTRAINT [FK_crm_interactions_complaint_id] FOREIGN KEY ([complaint_id]) REFERENCES [crm].[complaints] ([complaint_id]);
GO
ALTER TABLE [inventory].[cells] ADD CONSTRAINT [PK_inv_cells] PRIMARY KEY ([cell_id]);
GO
ALTER TABLE [inventory].[cells] ADD CONSTRAINT [FK_inv_cells_tower_id] FOREIGN KEY ([tower_id]) REFERENCES [inventory].[towers] ([tower_id]);
GO
ALTER TABLE [inventory].[network_assets] ADD CONSTRAINT [PK_inv_network_assets] PRIMARY KEY ([asset_id]);
GO
ALTER TABLE [inventory].[network_assets] ADD CONSTRAINT [FK_inv_network_assets_site_id] FOREIGN KEY ([site_id]) REFERENCES [inventory].[sites] ([site_id]);
GO
ALTER TABLE [inventory].[network_assets] ADD CONSTRAINT [FK_inv_network_assets_tower_id] FOREIGN KEY ([tower_id]) REFERENCES [inventory].[towers] ([tower_id]);
GO
ALTER TABLE [monitoring].[network_metrics] ADD CONSTRAINT [PK_network_metrics] PRIMARY KEY ([metric_id]);
GO
ALTER TABLE [monitoring].[network_metrics] ADD CONSTRAINT [FK_network_metrics_tower_id] FOREIGN KEY ([tower_id]) REFERENCES [inventory].[towers] ([tower_id]);
GO
ALTER TABLE [monitoring].[network_incidents] ADD CONSTRAINT [PK_network_incidents] PRIMARY KEY ([incident_id]);
GO
ALTER TABLE [monitoring].[network_incidents] ADD CONSTRAINT [FK_network_incidents_tower_id] FOREIGN KEY ([tower_id]) REFERENCES [inventory].[towers] ([tower_id]);
GO
ALTER TABLE [cdr].[call_events] ADD CONSTRAINT [PK_cdr_call_events] PRIMARY KEY ([event_id]);
GO
ALTER TABLE [cdr].[call_events] ADD CONSTRAINT [FK_cdr_call_events_call_id] FOREIGN KEY ([call_id]) REFERENCES [cdr].[call_records] ([call_id]);
GO
ALTER TABLE [cdr].[call_events] ADD CONSTRAINT [FK_cdr_call_events_tower_id] FOREIGN KEY ([tower_id]) REFERENCES [inventory].[towers] ([tower_id]);
GO
ALTER TABLE [cdr].[call_events] ADD CONSTRAINT [FK_cdr_call_events_network_type_id] FOREIGN KEY ([network_type_id]) REFERENCES [cdr].[network_types] ([network_type_id]);
GO
ALTER TABLE [cdr].[wifi_sessions] ADD CONSTRAINT [PK_cdr_wifi_sessions] PRIMARY KEY ([wifi_session_id]);
GO
ALTER TABLE [cdr].[wifi_sessions] ADD CONSTRAINT [FK_cdr_wifi_sessions_customer_id] FOREIGN KEY ([customer_id]) REFERENCES [crm].[customers] ([customer_id]);
GO
ALTER TABLE [cdr].[wifi_sessions] ADD CONSTRAINT [FK_cdr_wifi_sessions_access_point_id] FOREIGN KEY ([access_point_id]) REFERENCES [inventory].[network_assets] ([asset_id]);
GO
ALTER TABLE [cdr].[wifi_sessions] ADD CONSTRAINT [FK_cdr_wifi_sessions_disconnect_reason_code] FOREIGN KEY ([disconnect_reason_code]) REFERENCES [cdr].[wifi_disconnect_reasons] ([disconnect_reason_code]);
GO
ALTER TABLE [cdr].[data_usage_records] ADD CONSTRAINT [PK_cdr_data_usage_records] PRIMARY KEY ([usage_record_id]);
GO
ALTER TABLE [cdr].[data_usage_records] ADD CONSTRAINT [FK_cdr_data_usage_records_session_id] FOREIGN KEY ([session_id]) REFERENCES [cdr].[data_sessions] ([session_id]);
GO
ALTER TABLE [cdr].[data_usage_records] ADD CONSTRAINT [FK_cdr_data_usage_records_customer_id] FOREIGN KEY ([customer_id]) REFERENCES [crm].[customers] ([customer_id]);
GO
ALTER TABLE [cdr].[data_usage_records] ADD CONSTRAINT [FK_cdr_data_usage_records_network_type_id] FOREIGN KEY ([network_type_id]) REFERENCES [cdr].[network_types] ([network_type_id]);
GO
ALTER TABLE [cdr].[data_session_events] ADD CONSTRAINT [PK_cdr_data_session_events] PRIMARY KEY ([event_id]);
GO
ALTER TABLE [cdr].[data_session_events] ADD CONSTRAINT [FK_cdr_data_session_events_session_id] FOREIGN KEY ([session_id]) REFERENCES [cdr].[data_sessions] ([session_id]);
GO
ALTER TABLE [cdr].[data_session_events] ADD CONSTRAINT [FK_cdr_data_session_events_tower_id] FOREIGN KEY ([tower_id]) REFERENCES [inventory].[towers] ([tower_id]);
GO
ALTER TABLE [cdr].[data_session_events] ADD CONSTRAINT [FK_cdr_data_session_events_network_type_id] FOREIGN KEY ([network_type_id]) REFERENCES [cdr].[network_types] ([network_type_id]);
GO
ALTER TABLE [inventory].[asset_status_history] ADD CONSTRAINT [PK_inv_asset_status_history] PRIMARY KEY ([status_history_id]);
GO
ALTER TABLE [inventory].[asset_status_history] ADD CONSTRAINT [FK_inv_asset_status_history_asset_id] FOREIGN KEY ([asset_id]) REFERENCES [inventory].[network_assets] ([asset_id]);
GO
ALTER TABLE [monitoring].[sla_measurements] ADD CONSTRAINT [PK_sla_measurements] PRIMARY KEY ([measurement_id]);
GO
ALTER TABLE [monitoring].[sla_measurements] ADD CONSTRAINT [FK_sla_measurements_contract_id] FOREIGN KEY ([contract_id]) REFERENCES [crm].[contracts] ([contract_id]);
GO
ALTER TABLE [monitoring].[sla_measurements] ADD CONSTRAINT [FK_sla_measurements_sla_target_id] FOREIGN KEY ([sla_target_id]) REFERENCES [crm].[contract_sla_targets] ([sla_target_id]);
GO
ALTER TABLE [monitoring].[sla_measurements] ADD CONSTRAINT [UQ_sla_measurements] UNIQUE (contract_id, sla_target_id, period_start, period_end);
GO
ALTER TABLE [cdr].[wifi_usage_records] ADD CONSTRAINT [PK_cdr_wifi_usage_records] PRIMARY KEY ([usage_record_id]);
GO
ALTER TABLE [cdr].[wifi_usage_records] ADD CONSTRAINT [FK_cdr_wifi_usage_records_wifi_session_id] FOREIGN KEY ([wifi_session_id]) REFERENCES [cdr].[wifi_sessions] ([wifi_session_id]);
GO
ALTER TABLE [cdr].[wifi_auth_events] ADD CONSTRAINT [PK_cdr_wifi_auth_events] PRIMARY KEY ([auth_event_id]);
GO
ALTER TABLE [cdr].[wifi_auth_events] ADD CONSTRAINT [FK_cdr_wifi_auth_events_customer_id] FOREIGN KEY ([customer_id]) REFERENCES [crm].[customers] ([customer_id]);
GO
ALTER TABLE [cdr].[wifi_auth_events] ADD CONSTRAINT [FK_cdr_wifi_auth_events_access_point_id] FOREIGN KEY ([access_point_id]) REFERENCES [inventory].[network_assets] ([asset_id]);
GO
ALTER TABLE [cdr].[wifi_auth_events] ADD CONSTRAINT [FK_cdr_wifi_auth_events_wifi_session_id] FOREIGN KEY ([wifi_session_id]) REFERENCES [cdr].[wifi_sessions] ([wifi_session_id]);
GO
ALTER TABLE [cdr].[wifi_auth_events] ADD CONSTRAINT [FK_cdr_wifi_auth_events_auth_failure_code] FOREIGN KEY ([auth_failure_code]) REFERENCES [cdr].[wifi_auth_failure_reasons] ([auth_failure_code]);
GO
ALTER TABLE [monitoring].[sla_breaches] ADD CONSTRAINT [PK_sla_breaches] PRIMARY KEY ([breach_id]);
GO
ALTER TABLE [monitoring].[sla_breaches] ADD CONSTRAINT [FK_sla_breaches_measurement_id] FOREIGN KEY ([measurement_id]) REFERENCES [monitoring].[sla_measurements] ([measurement_id]);
GO
ALTER TABLE [monitoring].[sla_breaches] ADD CONSTRAINT [FK_sla_breaches_contract_id] FOREIGN KEY ([contract_id]) REFERENCES [crm].[contracts] ([contract_id]);
GO
ALTER TABLE [monitoring].[sla_breach_evidence] ADD CONSTRAINT [PK_sla_breach_evidence] PRIMARY KEY ([evidence_id]);
GO
ALTER TABLE [monitoring].[sla_breach_evidence] ADD CONSTRAINT [FK_sla_breach_evidence_breach_id] FOREIGN KEY ([breach_id]) REFERENCES [monitoring].[sla_breaches] ([breach_id]);
GO
ALTER TABLE [monitoring].[sla_penalties] ADD CONSTRAINT [PK_sla_penalties] PRIMARY KEY ([penalty_id]);
GO
ALTER TABLE [monitoring].[sla_penalties] ADD CONSTRAINT [FK_sla_penalties_breach_id] FOREIGN KEY ([breach_id]) REFERENCES [monitoring].[sla_breaches] ([breach_id]);
GO
ALTER TABLE [monitoring].[sla_penalties] ADD CONSTRAINT [FK_sla_penalties_contract_id] FOREIGN KEY ([contract_id]) REFERENCES [crm].[contracts] ([contract_id]);
GO
