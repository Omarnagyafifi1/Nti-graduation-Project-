"""Allocate defects without replacement across fact rows. Never edit keys."""

import numpy as np
import pyarrow as pa
from datetime import timedelta
from .config import SCHEMA
from .model import mix

ISSUES = pa.schema(
    [
        (
            k,
            (
                pa.int64()
                if k in ("issue_id", "record_primary_key")
                else pa.timestamp("ms") if k == "injected_timestamp" else pa.string()
            ),
        )
        for k in "issue_id table_name record_primary_key column_name issue_type issue_description severity injected_timestamp".split()
    ]
)
# Required field, invalid field, parent, chronology, consistency
RULES = {
    "cdr_call_records": "call_status originating_msisdn customer_id call_end_time destination_msisdn",
    "cdr_call_events": "event_type event_type call_id event_timestamp tower_id",
    "cdr_data_sessions": "session_status session_status customer_id session_end_time initial_tower_id",
    "cdr_data_session_events": "event_type event_type session_id event_timestamp tower_id",
    "cdr_data_usage_records": "uplink_bytes downlink_bytes session_id record_end_time total_bytes",
    "cdr_wifi_sessions": "ssid session_status access_point_id end_time device_id",
    "cdr_wifi_usage_records": "upload_bytes download_bytes wifi_session_id record_end_time total_bytes",
    "cdr_wifi_auth_events": "authentication_method authentication_status access_point_id event_timestamp device_id",
    "network_metrics": "latency_ms packet_loss_pct tower_id measurement_timestamp availability_status",
    "crm_customers": "address phone_number area_id registration_date city",
    "crm_complaints": "description status customer_id complaint_timestamp area_id",
    "crm_subscriptions": "monthly_fee subscription_status customer_id activation_date subscription_status",
    "sla_measurements": "target_value compliance_status contract_id period_end target_value",
    "inv_sites": "site_name latitude area_id installation_date longitude",
}
LABELS = [
    "missing_values",
    "invalid_values",
    "referential_integrity",
    "temporal_issues",
    "business_rule_violations",
    "duplicates",
]
DESCRIPTIONS = [
    "Required value removed",
    "Outside the allowed domain",
    "Parent key does not exist",
    "Outside the event or lifecycle window",
    "Inconsistent with linked facts",
    "Copy of a business record excluding its key",
]


class Defects:
    def __init__(self, m, c):
        q = c["data_quality"]
        self.multi = q["allow_multiple_issues_per_record"]
        self.m = m
        self.target = (
            round(sum(m.n.values()) * q["issue_percentage"] / 100)
            if q["enabled"]
            else 0
        )
        weights = np.array(
            [
                q["categories"][k]["weight"] * q["categories"][k]["enabled"]
                for k in LABELS
            ]
        )
        self.cdf = np.cumsum(weights) / max(weights.sum(), 1e-12)
        sizes = {t: max(0, m.n[t] - 1) for t in RULES}
        total = sum(sizes.values())
        self.counts = {}
        used = base = 0
        for t, v in sizes.items():
            base += v
            new = round(min(self.target, total) * base / max(1, total))
            self.counts[t] = new - used
            used = new
        self.total = used

    def mask(self, t):
        n = self.m.n[t]
        mask = np.zeros(n + 1, dtype=np.uint8)
        count = self.counts.get(t, 0)
        if count:
            rng = np.random.default_rng([self.m.seed, list(SCHEMA).index(t)])
            indices = rng.choice(n - 1, count, replace=False) + 2
            mask[indices] = (
                np.searchsorted(self.cdf, rng.random(count), side="right") + 1
            )
        return mask

    def change(self, t, row, code, anchor):
        i = row[0]
        k = int(code) - 1
        if k == 5:
            return (i,) + anchor[1:], [
                ("*", LABELS[k], DESCRIPTIONS[k] + f" from ID {anchor[0]}", "Medium")
            ]
        cols = list(SCHEMA[t])
        result = list(row)
        issues = []
        rules = RULES[t].split()
        types = [k]
        if self.multi and mix(i, self.m.seed + 13) % 8 == 0:
            for other in (2, 3, 0, 1, 4):
                if (
                    self.cdf[other] > (self.cdf[other - 1] if other else 0)
                    and rules[other] != rules[k]
                ):
                    types.append(other)
                    break
        for kind in types:
            col = rules[kind]
            pos = cols.index(col)
            old = row[pos]
            if kind == 0:
                new = None
            elif kind == 1:
                new = (
                    "01912345678"
                    if col in ("phone_number", "originating_msisdn")
                    else (
                        "INVALID"
                        if isinstance(old, str)
                        else 150.0 if col in ("latitude", "packet_loss_pct") else -1
                    )
                )
            elif kind == 2:
                new = -i
            elif kind == 3:
                new = old - timedelta(days=(self.m.end - self.m.start).days + 1)
            elif col == "destination_msisdn":
                new = row[cols.index("originating_msisdn")]
            elif col == "city":
                new = (
                    "Aswan" if self.m.places[self.m.area[i]][4] != "Aswan" else "Tanta"
                )
            elif col == "longitude":
                new = -150.0
            elif col == "availability_status":
                new = "AVAILABLE" if old == "DEGRADED" else "DEGRADED"
            elif col == "subscription_status":
                new = "Expired"
            elif col in ("tower_id", "initial_tower_id", "area_id"):
                new = (
                    old % self.m.n["inv_areas" if col == "area_id" else "inv_towers"]
                    + 1
                )
            else:
                new = old + 1
            result[pos] = new
            issues.append(
                (
                    col,
                    LABELS[kind],
                    DESCRIPTIONS[kind],
                    "High" if kind in (0, 2, 4) else "Medium",
                )
            )
        return tuple(result), issues
