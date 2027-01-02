USE [ImpactGraph_Source];
GO
CREATE TABLE [cdr].[data_disconnect_reasons] (
  [disconnect_reason_code] BIGINT NOT NULL,
  [reason_name] NVARCHAR(255) NULL,
  [reason_category] NVARCHAR(255) NULL,
  [description] NVARCHAR(255) NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [cdr].[call_failure_reasons] (
  [failure_code] BIGINT NOT NULL,
  [failure_name] NVARCHAR(255) NULL,
  [failure_category] NVARCHAR(255) NULL,
  [description] NVARCHAR(255) NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [cdr].[apn_profiles] (
  [apn_id] BIGINT NOT NULL,
  [apn_name] NVARCHAR(255) NULL,
  [apn_type] NVARCHAR(255) NULL,
  [ip_protocol] NVARCHAR(255) NULL,
  [service_category] NVARCHAR(255) NULL,
  [apn_status] NVARCHAR(255) NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [inventory].[areas] (
  [area_id] BIGINT NOT NULL,
  [area_name] NVARCHAR(255) NULL,
  [city] NVARCHAR(255) NULL,
  [region] NVARCHAR(255) NULL,
  [area_type] NVARCHAR(255) NULL,
  [governorate] NVARCHAR(255) NULL
);
GO
CREATE TABLE [monitoring].[network_metric_thresholds] (
  [threshold_id] BIGINT NOT NULL,
  [metric_name] NVARCHAR(255) NULL,
  [network_type] NVARCHAR(255) NULL,
  [warning_threshold] FLOAT NULL,
  [critical_threshold] FLOAT NULL,
  [comparison_operator] NVARCHAR(255) NULL,
  [effective_from] DATETIME2(3) NULL,
  [effective_to] DATETIME2(3) NULL
);
GO
CREATE TABLE [audit].[pipeline_audit_log] (
  [run_id] BIGINT NOT NULL,
  [pipeline_name] NVARCHAR(255) NULL,
  [source_system] NVARCHAR(255) NULL,
  [start_time] DATETIME2(3) NULL,
  [end_time] DATETIME2(3) NULL,
  [duration_seconds] INT NULL,
  [run_status] NVARCHAR(255) NULL,
  [records_processed] BIGINT NULL,
  [records_failed] BIGINT NULL,
  [last_successful_step] NVARCHAR(255) NULL,
  [failed_step] NVARCHAR(255) NULL,
  [error_message] NVARCHAR(255) NULL,
  [retry_count] INT NULL
);
GO
CREATE TABLE [cdr].[network_types] (
  [network_type_id] BIGINT NOT NULL,
  [network_type_code] NVARCHAR(255) NULL,
  [network_type_name] NVARCHAR(255) NULL,
  [technology_generation] NVARCHAR(255) NULL,
  [description] NVARCHAR(255) NULL,
  [network_status] NVARCHAR(255) NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [cdr].[wifi_disconnect_reasons] (
  [disconnect_reason_code] BIGINT NOT NULL,
  [reason_name] NVARCHAR(255) NULL,
  [reason_category] NVARCHAR(255) NULL,
  [description] NVARCHAR(255) NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [cdr].[wifi_auth_failure_reasons] (
  [auth_failure_code] BIGINT NOT NULL,
  [failure_name] NVARCHAR(255) NULL,
  [failure_category] NVARCHAR(255) NULL,
  [description] NVARCHAR(255) NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [crm].[customers] (
  [customer_id] BIGINT NOT NULL,
  [registration_date] DATE NULL,
  [customer_type] NVARCHAR(255) NULL,
  [customer_segment] NVARCHAR(255) NULL,
  [subscription_type] NVARCHAR(255) NULL,
  [city] NVARCHAR(255) NULL,
  [area_id] BIGINT NULL,
  [account_status] NVARCHAR(255) NULL,
  [phone_number] VARCHAR(20) NULL,
  [full_name] NVARCHAR(255) NULL,
  [address] NVARCHAR(255) NULL
);
GO
CREATE TABLE [inventory].[sites] (
  [site_id] BIGINT NOT NULL,
  [site_name] NVARCHAR(255) NULL,
  [area_id] BIGINT NULL,
  [latitude] FLOAT NULL,
  [longitude] FLOAT NULL,
  [site_type] NVARCHAR(255) NULL,
  [site_status] NVARCHAR(255) NULL,
  [installation_date] DATE NULL
);
GO
CREATE TABLE [crm].[contracts] (
  [contract_id] BIGINT NOT NULL,
  [customer_id] BIGINT NULL,
  [contract_name] NVARCHAR(255) NULL,
  [contract_start_date] DATE NULL,
  [contract_end_date] DATE NULL,
  [contract_status] NVARCHAR(255) NULL,
  [service_area_id] BIGINT NULL
);
GO
CREATE TABLE [crm].[subscriptions] (
  [subscription_id] BIGINT NOT NULL,
  [customer_id] BIGINT NULL,
  [plan_id] BIGINT NULL,
  [plan_name] NVARCHAR(255) NULL,
  [activation_date] DATE NULL,
  [expiration_date] DATE NULL,
  [monthly_fee] DECIMAL(18,4) NULL,
  [subscription_status] NVARCHAR(255) NULL
);
GO
CREATE TABLE [crm].[complaints] (
  [complaint_id] BIGINT NOT NULL,
  [customer_id] BIGINT NULL,
  [complaint_timestamp] DATETIME2(3) NULL,
  [category] NVARCHAR(255) NULL,
  [subcategory] NVARCHAR(255) NULL,
  [description] NVARCHAR(255) NULL,
  [channel] NVARCHAR(255) NULL,
  [priority] NVARCHAR(255) NULL,
  [status] NVARCHAR(255) NULL,
  [first_response_timestamp] DATETIME2(3) NULL,
  [resolution_timestamp] DATETIME2(3) NULL,
  [resolution_type] NVARCHAR(255) NULL,
  [area_id] BIGINT NULL
);
GO
CREATE TABLE [inventory].[towers] (
  [tower_id] BIGINT NOT NULL,
  [site_id] BIGINT NULL,
  [tower_name] NVARCHAR(255) NULL,
  [technology] NVARCHAR(255) NULL,
  [tower_type] NVARCHAR(255) NULL,
  [installation_date] DATE NULL,
  [operational_status] NVARCHAR(255) NULL,
  [capacity_limit] INT NULL
);
GO
CREATE TABLE [cdr].[call_records] (
  [call_id] BIGINT NOT NULL,
  [customer_id] BIGINT NULL,
  [tower_id] BIGINT NULL,
  [call_start_time] DATETIME2(3) NULL,
  [call_answer_time] DATETIME2(3) NULL,
  [call_end_time] DATETIME2(3) NULL,
  [call_duration_sec] INT NULL,
  [call_status] NVARCHAR(255) NULL,
  [failure_code] BIGINT NULL,
  [network_type] NVARCHAR(255) NULL,
  [destination_type] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL,
  [originating_msisdn] VARCHAR(20) NULL,
  [destination_msisdn] VARCHAR(20) NULL,
  [call_direction] NVARCHAR(255) NULL,
  [initial_tower_id] BIGINT NULL,
  [network_type_id] BIGINT NULL,
  [source_system] NVARCHAR(255) NULL
);
GO
CREATE TABLE [cdr].[data_sessions] (
  [session_id] BIGINT NOT NULL,
  [customer_id] BIGINT NULL,
  [tower_id] BIGINT NULL,
  [device_id] BIGINT NULL,
  [session_start_time] DATETIME2(3) NULL,
  [session_end_time] DATETIME2(3) NULL,
  [network_type] NVARCHAR(255) NULL,
  [apn_id] BIGINT NULL,
  [session_status] NVARCHAR(255) NULL,
  [disconnect_reason_code] BIGINT NULL,
  [initial_tower_id] BIGINT NULL,
  [network_type_id] BIGINT NULL,
  [assigned_ip_address] NVARCHAR(255) NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [crm].[contract_sla_targets] (
  [sla_target_id] BIGINT NOT NULL,
  [contract_id] BIGINT NULL,
  [metric_name] NVARCHAR(255) NULL,
  [target_value] DECIMAL(18,4) NULL,
  [comparison_operator] NVARCHAR(255) NULL,
  [measurement_period] NVARCHAR(255) NULL,
  [penalty_type] NVARCHAR(255) NULL,
  [penalty_value] DECIMAL(18,4) NULL
);
GO
CREATE TABLE [crm].[interactions] (
  [interaction_id] BIGINT NOT NULL,
  [customer_id] BIGINT NULL,
  [complaint_id] BIGINT NULL,
  [interaction_timestamp] DATETIME2(3) NULL,
  [channel] NVARCHAR(255) NULL,
  [interaction_type] NVARCHAR(255) NULL,
  [agent_id] BIGINT NULL,
  [duration_seconds] INT NULL,
  [outcome] NVARCHAR(255) NULL
);
GO
CREATE TABLE [inventory].[cells] (
  [cell_id] BIGINT NOT NULL,
  [tower_id] BIGINT NULL,
  [cell_name] NVARCHAR(255) NULL,
  [sector_number] INT NULL,
  [frequency_band] NVARCHAR(255) NULL,
  [technology] NVARCHAR(255) NULL,
  [cell_status] NVARCHAR(255) NULL
);
GO
CREATE TABLE [inventory].[network_assets] (
  [asset_id] BIGINT NOT NULL,
  [site_id] BIGINT NULL,
  [tower_id] BIGINT NULL,
  [asset_name] NVARCHAR(255) NULL,
  [asset_type] NVARCHAR(255) NULL,
  [manufacturer] NVARCHAR(255) NULL,
  [model] NVARCHAR(255) NULL,
  [installation_date] DATE NULL,
  [warranty_expiry_date] DATE NULL,
  [asset_status] NVARCHAR(255) NULL
);
GO
CREATE TABLE [monitoring].[network_metrics] (
  [metric_id] BIGINT NOT NULL,
  [tower_id] BIGINT NULL,
  [measurement_timestamp] DATETIME2(3) NULL,
  [signal_strength] FLOAT NULL,
  [signal_quality] FLOAT NULL,
  [latency_ms] FLOAT NULL,
  [traffic_volume] FLOAT NULL,
  [active_connections] INT NULL,
  [packet_loss_pct] FLOAT NULL,
  [availability_status] NVARCHAR(255) NULL
);
GO
CREATE TABLE [monitoring].[network_incidents] (
  [incident_id] BIGINT NOT NULL,
  [tower_id] BIGINT NULL,
  [start_timestamp] DATETIME2(3) NULL,
  [end_timestamp] DATETIME2(3) NULL,
  [incident_type] NVARCHAR(255) NULL,
  [severity] NVARCHAR(255) NULL,
  [detection_method] NVARCHAR(255) NULL,
  [incident_status] NVARCHAR(255) NULL,
  [root_cause] NVARCHAR(255) NULL,
  [resolution_description] NVARCHAR(255) NULL
);
GO
CREATE TABLE [cdr].[call_events] (
  [event_id] BIGINT NOT NULL,
  [call_id] BIGINT NULL,
  [event_timestamp] DATETIME2(3) NULL,
  [event_type] NVARCHAR(255) NULL,
  [tower_id] BIGINT NULL,
  [event_reason] NVARCHAR(255) NULL,
  [event_sequence_no] INT NULL,
  [network_type_id] BIGINT NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [cdr].[wifi_sessions] (
  [wifi_session_id] BIGINT NOT NULL,
  [customer_id] BIGINT NULL,
  [access_point_id] BIGINT NULL,
  [start_time] DATETIME2(3) NULL,
  [end_time] DATETIME2(3) NULL,
  [session_status] NVARCHAR(255) NULL,
  [device_id] BIGINT NULL,
  [ssid] NVARCHAR(255) NULL,
  [authentication_method] NVARCHAR(255) NULL,
  [assigned_ip_address] NVARCHAR(255) NULL,
  [disconnect_reason_code] BIGINT NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [cdr].[data_usage_records] (
  [usage_record_id] BIGINT NOT NULL,
  [session_id] BIGINT NULL,
  [customer_id] BIGINT NULL,
  [record_start_time] DATETIME2(3) NULL,
  [record_end_time] DATETIME2(3) NULL,
  [uplink_bytes] BIGINT NULL,
  [downlink_bytes] BIGINT NULL,
  [total_bytes] BIGINT NULL,
  [network_type] NVARCHAR(255) NULL,
  [network_type_id] BIGINT NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [cdr].[data_session_events] (
  [event_id] BIGINT NOT NULL,
  [session_id] BIGINT NULL,
  [event_timestamp] DATETIME2(3) NULL,
  [event_type] NVARCHAR(255) NULL,
  [event_reason] NVARCHAR(255) NULL,
  [tower_id] BIGINT NULL,
  [event_sequence_no] INT NULL,
  [network_type_id] BIGINT NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [inventory].[asset_status_history] (
  [status_history_id] BIGINT NOT NULL,
  [asset_id] BIGINT NULL,
  [previous_status] NVARCHAR(255) NULL,
  [new_status] NVARCHAR(255) NULL,
  [change_timestamp] DATETIME2(3) NULL,
  [change_reason] NVARCHAR(255) NULL
);
GO
CREATE TABLE [monitoring].[sla_measurements] (
  [measurement_id] BIGINT NOT NULL,
  [contract_id] BIGINT NULL,
  [sla_target_id] BIGINT NULL,
  [period_start] DATE NULL,
  [period_end] DATE NULL,
  [actual_value] DECIMAL(18,4) NULL,
  [target_value] DECIMAL(18,4) NULL,
  [compliance_status] NVARCHAR(255) NULL,
  [calculation_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [cdr].[wifi_usage_records] (
  [usage_record_id] BIGINT NOT NULL,
  [wifi_session_id] BIGINT NULL,
  [upload_bytes] BIGINT NULL,
  [download_bytes] BIGINT NULL,
  [total_bytes] BIGINT NULL,
  [record_start_time] DATETIME2(3) NULL,
  [record_end_time] DATETIME2(3) NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [cdr].[wifi_auth_events] (
  [auth_event_id] BIGINT NOT NULL,
  [customer_id] BIGINT NULL,
  [access_point_id] BIGINT NULL,
  [event_timestamp] DATETIME2(3) NULL,
  [authentication_status] NVARCHAR(255) NULL,
  [failure_reason] NVARCHAR(255) NULL,
  [device_id] BIGINT NULL,
  [wifi_session_id] BIGINT NULL,
  [authentication_method] NVARCHAR(255) NULL,
  [auth_failure_code] BIGINT NULL,
  [source_system] NVARCHAR(255) NULL,
  [ingestion_timestamp] DATETIME2(3) NULL
);
GO
CREATE TABLE [monitoring].[sla_breaches] (
  [breach_id] BIGINT NOT NULL,
  [measurement_id] BIGINT NULL,
  [contract_id] BIGINT NULL,
  [breach_timestamp] DATETIME2(3) NULL,
  [breach_type] NVARCHAR(255) NULL,
  [breach_severity] NVARCHAR(255) NULL,
  [breach_status] NVARCHAR(255) NULL,
  [estimated_penalty] DECIMAL(18,4) NULL
);
GO
CREATE TABLE [monitoring].[sla_breach_evidence] (
  [evidence_id] BIGINT NOT NULL,
  [breach_id] BIGINT NULL,
  [evidence_type] NVARCHAR(255) NULL,
  [source_record_id] BIGINT NULL,
  [evidence_timestamp] DATETIME2(3) NULL,
  [evidence_description] NVARCHAR(255) NULL
);
GO
CREATE TABLE [monitoring].[sla_penalties] (
  [penalty_id] BIGINT NOT NULL,
  [breach_id] BIGINT NULL,
  [contract_id] BIGINT NULL,
  [penalty_type] NVARCHAR(255) NULL,
  [penalty_amount] DECIMAL(18,4) NULL,
  [currency] NVARCHAR(255) NULL,
  [assessment_status] NVARCHAR(255) NULL,
  [assessment_timestamp] DATETIME2(3) NULL
);
GO
