# Schema reconciliation

The dictionary describes the intended clean baseline. In the physical [source database](SQL_DOMAINS.md), only primary keys require non-null, unique values. Other columns are nullable. Parent links and business uniqueness guide generation and future ETL checks and are not enforced on the deliberately defective source rows.

The enhanced profile (pp. 3-25) has 31 candidate keys and 11 CDR tables. The CDR proposal (pp. 1-9) adds three lookups and enriches events, intervals, network keys, authentication, devices, IPs and lineage. Retain the union of 34 tables. The CRM/SLA design covers six CRM and four SLA tables, inventory covers six, and Verified covers three network and the same four SLA tables plus CRM target context. Pipeline audit appears only in the profile. Each section below inventories membership, grain and field differences. Proposal-only fields have no profile type. Normalize spaces in extracted identifiers to underscores following ERD and dictionary conventions.

Profile-only CDR fields are tower_id on calls and data sessions (mirror initial_tower_id), network_type on calls, data sessions and data usage (mirror generation), usage customer_id (mirror session), and authentication failure_reason (mirror code description). Keep interval end even though the Wi-Fi sample only has start. Source_system and ingestion_timestamp apply throughout CDR. Do not multiply SLA facts for the two descriptions. No conflicting primary keys. The sample is a snapshot, not a list of permitted values. No source defaults specified. SQL types are implementation choices because object and all-null float inference do not establish physical types. Use sequential BIGINT keys instead of sample alphanumeric labels, preserve string phones, separate date and Cairo wall time, decimal amounts and FLOAT observations. Required unless shown nullable. Apply lifecycle nulls even where all three examples are filled.

Extensions are crm_customers.phone_number (unique VARCHAR(20)), full_name and address, plus inv_areas.governorate to distinguish region and city. Account state resides on customers. No independent accounts, device master, plans, agents, alarm or incident-complaint link supplied. Treat device, plan and agent as external keys, threshold crossings as derived alerts, and complaints as correlated by area and time. No inferred subscription FK on CDR. No recommended warehouse facts or audit enhancements promoted to source tables.

Enforce customer, complaint, tower, AP, area and contract joins including profile-only usage attribution. Event IDs are table-local. Enforce one SLA result per contract, target and period. Never join evidence on ID alone. Resolve Incident, Metric and Complaint by type. Thresholds match tower technology, KPI and inclusive validity, without a metric FK. A technical violation alone cannot trigger a contractual breach. Preserve target snapshots and null actuals for insufficient evidence. Estimated fixed penalties are scenario inputs. Owners still need to confirm KPI units, actual service windows, source defaults, device registry, threshold precedence, contractual formulas and approval policy.

## cdr_call_events

Enhanced, CDR. One event in the lifecycle of one call.

Field | Profile | SQL Server | Key or parent
---|---|---|---
event_id | object | BIGINT NOT NULL | PK
call_id | object | BIGINT NOT NULL | cdr_call_records
event_timestamp | object | DATETIME2(3) NOT NULL |
event_type | object | NVARCHAR(255) NOT NULL |
tower_id | object | BIGINT NOT NULL | inv_towers
event_reason | object | NVARCHAR(255) NULL |
event_sequence_no | - | INT NOT NULL |
network_type_id | - | BIGINT NOT NULL | cdr_network_types
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |

## cdr_call_records

Enhanced, CDR. One call attempt/record.

Field | Profile | SQL Server | Key or parent
---|---|---|---
call_id | object | BIGINT NOT NULL | PK
customer_id | object | BIGINT NOT NULL | crm_customers
tower_id | object | BIGINT NOT NULL | inv_towers
call_start_time | object | DATETIME2(3) NOT NULL |
call_answer_time | object | DATETIME2(3) NULL |
call_end_time | object | DATETIME2(3) NOT NULL |
call_duration_sec | int64 | INT NOT NULL |
call_status | object | NVARCHAR(255) NOT NULL |
failure_code | object | BIGINT NULL | cdr_call_failure_reasons
network_type | object | NVARCHAR(255) NOT NULL |
destination_type | object | NVARCHAR(255) NOT NULL |
ingestion_timestamp | object | DATETIME2(3) NOT NULL |
originating_msisdn | - | VARCHAR(20) NOT NULL |
destination_msisdn | - | VARCHAR(20) NOT NULL |
call_direction | - | NVARCHAR(255) NOT NULL |
initial_tower_id | - | BIGINT NOT NULL | inv_towers
network_type_id | - | BIGINT NOT NULL | cdr_network_types
source_system | - | NVARCHAR(255) NOT NULL |

