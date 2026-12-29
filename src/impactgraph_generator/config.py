import json, re
from pathlib import Path
from datetime import datetime
import yaml
import pyarrow as pa

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "config/schema.json").read_text())
GEO = json.loads((ROOT / "data/reference/egypt_geography.json").read_text())
TYPES = {
    "INT": pa.int32(),
    "BIGINT": pa.int64(),
    "DATE": pa.date32(),
    "DATETIME2(3)": pa.timestamp("ms"),
    "DECIMAL(18,4)": pa.decimal128(18, 4),
    "FLOAT": pa.float64(),
    "NVARCHAR(255)": pa.string(),
    "VARCHAR(20)": pa.string(),
}


def arrow(t):
    return pa.schema(
        [pa.field(k, TYPES[v], nullable=n) for k, (v, n, _) in SCHEMA[t].items()]
    )


def check(condition, message):
    if not condition:
        raise ValueError(message)


def load(path="config/config.yaml"):
    c = yaml.safe_load(Path(path).read_text(encoding="utf8"))
    plan(c)
    return c


def plan(c):
    try:
        return _plan(c)
    except KeyError as e:
        raise ValueError(f"Missing configuration key {e}") from e
    except (TypeError, AttributeError) as e:
        raise ValueError(f"Invalid configuration type {e}") from e


