USE [ImpactGraph_Source];
GO
CREATE INDEX [IX_crm_customers_area_id] ON [crm].[customers] ([area_id]);
GO
CREATE INDEX [IX_inv_sites_area_id] ON [inventory].[sites] ([area_id]);
GO
CREATE INDEX [IX_crm_contracts_customer_id] ON [crm].[contracts] ([customer_id]);
GO
CREATE INDEX [IX_crm_contracts_service_area_id] ON [crm].[contracts] ([service_area_id]);
GO
CREATE INDEX [IX_crm_subscriptions_customer_id] ON [crm].[subscriptions] ([customer_id]);
GO
CREATE INDEX [IX_crm_complaints_customer_id] ON [crm].[complaints] ([customer_id]);
GO
CREATE INDEX [IX_crm_complaints_area_id] ON [crm].[complaints] ([area_id]);
GO
CREATE INDEX [IX_inv_towers_site_id] ON [inventory].[towers] ([site_id]);
GO
CREATE INDEX [IX_cdr_call_records_customer_id] ON [cdr].[call_records] ([customer_id]);
GO
CREATE INDEX [IX_cdr_call_records_tower_id] ON [cdr].[call_records] ([tower_id]);
GO
CREATE INDEX [IX_cdr_call_records_failure_code] ON [cdr].[call_records] ([failure_code]);
GO
CREATE INDEX [IX_cdr_call_records_initial_tower_id] ON [cdr].[call_records] ([initial_tower_id]);
GO
CREATE INDEX [IX_cdr_call_records_network_type_id] ON [cdr].[call_records] ([network_type_id]);
GO
CREATE INDEX [IX_cdr_data_sessions_customer_id] ON [cdr].[data_sessions] ([customer_id]);
GO
CREATE INDEX [IX_cdr_data_sessions_tower_id] ON [cdr].[data_sessions] ([tower_id]);
GO
CREATE INDEX [IX_cdr_data_sessions_apn_id] ON [cdr].[data_sessions] ([apn_id]);
GO
CREATE INDEX [IX_cdr_data_sessions_disconnect_reason_code] ON [cdr].[data_sessions] ([disconnect_reason_code]);
GO
CREATE INDEX [IX_cdr_data_sessions_initial_tower_id] ON [cdr].[data_sessions] ([initial_tower_id]);
GO
CREATE INDEX [IX_cdr_data_sessions_network_type_id] ON [cdr].[data_sessions] ([network_type_id]);
GO
CREATE INDEX [IX_crm_contract_sla_targets_contract_id] ON [crm].[contract_sla_targets] ([contract_id]);
GO
CREATE INDEX [IX_crm_interactions_customer_id] ON [crm].[interactions] ([customer_id]);
GO
CREATE INDEX [IX_crm_interactions_complaint_id] ON [crm].[interactions] ([complaint_id]);
GO
CREATE INDEX [IX_inv_cells_tower_id] ON [inventory].[cells] ([tower_id]);
GO
CREATE INDEX [IX_inv_network_assets_site_id] ON [inventory].[network_assets] ([site_id]);
GO
CREATE INDEX [IX_inv_network_assets_tower_id] ON [inventory].[network_assets] ([tower_id]);
GO
CREATE INDEX [IX_network_metrics_tower_id] ON [monitoring].[network_metrics] ([tower_id]);
GO
CREATE INDEX [IX_network_incidents_tower_id] ON [monitoring].[network_incidents] ([tower_id]);
GO
CREATE INDEX [IX_cdr_call_events_call_id] ON [cdr].[call_events] ([call_id]);
GO
CREATE INDEX [IX_cdr_call_events_tower_id] ON [cdr].[call_events] ([tower_id]);
GO
CREATE INDEX [IX_cdr_call_events_network_type_id] ON [cdr].[call_events] ([network_type_id]);
GO
CREATE INDEX [IX_cdr_wifi_sessions_customer_id] ON [cdr].[wifi_sessions] ([customer_id]);
GO
CREATE INDEX [IX_cdr_wifi_sessions_access_point_id] ON [cdr].[wifi_sessions] ([access_point_id]);
GO
CREATE INDEX [IX_cdr_wifi_sessions_disconnect_reason_code] ON [cdr].[wifi_sessions] ([disconnect_reason_code]);
GO
CREATE INDEX [IX_cdr_data_usage_records_session_id] ON [cdr].[data_usage_records] ([session_id]);
GO
CREATE INDEX [IX_cdr_data_usage_records_customer_id] ON [cdr].[data_usage_records] ([customer_id]);
GO
CREATE INDEX [IX_cdr_data_usage_records_network_type_id] ON [cdr].[data_usage_records] ([network_type_id]);
GO
CREATE INDEX [IX_cdr_data_session_events_session_id] ON [cdr].[data_session_events] ([session_id]);
GO
CREATE INDEX [IX_cdr_data_session_events_tower_id] ON [cdr].[data_session_events] ([tower_id]);
GO
CREATE INDEX [IX_cdr_data_session_events_network_type_id] ON [cdr].[data_session_events] ([network_type_id]);
GO
CREATE INDEX [IX_inv_asset_status_history_asset_id] ON [inventory].[asset_status_history] ([asset_id]);
GO
CREATE INDEX [IX_sla_measurements_contract_id] ON [monitoring].[sla_measurements] ([contract_id]);
GO
CREATE INDEX [IX_sla_measurements_sla_target_id] ON [monitoring].[sla_measurements] ([sla_target_id]);
GO
CREATE INDEX [IX_cdr_wifi_usage_records_wifi_session_id] ON [cdr].[wifi_usage_records] ([wifi_session_id]);
GO
CREATE INDEX [IX_cdr_wifi_auth_events_customer_id] ON [cdr].[wifi_auth_events] ([customer_id]);
GO
CREATE INDEX [IX_cdr_wifi_auth_events_access_point_id] ON [cdr].[wifi_auth_events] ([access_point_id]);
GO
CREATE INDEX [IX_cdr_wifi_auth_events_wifi_session_id] ON [cdr].[wifi_auth_events] ([wifi_session_id]);
GO
CREATE INDEX [IX_cdr_wifi_auth_events_auth_failure_code] ON [cdr].[wifi_auth_events] ([auth_failure_code]);
GO
CREATE INDEX [IX_sla_breaches_measurement_id] ON [monitoring].[sla_breaches] ([measurement_id]);
GO
CREATE INDEX [IX_sla_breaches_contract_id] ON [monitoring].[sla_breaches] ([contract_id]);
GO
CREATE INDEX [IX_sla_breach_evidence_breach_id] ON [monitoring].[sla_breach_evidence] ([breach_id]);
GO
CREATE INDEX [IX_sla_penalties_breach_id] ON [monitoring].[sla_penalties] ([breach_id]);
GO
CREATE INDEX [IX_sla_penalties_contract_id] ON [monitoring].[sla_penalties] ([contract_id]);
GO