## cdr_wifi_sessions

Enhanced, CDR. One Wi-Fi customer session.

Field | Profile | SQL Server | Key or parent
---|---|---|---
wifi_session_id | object | BIGINT NOT NULL | PK
customer_id | object | BIGINT NOT NULL | crm_customers
access_point_id | object | BIGINT NOT NULL | inv_network_assets
start_time | object | DATETIME2(3) NOT NULL |
end_time | object | DATETIME2(3) NOT NULL |
session_status | object | NVARCHAR(255) NOT NULL |
device_id | - | BIGINT NOT NULL |
ssid | - | NVARCHAR(255) NOT NULL |
authentication_method | - | NVARCHAR(255) NOT NULL |
assigned_ip_address | - | NVARCHAR(255) NOT NULL |
disconnect_reason_code | - | BIGINT NULL | cdr_wifi_disconnect_reasons
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |

## cdr_data_sessions

Enhanced, CDR. One mobile data session.

Field | Profile | SQL Server | Key or parent
---|---|---|---
session_id | object | BIGINT NOT NULL | PK
customer_id | object | BIGINT NOT NULL | crm_customers
tower_id | object | BIGINT NOT NULL | inv_towers
device_id | object | BIGINT NOT NULL |
session_start_time | object | DATETIME2(3) NOT NULL |
session_end_time | object | DATETIME2(3) NOT NULL |
network_type | object | NVARCHAR(255) NOT NULL |
apn_id | object | BIGINT NOT NULL | cdr_apn_profiles
session_status | object | NVARCHAR(255) NOT NULL |
disconnect_reason_code | object | BIGINT NULL | cdr_data_disconnect_reasons
initial_tower_id | - | BIGINT NOT NULL | inv_towers
network_type_id | - | BIGINT NOT NULL | cdr_network_types
assigned_ip_address | - | NVARCHAR(255) NOT NULL |
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |

## cdr_data_disconnect_reasons

Enhanced, CDR. One reference row per disconnect reason code.

Field | Profile | SQL Server | Key or parent
---|---|---|---
disconnect_reason_code | object | BIGINT NOT NULL | PK
reason_name | object | NVARCHAR(255) NOT NULL |
reason_category | object | NVARCHAR(255) NOT NULL |
description | object | NVARCHAR(255) NOT NULL |
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |

## cdr_data_usage_records

Enhanced, CDR. One usage interval/record within a mobile data session.

Field | Profile | SQL Server | Key or parent
---|---|---|---
usage_record_id | object | BIGINT NOT NULL | PK
session_id | object | BIGINT NOT NULL | cdr_data_sessions
customer_id | object | BIGINT NOT NULL | crm_customers
record_start_time | object | DATETIME2(3) NOT NULL |
record_end_time | object | DATETIME2(3) NOT NULL |
uplink_bytes | int64 | BIGINT NOT NULL |
downlink_bytes | int64 | BIGINT NOT NULL |
total_bytes | int64 | BIGINT NOT NULL |
network_type | object | NVARCHAR(255) NOT NULL |
network_type_id | - | BIGINT NOT NULL | cdr_network_types
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |

## cdr_data_session_events

Enhanced, CDR. One event in the lifecycle of a mobile data session.

Field | Profile | SQL Server | Key or parent
---|---|---|---
event_id | object | BIGINT NOT NULL | PK
session_id | object | BIGINT NOT NULL | cdr_data_sessions
event_timestamp | object | DATETIME2(3) NOT NULL |
event_type | object | NVARCHAR(255) NOT NULL |
event_reason | object | NVARCHAR(255) NULL |
tower_id | object | BIGINT NOT NULL | inv_towers
event_sequence_no | - | INT NOT NULL |
network_type_id | - | BIGINT NOT NULL | cdr_network_types
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |

## cdr_call_failure_reasons

Enhanced, CDR. One reference row per call failure code.

