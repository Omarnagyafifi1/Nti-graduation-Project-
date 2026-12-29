USE [ImpactGraph_Source];
GO
CREATE TABLE [cdr].[data_disconnect_reasons] (
  [disconnect_reason_code] BIGINT NOT NULL,
  [reason_name] NVARCHAR(255) NOT NULL,
  [reason_category] NVARCHAR(255) NOT NULL,
  [description] NVARCHAR(255) NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [cdr].[call_failure_reasons] (
  [failure_code] BIGINT NOT NULL,
  [failure_name] NVARCHAR(255) NOT NULL,
  [failure_category] NVARCHAR(255) NOT NULL,
  [description] NVARCHAR(255) NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [cdr].[apn_profiles] (
  [apn_id] BIGINT NOT NULL,
  [apn_name] NVARCHAR(255) NOT NULL,
  [apn_type] NVARCHAR(255) NOT NULL,
  [ip_protocol] NVARCHAR(255) NOT NULL,
  [service_category] NVARCHAR(255) NOT NULL,
  [apn_status] NVARCHAR(255) NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [inventory].[areas] (
  [area_id] BIGINT NOT NULL,
  [area_name] NVARCHAR(255) NOT NULL,
  [city] NVARCHAR(255) NOT NULL,
  [region] NVARCHAR(255) NOT NULL,
  [area_type] NVARCHAR(255) NOT NULL,
  [governorate] NVARCHAR(255) NOT NULL
);
GO
CREATE TABLE [monitoring].[network_metric_thresholds] (
  [threshold_id] BIGINT NOT NULL,
  [metric_name] NVARCHAR(255) NOT NULL,
  [network_type] NVARCHAR(255) NOT NULL,
  [warning_threshold] FLOAT NOT NULL,
  [critical_threshold] FLOAT NOT NULL,
  [comparison_operator] NVARCHAR(255) NOT NULL,
  [effective_from] DATETIME2(3) NOT NULL,
  [effective_to] DATETIME2(3) NULL
);
GO
CREATE TABLE [audit].[pipeline_audit_log] (
  [run_id] BIGINT NOT NULL,
  [pipeline_name] NVARCHAR(255) NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [start_time] DATETIME2(3) NOT NULL,
  [end_time] DATETIME2(3) NOT NULL,
  [duration_seconds] INT NOT NULL,
  [run_status] NVARCHAR(255) NOT NULL,
  [records_processed] BIGINT NOT NULL,
  [records_failed] BIGINT NOT NULL,
  [last_successful_step] NVARCHAR(255) NULL,
  [failed_step] NVARCHAR(255) NULL,
  [error_message] NVARCHAR(255) NULL,
  [retry_count] INT NOT NULL
);
GO
CREATE TABLE [cdr].[network_types] (
  [network_type_id] BIGINT NOT NULL,
  [network_type_code] NVARCHAR(255) NOT NULL,
  [network_type_name] NVARCHAR(255) NOT NULL,
  [technology_generation] NVARCHAR(255) NOT NULL,
  [description] NVARCHAR(255) NOT NULL,
  [network_status] NVARCHAR(255) NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [cdr].[wifi_disconnect_reasons] (
  [disconnect_reason_code] BIGINT NOT NULL,
  [reason_name] NVARCHAR(255) NOT NULL,
  [reason_category] NVARCHAR(255) NOT NULL,
  [description] NVARCHAR(255) NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [cdr].[wifi_auth_failure_reasons] (
  [auth_failure_code] BIGINT NOT NULL,
  [failure_name] NVARCHAR(255) NOT NULL,
  [failure_category] NVARCHAR(255) NOT NULL,
  [description] NVARCHAR(255) NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [crm].[customers] (
  [customer_id] BIGINT NOT NULL,
  [registration_date] DATE NOT NULL,
  [customer_type] NVARCHAR(255) NOT NULL,
  [customer_segment] NVARCHAR(255) NOT NULL,
  [subscription_type] NVARCHAR(255) NOT NULL,
  [city] NVARCHAR(255) NOT NULL,
  [area_id] BIGINT NOT NULL,
  [account_status] NVARCHAR(255) NOT NULL,
  [phone_number] VARCHAR(20) NOT NULL,
  [full_name] NVARCHAR(255) NOT NULL,
  [address] NVARCHAR(255) NOT NULL
);
GO
CREATE TABLE [inventory].[sites] (
  [site_id] BIGINT NOT NULL,
  [site_name] NVARCHAR(255) NOT NULL,
  [area_id] BIGINT NOT NULL,
  [latitude] FLOAT NOT NULL,
  [longitude] FLOAT NOT NULL,
  [site_type] NVARCHAR(255) NOT NULL,
  [site_status] NVARCHAR(255) NOT NULL,
  [installation_date] DATE NOT NULL
);
GO
CREATE TABLE [crm].[contracts] (
  [contract_id] BIGINT NOT NULL,
  [customer_id] BIGINT NOT NULL,
  [contract_name] NVARCHAR(255) NOT NULL,
  [contract_start_date] DATE NOT NULL,
  [contract_end_date] DATE NULL,
  [contract_status] NVARCHAR(255) NOT NULL,
  [service_area_id] BIGINT NOT NULL
);
GO
CREATE TABLE [crm].[subscriptions] (
  [subscription_id] BIGINT NOT NULL,
  [customer_id] BIGINT NOT NULL,
  [plan_id] BIGINT NOT NULL,
  [plan_name] NVARCHAR(255) NOT NULL,
  [activation_date] DATE NOT NULL,
  [expiration_date] DATE NULL,
  [monthly_fee] DECIMAL(18,4) NOT NULL,
  [subscription_status] NVARCHAR(255) NOT NULL
);
GO
CREATE TABLE [crm].[complaints] (
  [complaint_id] BIGINT NOT NULL,
  [customer_id] BIGINT NOT NULL,
  [complaint_timestamp] DATETIME2(3) NOT NULL,
  [category] NVARCHAR(255) NOT NULL,
  [subcategory] NVARCHAR(255) NOT NULL,
  [description] NVARCHAR(255) NOT NULL,
  [channel] NVARCHAR(255) NOT NULL,
  [priority] NVARCHAR(255) NOT NULL,
  [status] NVARCHAR(255) NOT NULL,
  [first_response_timestamp] DATETIME2(3) NULL,
  [resolution_timestamp] DATETIME2(3) NULL,
  [resolution_type] NVARCHAR(255) NULL,
  [area_id] BIGINT NOT NULL
);
GO
CREATE TABLE [inventory].[towers] (
  [tower_id] BIGINT NOT NULL,
  [site_id] BIGINT NOT NULL,
  [tower_name] NVARCHAR(255) NOT NULL,
  [technology] NVARCHAR(255) NOT NULL,
  [tower_type] NVARCHAR(255) NOT NULL,
  [installation_date] DATE NOT NULL,
  [operational_status] NVARCHAR(255) NOT NULL,
  [capacity_limit] INT NOT NULL
);
GO
CREATE TABLE [cdr].[call_records] (
  [call_id] BIGINT NOT NULL,
  [customer_id] BIGINT NOT NULL,
  [tower_id] BIGINT NOT NULL,
  [call_start_time] DATETIME2(3) NOT NULL,
  [call_answer_time] DATETIME2(3) NULL,
  [call_end_time] DATETIME2(3) NOT NULL,
  [call_duration_sec] INT NOT NULL,
  [call_status] NVARCHAR(255) NOT NULL,
  [failure_code] BIGINT NULL,
  [network_type] NVARCHAR(255) NOT NULL,
  [destination_type] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL,
  [originating_msisdn] VARCHAR(20) NOT NULL,
  [destination_msisdn] VARCHAR(20) NOT NULL,
  [call_direction] NVARCHAR(255) NOT NULL,
  [initial_tower_id] BIGINT NOT NULL,
  [network_type_id] BIGINT NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL
);
GO
CREATE TABLE [cdr].[data_sessions] (
  [session_id] BIGINT NOT NULL,
  [customer_id] BIGINT NOT NULL,
  [tower_id] BIGINT NOT NULL,
  [device_id] BIGINT NOT NULL,
  [session_start_time] DATETIME2(3) NOT NULL,
  [session_end_time] DATETIME2(3) NOT NULL,
  [network_type] NVARCHAR(255) NOT NULL,
  [apn_id] BIGINT NOT NULL,
  [session_status] NVARCHAR(255) NOT NULL,
  [disconnect_reason_code] BIGINT NULL,
  [initial_tower_id] BIGINT NOT NULL,
  [network_type_id] BIGINT NOT NULL,
  [assigned_ip_address] NVARCHAR(255) NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [crm].[contract_sla_targets] (
  [sla_target_id] BIGINT NOT NULL,
  [contract_id] BIGINT NOT NULL,
  [metric_name] NVARCHAR(255) NOT NULL,
  [target_value] DECIMAL(18,4) NOT NULL,
  [comparison_operator] NVARCHAR(255) NOT NULL,
  [measurement_period] NVARCHAR(255) NOT NULL,
  [penalty_type] NVARCHAR(255) NOT NULL,
  [penalty_value] DECIMAL(18,4) NOT NULL
);
GO
CREATE TABLE [crm].[interactions] (
  [interaction_id] BIGINT NOT NULL,
  [customer_id] BIGINT NOT NULL,
  [complaint_id] BIGINT NULL,
  [interaction_timestamp] DATETIME2(3) NOT NULL,
  [channel] NVARCHAR(255) NOT NULL,
  [interaction_type] NVARCHAR(255) NOT NULL,
  [agent_id] BIGINT NOT NULL,
  [duration_seconds] INT NOT NULL,
  [outcome] NVARCHAR(255) NOT NULL
);
GO
CREATE TABLE [inventory].[cells] (
  [cell_id] BIGINT NOT NULL,
  [tower_id] BIGINT NOT NULL,
  [cell_name] NVARCHAR(255) NOT NULL,
  [sector_number] INT NOT NULL,
  [frequency_band] NVARCHAR(255) NOT NULL,
  [technology] NVARCHAR(255) NOT NULL,
  [cell_status] NVARCHAR(255) NOT NULL
);
GO
CREATE TABLE [inventory].[network_assets] (
  [asset_id] BIGINT NOT NULL,
  [site_id] BIGINT NOT NULL,
  [tower_id] BIGINT NOT NULL,
  [asset_name] NVARCHAR(255) NOT NULL,
  [asset_type] NVARCHAR(255) NOT NULL,
  [manufacturer] NVARCHAR(255) NOT NULL,
  [model] NVARCHAR(255) NOT NULL,
  [installation_date] DATE NOT NULL,
  [warranty_expiry_date] DATE NOT NULL,
  [asset_status] NVARCHAR(255) NOT NULL
);
GO
CREATE TABLE [monitoring].[network_metrics] (
  [metric_id] BIGINT NOT NULL,
  [tower_id] BIGINT NOT NULL,
  [measurement_timestamp] DATETIME2(3) NOT NULL,
  [signal_strength] FLOAT NOT NULL,
  [signal_quality] FLOAT NOT NULL,
  [latency_ms] FLOAT NOT NULL,
  [traffic_volume] FLOAT NOT NULL,
  [active_connections] INT NOT NULL,
  [packet_loss_pct] FLOAT NOT NULL,
  [availability_status] NVARCHAR(255) NOT NULL
);
GO
CREATE TABLE [monitoring].[network_incidents] (
  [incident_id] BIGINT NOT NULL,
  [tower_id] BIGINT NOT NULL,
  [start_timestamp] DATETIME2(3) NOT NULL,
  [end_timestamp] DATETIME2(3) NULL,
  [incident_type] NVARCHAR(255) NOT NULL,
  [severity] NVARCHAR(255) NOT NULL,
  [detection_method] NVARCHAR(255) NOT NULL,
  [incident_status] NVARCHAR(255) NOT NULL,
  [root_cause] NVARCHAR(255) NOT NULL,
  [resolution_description] NVARCHAR(255) NULL
);
GO
CREATE TABLE [cdr].[call_events] (
  [event_id] BIGINT NOT NULL,
  [call_id] BIGINT NOT NULL,
  [event_timestamp] DATETIME2(3) NOT NULL,
  [event_type] NVARCHAR(255) NOT NULL,
  [tower_id] BIGINT NOT NULL,
  [event_reason] NVARCHAR(255) NULL,
  [event_sequence_no] INT NOT NULL,
  [network_type_id] BIGINT NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [cdr].[wifi_sessions] (
  [wifi_session_id] BIGINT NOT NULL,
  [customer_id] BIGINT NOT NULL,
  [access_point_id] BIGINT NOT NULL,
  [start_time] DATETIME2(3) NOT NULL,
  [end_time] DATETIME2(3) NOT NULL,
  [session_status] NVARCHAR(255) NOT NULL,
  [device_id] BIGINT NOT NULL,
  [ssid] NVARCHAR(255) NOT NULL,
  [authentication_method] NVARCHAR(255) NOT NULL,
  [assigned_ip_address] NVARCHAR(255) NOT NULL,
  [disconnect_reason_code] BIGINT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [cdr].[data_usage_records] (
  [usage_record_id] BIGINT NOT NULL,
  [session_id] BIGINT NOT NULL,
  [customer_id] BIGINT NOT NULL,
  [record_start_time] DATETIME2(3) NOT NULL,
  [record_end_time] DATETIME2(3) NOT NULL,
  [uplink_bytes] BIGINT NOT NULL,
  [downlink_bytes] BIGINT NOT NULL,
  [total_bytes] BIGINT NOT NULL,
  [network_type] NVARCHAR(255) NOT NULL,
  [network_type_id] BIGINT NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [cdr].[data_session_events] (
  [event_id] BIGINT NOT NULL,
  [session_id] BIGINT NOT NULL,
  [event_timestamp] DATETIME2(3) NOT NULL,
  [event_type] NVARCHAR(255) NOT NULL,
  [event_reason] NVARCHAR(255) NULL,
  [tower_id] BIGINT NOT NULL,
  [event_sequence_no] INT NOT NULL,
  [network_type_id] BIGINT NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [inventory].[asset_status_history] (
  [status_history_id] BIGINT NOT NULL,
  [asset_id] BIGINT NOT NULL,
  [previous_status] NVARCHAR(255) NOT NULL,
  [new_status] NVARCHAR(255) NOT NULL,
  [change_timestamp] DATETIME2(3) NOT NULL,
  [change_reason] NVARCHAR(255) NOT NULL
);
GO
CREATE TABLE [monitoring].[sla_measurements] (
  [measurement_id] BIGINT NOT NULL,
  [contract_id] BIGINT NOT NULL,
  [sla_target_id] BIGINT NOT NULL,
  [period_start] DATE NOT NULL,
  [period_end] DATE NOT NULL,
  [actual_value] DECIMAL(18,4) NULL,
  [target_value] DECIMAL(18,4) NOT NULL,
  [compliance_status] NVARCHAR(255) NOT NULL,
  [calculation_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [cdr].[wifi_usage_records] (
  [usage_record_id] BIGINT NOT NULL,
  [wifi_session_id] BIGINT NOT NULL,
  [upload_bytes] BIGINT NOT NULL,
  [download_bytes] BIGINT NOT NULL,
  [total_bytes] BIGINT NOT NULL,
  [record_start_time] DATETIME2(3) NOT NULL,
  [record_end_time] DATETIME2(3) NOT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [cdr].[wifi_auth_events] (
  [auth_event_id] BIGINT NOT NULL,
  [customer_id] BIGINT NOT NULL,
  [access_point_id] BIGINT NOT NULL,
  [event_timestamp] DATETIME2(3) NOT NULL,
  [authentication_status] NVARCHAR(255) NOT NULL,
  [failure_reason] NVARCHAR(255) NULL,
  [device_id] BIGINT NOT NULL,
  [wifi_session_id] BIGINT NULL,
  [authentication_method] NVARCHAR(255) NOT NULL,
  [auth_failure_code] BIGINT NULL,
  [source_system] NVARCHAR(255) NOT NULL,
  [ingestion_timestamp] DATETIME2(3) NOT NULL
);
GO
CREATE TABLE [monitoring].[sla_breaches] (
  [breach_id] BIGINT NOT NULL,
  [measurement_id] BIGINT NOT NULL,
  [contract_id] BIGINT NOT NULL,
  [breach_timestamp] DATETIME2(3) NOT NULL,
  [breach_type] NVARCHAR(255) NOT NULL,
  [breach_severity] NVARCHAR(255) NOT NULL,
  [breach_status] NVARCHAR(255) NOT NULL,
  [estimated_penalty] DECIMAL(18,4) NULL
);
GO
CREATE TABLE [monitoring].[sla_breach_evidence] (
  [evidence_id] BIGINT NOT NULL,
  [breach_id] BIGINT NOT NULL,
  [evidence_type] NVARCHAR(255) NOT NULL,
  [source_record_id] BIGINT NOT NULL,
  [evidence_timestamp] DATETIME2(3) NOT NULL,
  [evidence_description] NVARCHAR(255) NOT NULL
);
GO
CREATE TABLE [monitoring].[sla_penalties] (
  [penalty_id] BIGINT NOT NULL,
  [breach_id] BIGINT NOT NULL,
  [contract_id] BIGINT NOT NULL,
  [penalty_type] NVARCHAR(255) NOT NULL,
  [penalty_amount] DECIMAL(18,4) NOT NULL,
  [currency] NVARCHAR(255) NOT NULL,
  [assessment_status] NVARCHAR(255) NOT NULL,
  [assessment_timestamp] DATETIME2(3) NOT NULL
);
GO