def _plan(c):
    g, o, s, d, l, q, b = [
        c[k]
        for k in (
            "generation",
            "output",
            "scenarios",
            "tables",
            "localization",
            "data_quality",
            "database",
        )
    ]
    a = l["geography"]
    n = g["total_records"]
    check(
        all(
            type(v) is bool
            for v in [
                q["enabled"],
                q["allow_multiple_issues_per_record"],
                b["encrypt"],
                b["trust_server_certificate"],
                *(x["enabled"] for x in q["categories"].values()),
                *(
                    v
                    for k, v in a.items()
                    if k.startswith(("include", "ensure", "allow"))
                ),
            ]
        ),
        "Flags require boolean values",
    )
    check(
        b["database"].lower() != b["staging_database"].lower()
        and type(b["connection_timeout"]) == int
        and b["connection_timeout"] > 0,
        "Invalid database schema or timeout",
    )
    check(
        c["logging"]["level"] in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        and o["directory"]
        and c["logging"]["directory"],
        "Invalid log level or path",
    )
    check(
        l["country"] == "Egypt"
        and l["locale"] == "en"
        and l["geographic_identity"] == "egyptian",
        "Egyptian localization required",
    )
    check(
        all(
            type(a[k]) is int and a[k] >= 1
            for k in (
                "minimum_customers_per_governorate",
                "minimum_towers_per_governorate",
            )
        ),
        "Positive geographic minima required",
    )
    check(
        all(
            re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", g[k])
            for k in ["date_start", "date_end"]
        ),
        "Require YYYY-MM-DD dates",
    )
    for k in ["total_records", "batch_size", "parallel_workers"]:
        check(type(g[k]) == int and g[k] > 0, k + " must be a positive integer")
    check(
        type(g["random_seed"]) == int
        and g["random_seed"] >= 0
        and g["deterministic"] is True,
        "Require deterministic mode and nonnegative seed",
    )
    check(
        l["timezone"] == "Africa/Cairo"
        and l["country_code"] == "EG"
        and l["language"] == "en",
        "Only English Egypt supported",
    )
    check(
        o["format"] in ("csv", "parquet")
        and o["compression"] in ("snappy", "gzip", "none", "zstd"),
        "Invalid format or compression",
    )
    check(
        o["include_header"]
        and all(
            o[k]
            for k in [
                "generate_manifest",
                "generate_dq_report",
                "generate_geographic_report",
            ]
        ),
        "Headers and reports required",
    )
    check(
        b["engine"] == "mssql"
        and b["driver"] == "ODBC Driver 18 for SQL Server"
        and b["authentication"]["type"] in ("windows", "sql_server", "sql")
        and not b["authentication"]["password"],
        "Use SQL Server with Windows or environment credentials",
    )
    check(
        all(
            re.fullmatch("[A-Za-z_][A-Za-z0-9_]{0,100}", b[k])
            for k in ["database", "staging_database"]
        ),
        "Invalid SQL identifiers",
    )
    check(
        g["phone_number_format"] in ("local_egyptian", "international")
        and set(g["phone_number_prefixes"])
        and set(g["phone_number_prefixes"]) <= set("010 011 012 015".split()),
        "Invalid phone settings",
    )
    check(
        0 <= q["issue_percentage"] <= 100
        and set(q["categories"])
        == set(
            "missing_values invalid_values referential_integrity duplicates temporal_issues business_rule_violations".split()
        ),
        "Invalid DQ configuration",
    )
    check(
        all(x["weight"] >= 0 for x in q["categories"].values())
        and (
            not q["enabled"]
            or any(x["enabled"] and x["weight"] for x in q["categories"].values())
        ),
        "Invalid DQ weights",
    )
    check(
        all(
            0 <= v <= 1
            for k, v in s.items()
            if k.endswith("_share") or k == "rural_weight"
        )
        and s["fixed_estimate_egp"] >= 0,
        "Invalid scenarios",
    )
    check(
        len(s["governorate_weights"]) == 27
        and min(s["governorate_weights"]) > 0
        and a["distribution_mode"] in ("population_weighted", "equal")
        and (a["distribution_mode"] != "equal" or a["allow_equal_distribution"]),
        "Invalid geographic weights or mode",
    )
    check(
        a["include_all_governorates"]
        and a["ensure_all_governorates_covered"]
        and a["include_cities"],
        "All governorates and cities required",
    )
    days = (
        datetime.fromisoformat(g["date_end"]) - datetime.fromisoformat(g["date_start"])
    ).days
    check(days >= 10, "Allow at least 11 calendar days")
    areas = 54 + 3 * a["include_districts"] + 2 * a["include_rural_areas"]
    fixed = dict(
        inv_areas=areas,
        cdr_network_types=4,
        network_metric_thresholds=12,
        cdr_wifi_auth_failure_reasons=3,
        cdr_wifi_disconnect_reasons=3,
        cdr_data_disconnect_reasons=3,
        cdr_call_failure_reasons=3,
        cdr_apn_profiles=2,
    )
    weights = dict(
        inv_sites=1,
        inv_towers=2,
        inv_cells=6,
        inv_network_assets=3,
        inv_asset_status_history=2,
        crm_customers=35,
        crm_subscriptions=42,
        crm_contracts=3,
        crm_contract_sla_targets=3,
        crm_complaints=8,
        crm_interactions=10,
        network_incidents=4,
        network_metrics=185,
        sla_measurements=30,
        pipeline_audit_log=1,
        cdr_call_records=145,
        cdr_call_events=255,
        cdr_data_sessions=90,
        cdr_data_session_events=135,
        cdr_data_usage_records=112,
        cdr_wifi_sessions=32,
        cdr_wifi_auth_events=36,
        cdr_wifi_usage_records=45,
    )
    if d["distribution_mode"] == "weighted":
        check(not d["counts"], "Use explicit mode for counts")
        scale = (n - sum(fixed.values())) / (
            sum(weights.values()) + 30 * s["breach_share"] * 3
        )
        r = fixed | {t: max(1, round(v * scale)) for t, v in weights.items()}
        r["inv_sites"] = max(areas, r["inv_sites"])
        r["inv_towers"] = max(
            r["inv_sites"], r["inv_towers"], 27 * a["minimum_towers_per_governorate"]
        )
        r["inv_cells"] = max(r["inv_towers"], r["inv_cells"])
        r["inv_network_assets"] = max(r["inv_towers"], r["inv_network_assets"])
        r["network_incidents"] = max(27, r["network_incidents"])
        h = round(r["sla_measurements"] * s["breach_share"])
        r.update(sla_breaches=h, sla_breach_evidence=h + h // 2, sla_penalties=h // 2)
        r["network_metrics"] += n - sum(r.values())
    else:
        r = d["counts"]
        check(
            d["distribution_mode"] == "explicit"
            and set(r) == set(SCHEMA)
            and sum(r.values()) == n,
            "Explicit mode needs all canonical counts summing to total_records",
        )
    check(
        all(type(v) == int and v >= 0 for v in r.values())
        and all(r[k] == v for k, v in fixed.items()),
        "Invalid count or reference cardinality",
    )
    check(
        r["crm_customers"] >= max(areas, 27 * a["minimum_customers_per_governorate"])
        and r["inv_towers"] >= 27 * a["minimum_towers_per_governorate"]
        and r["inv_sites"] >= areas,
        "Insufficient customers, towers or sites for geographic coverage",
    )
    check(
        r["crm_customers"] <= 10**8 * len(set(g["phone_number_prefixes"])),
        "Phone space exhausted",
    )
    for t, x in SCHEMA.items():
        for _, _, f in x.values():
            if f and r[t]:
                check(r[f] > 0, f"Missing parent {f} for {t}")
    for k, v in dict(
        inv_sites="inv_towers",
        inv_towers="inv_cells",
        crm_customers="crm_subscriptions",
        network_incidents="network_metrics",
        sla_breaches="network_incidents",
        sla_penalties="sla_breaches",
        crm_contracts="crm_customers",
    ).items():
        check(r[k] <= r[v], k + " exceeds " + v)
    check(
        r["inv_network_assets"] >= r["inv_towers"]
        and r["inv_asset_status_history"] <= r["inv_network_assets"],
        "Invalid asset counts",
    )
    check(
        r["crm_contracts"] == r["crm_contract_sla_targets"]
        and r["sla_measurements"] <= r["crm_contracts"] * (days - 5)
        and r["sla_breaches"] <= r["sla_measurements"]
        and r["sla_breach_evidence"] <= 2 * r["sla_breaches"],
        "Invalid SLA counts or time window",
    )
    check(
        r["network_incidents"] > 0
        and r["network_metrics"] > 0
        and r["crm_contracts"] > 0
        and r["crm_complaints"] > 0,
        "Scenario parents required",
    )
    check(
        r["crm_interactions"] <= 100 * r["crm_complaints"]
        and r["cdr_wifi_auth_events"] <= 1000 * max(1, r["cdr_wifi_sessions"]),
        "Too many child records per parent",
    )
    attempts = r["cdr_wifi_auth_events"]
    check(
        attempts - round(attempts * s["auth_failure_share"]) >= r["cdr_wifi_sessions"],
        "Need one successful authentication per Wi-Fi session. Increase attempts or reduce auth_failure_share.",
    )
    return r