Field | Profile | SQL Server | Key or parent
---|---|---|---
failure_code | object | BIGINT NOT NULL | PK
failure_name | object | NVARCHAR(255) NOT NULL |
failure_category | object | NVARCHAR(255) NOT NULL |
description | object | NVARCHAR(255) NOT NULL |
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |

## cdr_wifi_usage_records

Enhanced, CDR. One usage record within a Wi-Fi session.

Field | Profile | SQL Server | Key or parent
---|---|---|---
usage_record_id | object | BIGINT NOT NULL | PK
wifi_session_id | object | BIGINT NOT NULL | cdr_wifi_sessions
upload_bytes | int64 | BIGINT NOT NULL |
download_bytes | int64 | BIGINT NOT NULL |
total_bytes | int64 | BIGINT NOT NULL |
record_start_time | object | DATETIME2(3) NOT NULL |
record_end_time | - | DATETIME2(3) NOT NULL |
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |

## cdr_wifi_auth_events

Enhanced, CDR. One Wi-Fi authentication attempt/event.

Field | Profile | SQL Server | Key or parent
---|---|---|---
auth_event_id | object | BIGINT NOT NULL | PK
customer_id | object | BIGINT NOT NULL | crm_customers
access_point_id | object | BIGINT NOT NULL | inv_network_assets
event_timestamp | object | DATETIME2(3) NOT NULL |
authentication_status | object | NVARCHAR(255) NOT NULL |
failure_reason | object | NVARCHAR(255) NULL |
device_id | - | BIGINT NOT NULL |
wifi_session_id | - | BIGINT NULL | cdr_wifi_sessions
authentication_method | - | NVARCHAR(255) NOT NULL |
auth_failure_code | - | BIGINT NULL | cdr_wifi_auth_failure_reasons
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |

## cdr_apn_profiles

Enhanced, CDR. One APN profile.

Field | Profile | SQL Server | Key or parent
---|---|---|---
apn_id | object | BIGINT NOT NULL | PK
apn_name | object | NVARCHAR(255) NOT NULL |
apn_type | object | NVARCHAR(255) NOT NULL |
ip_protocol | object | NVARCHAR(255) NOT NULL |
service_category | object | NVARCHAR(255) NOT NULL |
apn_status | object | NVARCHAR(255) NOT NULL |
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |

## crm_customers

Enhanced, CRM/SLA. One customer master record in the provided snapshot.

Field | Profile | SQL Server | Key or parent
---|---|---|---
customer_id | object | BIGINT NOT NULL | PK
registration_date | object | DATE NOT NULL |
customer_type | object | NVARCHAR(255) NOT NULL |
customer_segment | object | NVARCHAR(255) NOT NULL |
subscription_type | object | NVARCHAR(255) NOT NULL |
city | object | NVARCHAR(255) NOT NULL |
area_id | object | BIGINT NOT NULL | inv_areas
account_status | object | NVARCHAR(255) NOT NULL |
phone_number | - | VARCHAR(20) NOT NULL |
full_name | - | NVARCHAR(255) NOT NULL |
address | - | NVARCHAR(255) NOT NULL |

## crm_contract_sla_targets

Enhanced, CRM/SLA, Verified. One SLA target definition for one contract and metric.

Field | Profile | SQL Server | Key or parent
---|---|---|---
sla_target_id | object | BIGINT NOT NULL | PK
contract_id | object | BIGINT NOT NULL | crm_contracts
metric_name | object | NVARCHAR(255) NOT NULL |
target_value | float64 | DECIMAL(18,4) NOT NULL |
comparison_operator | object | NVARCHAR(255) NOT NULL |
measurement_period | object | NVARCHAR(255) NOT NULL |
penalty_type | object | NVARCHAR(255) NOT NULL |
penalty_value | int64 | DECIMAL(18,4) NOT NULL |

## crm_contracts

Enhanced, CRM/SLA. One customer service contract.

Field | Profile | SQL Server | Key or parent
---|---|---|---
contract_id | object | BIGINT NOT NULL | PK
customer_id | object | BIGINT NOT NULL | crm_customers
contract_name | object | NVARCHAR(255) NOT NULL |
contract_start_date | object | DATE NOT NULL |
contract_end_date | object | DATE NULL |
contract_status | object | NVARCHAR(255) NOT NULL |
service_area_id | object | BIGINT NOT NULL | inv_areas

## crm_subscriptions

Enhanced, CRM/SLA. One customer subscription/plan record.

