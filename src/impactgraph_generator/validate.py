import json, re
from collections import Counter
from datetime import timedelta
from itertools import zip_longest
from pathlib import Path
import numpy as np
import pyarrow.compute as pc
from .config import GEO, SCHEMA, check, plan, arrow
from .quality import ISSUES, RULES
from .lineage import verify_cdr
from .storage import read, paths, raw_schema
from .pipeline import digest, save


def validate(c):
    g = c["generation"]
    size = g["batch_size"]
    root = Path(c["output"]["directory"]).parent
    manifest = json.loads((root / "manifest.json").read_text())
    n = plan(c)
    check(
        manifest["random_seed"] == g["random_seed"]
        and manifest["data_quality"] == c["data_quality"]
        and manifest["format"] == c["output"]["format"],
        "Config differs from manifest",
    )
    check(
        n == manifest["counts"] and sum(n.values()) == manifest["total_source_records"],
        "Unexpected plan",
    )
    for f in manifest["files"].values():
        check(digest(f["path"]) == f["sha256"], "File changed " + f["path"])
    marks = {k: np.zeros(v + 1, dtype=bool) for k, v in n.items()}
    issues = 0
    categories = Counter()
    for b in read(Path(manifest["files"]["issues"]["path"]), ISSUES, size):
        categories.update(b.column("issue_type").to_pylist())
        for t, i in zip(
            b.column("table_name").to_pylist(),
            b.column("record_primary_key").to_pylist(),
        ):
            check(0 < i <= n[t], "Issue ID out of bounds")
            marks[t][i] = True
            issues += 1
    affected = sum(int(x.sum()) for x in marks.values())
    check(
        issues == manifest["total_issues"] and affected == manifest["affected_records"],
        "Issue ledger mismatch",
    )
    report_dq = json.loads((root / "dq_report.json").read_text())
    q = c["data_quality"]
    expected = (
        round(sum(n.values()) * q["issue_percentage"] / 100) if q["enabled"] else 0
    )
    check(
        affected == min(expected, sum(max(0, n[t] - 1) for t in RULES))
        and categories == report_dq["by_category"]
        and report_dq["affected_records"] == affected,
        "DQ target or category mismatch",
    )
    geo = {
        p["governorate"]: dict(
            customers=0, subscriptions=0, towers=0, cells=0, incidents=0, complaints=0
        )
        for p in GEO
    }
    points = {
        (p["governorate"], x["name"]): (
            p["administrative_center"] if key == "districts" else x["name"],
            x["latitude"],
            x["longitude"],
        )
        for p in GEO
        for key in ["cities", "towns", "districts", "villages"]
        for x in p[key]
    }
    cache = {}
    phones = set()
    natural = set()
    outcomes = Counter()
    keep = {
        "inv_areas",
        "inv_sites",
        "inv_towers",
        "crm_customers",
        "crm_contracts",
        "crm_contract_sla_targets",
        "sla_measurements",
        "sla_breaches",
        "network_incidents",
        "network_metric_thresholds",
        "crm_complaints",
        "inv_network_assets",
    }
    order = "inv_areas inv_sites inv_towers inv_network_assets crm_customers crm_contracts crm_contract_sla_targets network_metric_thresholds network_incidents network_metrics crm_complaints sla_measurements sla_breaches".split()
    for t in order + [k for k in n if k not in order]:
        a, b = paths(c, t)
        cache[t] = [None]
        count = 0
        for batch, raw in zip_longest(
            read(a, arrow(t), size), read(b, raw_schema(arrow(t)), size)
        ):
            check(
                batch is not None and raw is not None and len(batch) == len(raw),
                t + " batch mismatch",
            )
            ids = np.arange(count + 1, count + 1 + len(batch))
            check(
                np.array_equal(ids, batch.column(0).to_numpy())
                and batch.column(0).equals(raw.column(0)),
                t + " primary key",
            )
            same = np.ones(len(ids), dtype=bool)
            for j, (col, (typ, null, fk)) in enumerate(SCHEMA[t].items()):
                v = batch.column(j)
                y = raw.column(j)
                if not null:
                    check(not v.null_count, t + "." + col + " required")
                if fk:
                    lo, hi = pc.min_max(v).as_py().values()
                    check(
                        lo is None or 1 <= lo <= hi <= n[fk],
                        t + "." + col + " foreign key",
                    )
                if "VARCHAR" in typ:
                    check(
                        pc.all(pc.string_is_ascii(v)).as_py() != False
                        and pc.all(pc.string_is_ascii(y)).as_py() != False,
                        t + "." + col + " non-English characters",
                    )
                if typ in ("DATE", "DATETIME2(3)"):
                    lo, hi = pc.min_max(v).as_py().values()
                    check(
                        lo is None
                        or g["date_start"]
                        <= str(lo)[:10]
                        <= str(hi)[:10]
                        <= g["date_end"],
                        t + "." + col + " date range",
                    )
                if not v.equals(y):
                    same &= pc.fill_null(
                        pc.equal(v, y), pc.and_(pc.is_null(v), pc.is_null(y))
                    ).to_numpy(zero_copy_only=False)
            check(
                np.array_equal(~same, marks[t][ids]),
                t + " untracked or ineffective change",
            )
            count += len(ids)
            if t.startswith("cdr_") and t not in (
                "cdr_call_records",
                "cdr_wifi_sessions",
                "cdr_data_sessions",
                "cdr_data_usage_records",
                "cdr_wifi_usage_records",
            ):
                continue
            for r in batch.to_pylist():
                i = next(iter(r.values()))
                if t in keep or t == "network_metrics" and i <= n["network_incidents"]:
                    cache[t].append(r)

                def parent(key, field):
                    return cache[key][r[field]]

                def area(k):
                    return cache["inv_areas"][k]

                def tower_area(k):
                    return cache["inv_sites"][cache["inv_towers"][k]["site_id"]][
                        "area_id"
                    ]

                def add(k, group):
                    geo[area(k)["governorate"]][group] += 1

                if t == "inv_areas":
                    check(
                        points[r["governorate"], r["area_name"]][0] == r["city"],
                        "Invalid area",
                    )
                elif t == "inv_sites":
                    p = area(r["area_id"])
                    check(
                        points[p["governorate"], p["area_name"]][1:]
                        == (r["latitude"], r["longitude"]),
                        "Bad coordinates",
                    )
                elif t == "inv_towers":
                    add(tower_area(i), "towers")
                elif t == "inv_cells":
                    add(tower_area(r["tower_id"]), "cells")
                elif t == "inv_network_assets":
                    check(
                        r["site_id"] == parent("inv_towers", "tower_id")["site_id"],
                        "Asset location",
                    )
                elif t == "crm_customers":
                    phone = r["phone_number"]
                    check(
                        phone not in phones
                        and re.fullmatch(r"(?:0|\+20)1[0125][0-9]{8}", phone)
                        and r["city"] == area(r["area_id"])["city"]
                        and re.fullmatch(
                            "[A-Za-z]+ [A-Za-z]+ [A-Za-z]+", r["full_name"]
                        ),
                        "Customer identity",
                    )
                    phones.add(phone)
                    add(r["area_id"], "customers")
                elif t == "crm_subscriptions":
                    u = parent("crm_customers", "customer_id")
                    check(
                        r["activation_date"] >= u["registration_date"],
                        "Subscription chronology",
                    )
                    add(u["area_id"], "subscriptions")
                elif t == "crm_complaints":
                    check(
                        parent("crm_customers", "customer_id")["area_id"]
                        == r["area_id"]
                        and r["complaint_timestamp"] <= r["first_response_timestamp"]
                        and (
                            not r["resolution_timestamp"]
                            or r["resolution_timestamp"]
                            >= r["first_response_timestamp"]
                        ),
                        "Complaint",
                    )
                    if i <= round(c["scenarios"]["incident_complaint_share"] * n[t]):
                        inc = cache["network_incidents"][
                            (i - 1) % n["network_incidents"] + 1
                        ]
                        check(
                            tower_area(inc["tower_id"]) == r["area_id"]
                            and inc["start_timestamp"] <= r["complaint_timestamp"]
                            and (
                                inc["end_timestamp"] is None
                                or r["complaint_timestamp"] <= inc["end_timestamp"]
                            ),
                            "Complaint correlation",
                        )
                    add(r["area_id"], "complaints")
                elif t == "crm_interactions":
                    check(
                        parent("crm_complaints", "complaint_id")["customer_id"]
                        == r["customer_id"],
                        "Interaction",
                    )
                elif t == "network_incidents":
                    add(tower_area(r["tower_id"]), "incidents")
                elif t == "network_metrics":
                    tech = parent("inv_towers", "tower_id")["technology"]
                    threshold = cache["network_metric_thresholds"][int(tech[0]) - 1]
                    time = r["measurement_timestamp"]
                    check(
                        threshold["network_type"] == tech
                        and threshold["metric_name"] == "latency_ms"
                        and threshold["effective_from"] <= time
                        and (
                            not threshold["effective_to"]
                            or threshold["effective_to"] >= time
                        )
                        and (r["latency_ms"] > threshold["warning_threshold"])
                        == (r["availability_status"] == "DEGRADED")
                        and 0 <= r["packet_loss_pct"] <= 100,
                        "KPI classification",
                    )
                    if i <= n["network_incidents"]:
                        inc = cache["network_incidents"][i]
                        check(
                            inc["tower_id"] == r["tower_id"]
                            and inc["start_timestamp"] <= time
                            and (
                                not inc["end_timestamp"] or time <= inc["end_timestamp"]
                            )
                            and r["availability_status"] == "DEGRADED",
                            "Incident timing",
                        )
                elif t == "pipeline_audit_log":
                    check(
                        (r["end_time"] - r["start_time"]).total_seconds()
                        == r["duration_seconds"]
                        and 0 <= r["records_failed"] <= r["records_processed"]
                        and (r["run_status"] == "FAILED")
                        == bool(r["failed_step"] and r["error_message"]),
                        "Audit consistency",
                    )
                elif t == "crm_contracts":
                    user = parent("crm_customers", "customer_id")
                    check(
                        user["area_id"] == r["service_area_id"]
                        and user["customer_type"] == "Business",
                        "Contract ownership",
                    )
                elif t == "sla_measurements":
                    target = parent("crm_contract_sla_targets", "sla_target_id")
                    contract = parent("crm_contracts", "contract_id")
                    key = (
                        r["contract_id"],
                        r["sla_target_id"],
                        r["period_start"],
                        r["period_end"],
                    )
                    v = r["actual_value"]
                    status = (
                        "INSUFFICIENT_DATA"
                        if v is None
                        else "MET" if v >= target["target_value"] else "BREACHED"
                    )
                    check(
                        key not in natural
                        and target["contract_id"] == key[0]
                        and contract["contract_start_date"]
                        <= key[2]
                        <= key[3]
                        <= contract["contract_end_date"]
                        and target["target_value"] == r["target_value"]
                        and status == r["compliance_status"],
                        "SLA grain, target or outcome",
                    )
                    natural.add(key)
                    outcomes[status] += 1
                elif t == "sla_breaches":
                    result = parent("sla_measurements", "measurement_id")
                    check(
                        result["compliance_status"] == "BREACHED"
                        and r["contract_id"] == result["contract_id"]
                        and r["breach_timestamp"] >= result["calculation_timestamp"],
                        "Invalid breach",
                    )
                elif t == "sla_breach_evidence":
                    source, field = {
                        "Incident": ("network_incidents", "start_timestamp"),
                        "Metric": ("network_metrics", "measurement_timestamp"),
                    }[r["evidence_type"]]
                    evidence = parent(source, "source_record_id")
                    breach = parent("sla_breaches", "breach_id")
                    result = cache["sla_measurements"][breach["measurement_id"]]
                    check(
                        r["evidence_timestamp"] == evidence[field]
                        and result["period_start"]
                        <= evidence[field].date()
                        <= result["period_end"]
                        and tower_area(evidence["tower_id"])
                        == cache["crm_contracts"][breach["contract_id"]][
                            "service_area_id"
                        ],
                        "Evidence scope",
                    )
                elif t == "sla_penalties":
                    breach = parent("sla_breaches", "breach_id")
                    check(
                        breach["contract_id"] == r["contract_id"]
                        and r["penalty_amount"] == breach["estimated_penalty"]
                        and r["assessment_timestamp"] >= breach["breach_timestamp"],
                        "Penalty",
                    )
                elif t == "cdr_call_records":
                    check(
                        r["originating_msisdn"]
                        == parent("crm_customers", "customer_id")["phone_number"]
                        and r["destination_msisdn"] in phones
                        and (r["call_end_time"] - r["call_start_time"]).total_seconds()
                        == r["call_duration_sec"]
                        >= 0
                        and r["tower_id"] == r["initial_tower_id"]
                        and tower_area(r["tower_id"])
                        == parent("crm_customers", "customer_id")["area_id"],
                        "Call identity or duration",
                    )
                elif t == "cdr_wifi_sessions":
                    check(
                        parent("inv_network_assets", "access_point_id")["asset_type"]
                        == "Access Point"
                        and r["start_time"] <= r["end_time"],
                        "AP or time",
                    )
                elif t == "cdr_data_sessions":
                    check(
                        r["session_start_time"] <= r["session_end_time"]
                        and r["tower_id"] == r["initial_tower_id"],
                        "Data session",
                    )
                elif "usage_records" in t:
                    check(
                        r["total_bytes"]
                        == sum(
                            v
                            for k, v in r.items()
                            if k.endswith("_bytes") and k != "total_bytes"
                        )
                        and r["record_start_time"] <= r["record_end_time"],
                        "Usage",
                    )
        check(count == n[t], t + " count")
    check(outcomes["BREACHED"] == n["sla_breaches"], "Breach reconciliation")
    missing = [k for k, v in geo.items() if not v["customers"] or not v["towers"]]
    check(len(geo) == 27 and not missing, "Governorate coverage")
    report = dict(
        governorates=geo,
        coverage_percentage=100,
        missing_governorates=missing,
        invalid_city_governorate_combinations=0,
        coordinate_validation=dict(
            sites_checked=n["inv_sites"],
            invalid=0,
            method="Exact match to approximate GeoNames locality",
        ),
        scope="Clean baseline",
    )
    save(root / "geographic_coverage_report.json", report)
    (root / "geographic_coverage_report.md").write_text(
        f"# Geographic coverage\n\nClean baseline covers 27 of 27 governorates (100%). No missing governorates, invalid city pairs or site mismatches across {n['inv_sites']} approximate sites.\n\nGovernorate | Customers | Subscriptions | Towers | Cells | Incidents | Complaints\n---|---:|---:|---:|---:|---:|---:\n"
        + "".join(
            k + " | " + " | ".join(map(str, v.values())) + "\n" for k, v in geo.items()
        ),
        encoding="utf8",
    )
    children = verify_cdr(c, n)
    save(
        root / "validation.json",
        dict(
            status="PASS",
            cdr_children_checked=children,
            checks=[
                "SHA-256",
                "Typed schema and row counts",
                "PK continuity and FK domains",
                "English ASCII strings",
                "Geographic reference matches",
                "CRM phone and CDR lineage",
                "Incident, KPI and complaint timing",
                "SLA grain, evaluation, evidence and penalties",
                "Audit chronology",
                "Raw row differences against issue ledger",
            ],
            source_rows=sum(n.values()),
            affected=affected,
            issues=issues,
            sla=outcomes,
            governorates=len(geo),
        ),
    )
    manifest["reports"] = {
        p.name: dict(bytes=p.stat().st_size, sha256=digest(p))
        for p in [
            root / k
            for k in (
                "generation_report.json",
                "dq_report.json",
                "dq_report.md",
                "geographic_coverage_report.json",
                "geographic_coverage_report.md",
                "validation.json",
            )
        ]
    }
    save(root / "manifest.json", manifest)
    return report
