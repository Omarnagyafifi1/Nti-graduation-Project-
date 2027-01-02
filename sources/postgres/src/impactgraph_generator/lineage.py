"""Bounded column projections for validating CDR children against their saved parents."""

import numpy as np
from .config import check, arrow
from .storage import paths, read


def verify_cdr(c, n):
    size = c["generation"]["batch_size"]
    families = [
        (
            "cdr_call_records",
            "call_id",
            "call_start_time",
            "call_end_time",
            ["cdr_call_events"],
        ),
        (
            "cdr_data_sessions",
            "session_id",
            "session_start_time",
            "session_end_time",
            ["cdr_data_session_events", "cdr_data_usage_records"],
        ),
        (
            "cdr_wifi_sessions",
            "wifi_session_id",
            "start_time",
            "end_time",
            ["cdr_wifi_usage_records", "cdr_wifi_auth_events"],
        ),
    ]
    checked = 0
    for parent, key, start, end, children in families:
        fields = [start, end, "customer_id"] + (
            ["access_point_id"] if "wifi" in parent else ["tower_id", "network_type_id"]
        )
        index = {k: np.zeros(n[parent] + 1, dtype="int64") for k in fields}
        for b in read(paths(c, parent)[0], arrow(parent), size):
            ids = b.column(0).to_numpy()
            for k in fields:
                index[k][ids] = b.column(k).to_numpy().astype("int64")
            if key == "call_id":
                status = b.column("call_status").to_numpy(zero_copy_only=False)
                check(
                    np.isin(status, ["SUCCESS", "FAILED", "DROPPED"]).all()
                    and np.array_equal(
                        status == "FAILED",
                        b.column("call_answer_time")
                        .is_null()
                        .to_numpy(zero_copy_only=False),
                    )
                    and np.array_equal(
                        status == "SUCCESS",
                        b.column("failure_code")
                        .is_null()
                        .to_numpy(zero_copy_only=False),
                    ),
                    "Call lifecycle",
                )
        order = np.lexsort((index[start][1:], index["customer_id"][1:])) + 1
        check(
            not np.any(
                (np.diff(index[start][order]) == 0)
                & (np.diff(index["customer_id"][order]) == 0)
            ),
            parent + " duplicate customer start",
        )
        for t in children:
            if "auth" in t:
                authenticated = np.zeros(n[parent] + 1, dtype=bool)
            for b in read(paths(c, t)[0], arrow(t), size):
                checked += len(b)
                linked = b.column(key).is_valid().to_numpy(zero_copy_only=False)
                ids = b.column(key).drop_null().to_numpy()
                for field in fields[2:]:
                    if field in b.schema.names:
                        check(
                            np.array_equal(
                                index[field][ids], b.column(field).to_numpy()[linked]
                            ),
                            t + " parent " + field,
                        )
                if "auth" in t:
                    authenticated[ids] = True
                    check(
                        np.array_equal(
                            linked,
                            b.column("authentication_status").to_numpy(
                                zero_copy_only=False
                            )
                            == "SUCCESS",
                        )
                        and np.array_equal(
                            linked,
                            b.column("auth_failure_code")
                            .is_null()
                            .to_numpy(zero_copy_only=False),
                        ),
                        "Authentication link",
                    )
                    check(
                        (
                            b.column("event_timestamp")
                            .to_numpy()[linked]
                            .astype("int64")
                            <= index[start][ids]
                        ).all(),
                        "Authentication timing",
                    )
                else:
                    for field in (
                        ["event_timestamp"]
                        if "events" in t
                        else ["record_start_time", "record_end_time"]
                    ):
                        times = b.column(field).to_numpy().astype("int64")
                        check(
                            linked.all()
                            and (index[start][ids] <= times).all()
                            and (times <= index[end][ids]).all(),
                            t + " outside parent interval",
                        )
            if "auth" in t:
                check(
                    authenticated[1:].all(),
                    "Wi-Fi session without successful authentication",
                )
    return checked