Field | Profile | SQL Server | Key or parent
---|---|---|---
subscription_id | object | BIGINT NOT NULL | PK
customer_id | object | BIGINT NOT NULL | crm_customers
plan_id | object | BIGINT NOT NULL |
plan_name | object | NVARCHAR(255) NOT NULL |
activation_date | object | DATE NOT NULL |
expiration_date | object | DATE NULL |
monthly_fee | int64 | DECIMAL(18,4) NOT NULL |
subscription_status | object | NVARCHAR(255) NOT NULL |

## crm_interactions

Enhanced, CRM/SLA. One customer-service interaction.

Field | Profile | SQL Server | Key or parent
---|---|---|---
interaction_id | object | BIGINT NOT NULL | PK
customer_id | object | BIGINT NOT NULL | crm_customers
complaint_id | object | BIGINT NULL | crm_complaints
interaction_timestamp | object | DATETIME2(3) NOT NULL |
channel | object | NVARCHAR(255) NOT NULL |
interaction_type | object | NVARCHAR(255) NOT NULL |
agent_id | object | BIGINT NOT NULL |
duration_seconds | int64 | INT NOT NULL |
outcome | object | NVARCHAR(255) NOT NULL |

## crm_complaints

Enhanced, CRM/SLA. One customer complaint/ticket.

Field | Profile | SQL Server | Key or parent
---|---|---|---
complaint_id | object | BIGINT NOT NULL | PK
customer_id | object | BIGINT NOT NULL | crm_customers
complaint_timestamp | object | DATETIME2(3) NOT NULL |
category | object | NVARCHAR(255) NOT NULL |
subcategory | object | NVARCHAR(255) NOT NULL |
description | object | NVARCHAR(255) NOT NULL |
channel | object | NVARCHAR(255) NOT NULL |
priority | object | NVARCHAR(255) NOT NULL |
status | object | NVARCHAR(255) NOT NULL |
first_response_timestamp | object | DATETIME2(3) NULL |
resolution_timestamp | object | DATETIME2(3) NULL |
resolution_type | object | NVARCHAR(255) NULL |
area_id | object | BIGINT NOT NULL | inv_areas

## inv_cells

Enhanced, Inventory. One radio cell.

Field | Profile | SQL Server | Key or parent
---|---|---|---
cell_id | object | BIGINT NOT NULL | PK
tower_id | object | BIGINT NOT NULL | inv_towers
cell_name | object | NVARCHAR(255) NOT NULL |
sector_number | int64 | INT NOT NULL |
frequency_band | object | NVARCHAR(255) NOT NULL |
technology | object | NVARCHAR(255) NOT NULL |
cell_status | object | NVARCHAR(255) NOT NULL |

## inv_sites

Enhanced, Inventory. One physical network site.

Field | Profile | SQL Server | Key or parent
---|---|---|---
site_id | object | BIGINT NOT NULL | PK
site_name | object | NVARCHAR(255) NOT NULL |
area_id | object | BIGINT NOT NULL | inv_areas
latitude | float64 | FLOAT NOT NULL |
longitude | float64 | FLOAT NOT NULL |
site_type | object | NVARCHAR(255) NOT NULL |
site_status | object | NVARCHAR(255) NOT NULL |
installation_date | object | DATE NOT NULL |

## inv_network_assets

Enhanced, Inventory. One network asset installed at a site/tower.

Field | Profile | SQL Server | Key or parent
---|---|---|---
asset_id | object | BIGINT NOT NULL | PK
site_id | object | BIGINT NOT NULL | inv_sites
tower_id | object | BIGINT NOT NULL | inv_towers
asset_name | object | NVARCHAR(255) NOT NULL |
asset_type | object | NVARCHAR(255) NOT NULL |
manufacturer | object | NVARCHAR(255) NOT NULL |
model | object | NVARCHAR(255) NOT NULL |
installation_date | object | DATE NOT NULL |
warranty_expiry_date | object | DATE NOT NULL |
asset_status | object | NVARCHAR(255) NOT NULL |

## inv_asset_status_history

Enhanced, Inventory. One recorded asset status transition.

