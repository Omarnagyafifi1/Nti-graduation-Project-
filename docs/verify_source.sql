-- Read only. Select your source database in SSMS before running this file.
-- The expected counts below use the repository's default 3,000,000-row plan.
-- For custom runs compare actual_rows with manifest.json instead.
SELECT @@SERVERNAME AS connected_server, DB_NAME() AS selected_database;
WITH counts AS (
    SELECT N'[audit].[pipeline_audit_log]' AS source_table, 2512 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [audit].[pipeline_audit_log]
    UNION ALL
    SELECT N'[cdr].[apn_profiles]' AS source_table, 2 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[apn_profiles]
    UNION ALL
    SELECT N'[cdr].[call_events]' AS source_table, 640685 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[call_events]
    UNION ALL
    SELECT N'[cdr].[call_failure_reasons]' AS source_table, 3 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[call_failure_reasons]
    UNION ALL
    SELECT N'[cdr].[call_records]' AS source_table, 364311 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[call_records]
    UNION ALL
    SELECT N'[cdr].[data_disconnect_reasons]' AS source_table, 3 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[data_disconnect_reasons]
    UNION ALL
    SELECT N'[cdr].[data_session_events]' AS source_table, 339186 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[data_session_events]
    UNION ALL
    SELECT N'[cdr].[data_sessions]' AS source_table, 226124 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[data_sessions]
    UNION ALL
    SELECT N'[cdr].[data_usage_records]' AS source_table, 281399 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[data_usage_records]
    UNION ALL
    SELECT N'[cdr].[network_types]' AS source_table, 4 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[network_types]
    UNION ALL
    SELECT N'[cdr].[wifi_auth_events]' AS source_table, 90450 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[wifi_auth_events]
    UNION ALL
    SELECT N'[cdr].[wifi_auth_failure_reasons]' AS source_table, 3 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[wifi_auth_failure_reasons]
    UNION ALL
    SELECT N'[cdr].[wifi_disconnect_reasons]' AS source_table, 3 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[wifi_disconnect_reasons]
    UNION ALL
    SELECT N'[cdr].[wifi_sessions]' AS source_table, 80400 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[wifi_sessions]
    UNION ALL
    SELECT N'[cdr].[wifi_usage_records]' AS source_table, 113062 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [cdr].[wifi_usage_records]
    UNION ALL
    SELECT N'[crm].[complaints]' AS source_table, 20100 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [crm].[complaints]
    UNION ALL
    SELECT N'[crm].[contract_sla_targets]' AS source_table, 7537 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [crm].[contract_sla_targets]
    UNION ALL
    SELECT N'[crm].[contracts]' AS source_table, 7537 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [crm].[contracts]
    UNION ALL
    SELECT N'[crm].[customers]' AS source_table, 87937 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [crm].[customers]
    UNION ALL
    SELECT N'[crm].[interactions]' AS source_table, 25125 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [crm].[interactions]
    UNION ALL
    SELECT N'[crm].[subscriptions]' AS source_table, 105525 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [crm].[subscriptions]
    UNION ALL
    SELECT N'[inventory].[areas]' AS source_table, 59 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [inventory].[areas]
    UNION ALL
    SELECT N'[inventory].[asset_status_history]' AS source_table, 5025 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [inventory].[asset_status_history]
    UNION ALL
    SELECT N'[inventory].[cells]' AS source_table, 15075 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [inventory].[cells]
    UNION ALL
    SELECT N'[inventory].[network_assets]' AS source_table, 7537 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [inventory].[network_assets]
    UNION ALL
    SELECT N'[inventory].[sites]' AS source_table, 2512 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [inventory].[sites]
    UNION ALL
    SELECT N'[inventory].[towers]' AS source_table, 5025 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [inventory].[towers]
    UNION ALL
    SELECT N'[monitoring].[network_incidents]' AS source_table, 10050 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [monitoring].[network_incidents]
    UNION ALL
    SELECT N'[monitoring].[network_metric_thresholds]' AS source_table, 12 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [monitoring].[network_metric_thresholds]
    UNION ALL
    SELECT N'[monitoring].[network_metrics]' AS source_table, 464808 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [monitoring].[network_metrics]
    UNION ALL
    SELECT N'[monitoring].[sla_breach_evidence]' AS source_table, 11307 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [monitoring].[sla_breach_evidence]
    UNION ALL
    SELECT N'[monitoring].[sla_breaches]' AS source_table, 7538 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [monitoring].[sla_breaches]
    UNION ALL
    SELECT N'[monitoring].[sla_measurements]' AS source_table, 75375 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [monitoring].[sla_measurements]
    UNION ALL
    SELECT N'[monitoring].[sla_penalties]' AS source_table, 3769 AS default_rows, COUNT_BIG(*) AS actual_rows FROM [monitoring].[sla_penalties]
)
SELECT source_table, default_rows, actual_rows, actual_rows - default_rows AS difference,
       COUNT(*) OVER () AS tables_checked, SUM(actual_rows) OVER () AS total_rows,
       CASE WHEN actual_rows = default_rows THEN 'MATCH'
            WHEN actual_rows = 0 THEN 'EMPTY' ELSE 'REVIEW' END AS default_check
FROM counts
ORDER BY source_table;

-- These checks may overlap. They only illustrate defects in one table.
SELECT COUNT_BIG(*) AS calls,
       COUNT_BIG(CASE WHEN customer_id < 0 THEN 1 END) AS invalid_customer,
       COUNT_BIG(CASE WHEN call_status IS NULL THEN 1 END) AS missing_status,
       COUNT_BIG(CASE WHEN call_end_time < call_start_time THEN 1 END) AS reversed_time,
       COUNT_BIG(CASE WHEN originating_msisdn LIKE '019%' THEN 1 END) AS invalid_prefix
FROM [cdr].[call_records];