Field | Profile | SQL Server | Key or parent
---|---|---|---
status_history_id | object | BIGINT NOT NULL | PK
asset_id | object | BIGINT NOT NULL | inv_network_assets
previous_status | object | NVARCHAR(255) NOT NULL |
new_status | object | NVARCHAR(255) NOT NULL |
change_timestamp | object | DATETIME2(3) NOT NULL |
change_reason | object | NVARCHAR(255) NOT NULL |

## inv_towers

Enhanced, Inventory. One logical/physical tower record.

Field | Profile | SQL Server | Key or parent
---|---|---|---
tower_id | object | BIGINT NOT NULL | PK
site_id | object | BIGINT NOT NULL | inv_sites
tower_name | object | NVARCHAR(255) NOT NULL |
technology | object | NVARCHAR(255) NOT NULL |
tower_type | object | NVARCHAR(255) NOT NULL |
installation_date | object | DATE NOT NULL |
operational_status | object | NVARCHAR(255) NOT NULL |
capacity_limit | int64 | INT NOT NULL |

## inv_areas

Enhanced, Inventory. One geographic area reference row.

Field | Profile | SQL Server | Key or parent
---|---|---|---
area_id | object | BIGINT NOT NULL | PK
area_name | object | NVARCHAR(255) NOT NULL |
city | object | NVARCHAR(255) NOT NULL |
region | object | NVARCHAR(255) NOT NULL |
area_type | object | NVARCHAR(255) NOT NULL |
governorate | - | NVARCHAR(255) NOT NULL |

## network_metric_thresholds

Enhanced, Verified. One threshold configuration for one metric and network technology.

Field | Profile | SQL Server | Key or parent
---|---|---|---
threshold_id | object | BIGINT NOT NULL | PK
metric_name | object | NVARCHAR(255) NOT NULL |
network_type | object | NVARCHAR(255) NOT NULL |
warning_threshold | int64 | FLOAT NOT NULL |
critical_threshold | int64 | FLOAT NOT NULL |
comparison_operator | object | NVARCHAR(255) NOT NULL |
effective_from | object | DATETIME2(3) NOT NULL |
effective_to | float64 | DATETIME2(3) NULL |

## network_metrics

Enhanced, Verified. One tower KPI snapshot at one measurement timestamp (wide row containing multiple KPIs).

Field | Profile | SQL Server | Key or parent
---|---|---|---
metric_id | object | BIGINT NOT NULL | PK
tower_id | object | BIGINT NOT NULL | inv_towers
measurement_timestamp | object | DATETIME2(3) NOT NULL |
signal_strength | int64 | FLOAT NOT NULL |
signal_quality | int64 | FLOAT NOT NULL |
latency_ms | int64 | FLOAT NOT NULL |
traffic_volume | float64 | FLOAT NOT NULL |
active_connections | int64 | INT NOT NULL |
packet_loss_pct | float64 | FLOAT NOT NULL |
availability_status | object | NVARCHAR(255) NOT NULL |

## network_incidents

Enhanced, Verified. One incident lifecycle record associated with a tower.

Field | Profile | SQL Server | Key or parent
---|---|---|---
incident_id | object | BIGINT NOT NULL | PK
tower_id | object | BIGINT NOT NULL | inv_towers
start_timestamp | object | DATETIME2(3) NOT NULL |
end_timestamp | object | DATETIME2(3) NULL |
incident_type | object | NVARCHAR(255) NOT NULL |
severity | object | NVARCHAR(255) NOT NULL |
detection_method | object | NVARCHAR(255) NOT NULL |
incident_status | object | NVARCHAR(255) NOT NULL |
root_cause | object | NVARCHAR(255) NOT NULL |
resolution_description | object | NVARCHAR(255) NULL |

## sla_breaches

Enhanced, CRM/SLA, Verified. One identified SLA breach.

Field | Profile | SQL Server | Key or parent
---|---|---|---
breach_id | object | BIGINT NOT NULL | PK
measurement_id | object | BIGINT NOT NULL | sla_measurements
contract_id | object | BIGINT NOT NULL | crm_contracts
breach_timestamp | object | DATETIME2(3) NOT NULL |
breach_type | object | NVARCHAR(255) NOT NULL |
breach_severity | object | NVARCHAR(255) NOT NULL |
breach_status | object | NVARCHAR(255) NOT NULL |
estimated_penalty | float64 | DECIMAL(18,4) NULL |

## sla_breach_evidence

Enhanced, CRM/SLA, Verified. One evidence item supporting one SLA breach.

Field | Profile | SQL Server | Key or parent
---|---|---|---
evidence_id | object | BIGINT NOT NULL | PK
breach_id | object | BIGINT NOT NULL | sla_breaches
evidence_type | object | NVARCHAR(255) NOT NULL |
source_record_id | object | BIGINT NOT NULL |
evidence_timestamp | object | DATETIME2(3) NOT NULL |
evidence_description | object | NVARCHAR(255) NOT NULL |

## sla_measurements

Enhanced, CRM/SLA, Verified. One contract × SLA target × measurement period result (as stated by README).

Field | Profile | SQL Server | Key or parent
---|---|---|---
measurement_id | object | BIGINT NOT NULL | PK
contract_id | object | BIGINT NOT NULL | crm_contracts
sla_target_id | object | BIGINT NOT NULL | crm_contract_sla_targets
period_start | object | DATE NOT NULL |
period_end | object | DATE NOT NULL |
actual_value | float64 | DECIMAL(18,4) NULL |
target_value | float64 | DECIMAL(18,4) NOT NULL |
compliance_status | object | NVARCHAR(255) NOT NULL |
calculation_timestamp | object | DATETIME2(3) NOT NULL |

## sla_penalties

Enhanced, CRM/SLA, Verified. One penalty assessment for one SLA breach.

Field | Profile | SQL Server | Key or parent
---|---|---|---
penalty_id | object | BIGINT NOT NULL | PK
breach_id | object | BIGINT NOT NULL | sla_breaches
contract_id | object | BIGINT NOT NULL | crm_contracts
penalty_type | object | NVARCHAR(255) NOT NULL |
penalty_amount | float64 | DECIMAL(18,4) NOT NULL |
currency | object | NVARCHAR(255) NOT NULL |
assessment_status | object | NVARCHAR(255) NOT NULL |
assessment_timestamp | object | DATETIME2(3) NOT NULL |

## pipeline_audit_log

Enhanced. One pipeline run.

Field | Profile | SQL Server | Key or parent
---|---|---|---
run_id | object | BIGINT NOT NULL | PK
pipeline_name | object | NVARCHAR(255) NOT NULL |
source_system | object | NVARCHAR(255) NOT NULL |
start_time | object | DATETIME2(3) NOT NULL |
end_time | object | DATETIME2(3) NOT NULL |
duration_seconds | int64 | INT NOT NULL |
run_status | object | NVARCHAR(255) NOT NULL |
records_processed | int64 | BIGINT NOT NULL |
records_failed | int64 | BIGINT NOT NULL |
last_successful_step | object | NVARCHAR(255) NULL |
failed_step | object | NVARCHAR(255) NULL |
error_message | object | NVARCHAR(255) NULL |
retry_count | int64 | INT NOT NULL |

## cdr_network_types

CDR. One network technology.

Field | Profile | SQL Server | Key or parent
---|---|---|---
network_type_id | - | BIGINT NOT NULL | PK
network_type_code | - | NVARCHAR(255) NOT NULL |
network_type_name | - | NVARCHAR(255) NOT NULL |
technology_generation | - | NVARCHAR(255) NOT NULL |
description | - | NVARCHAR(255) NOT NULL |
network_status | - | NVARCHAR(255) NOT NULL |
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |

## cdr_wifi_disconnect_reasons

CDR. One Wi-Fi disconnect reason.

Field | Profile | SQL Server | Key or parent
---|---|---|---
disconnect_reason_code | - | BIGINT NOT NULL | PK
reason_name | - | NVARCHAR(255) NOT NULL |
reason_category | - | NVARCHAR(255) NOT NULL |
description | - | NVARCHAR(255) NOT NULL |
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |

## cdr_wifi_auth_failure_reasons

CDR. One Wi-Fi authentication failure.

Field | Profile | SQL Server | Key or parent
---|---|---|---
auth_failure_code | - | BIGINT NOT NULL | PK
failure_name | - | NVARCHAR(255) NOT NULL |
failure_category | - | NVARCHAR(255) NOT NULL |
description | - | NVARCHAR(255) NOT NULL |
source_system | - | NVARCHAR(255) NOT NULL |
ingestion_timestamp | - | DATETIME2(3) NOT NULL |
