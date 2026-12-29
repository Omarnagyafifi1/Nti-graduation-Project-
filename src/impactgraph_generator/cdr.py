from datetime import timedelta


def ip(x):
    return f"10.{x>>16&255}.{x>>8&255}.{1+x%254}"


def session(m, i, kind):
    from .model import mix

    x = mix(i, m.seed + kind)
    bad = x % 100000 < 100000 * m.s["incident_call_share"]
    if bad:
        u, w, time = m.inc[1 + (x // 100000) % m.n["network_incidents"]]
        time += timedelta(seconds=65 + x % 900)
    else:
        u = x % m.n["crm_customers"] + 1
        w = m.home[u]
        time = m.time(x)
    time = m.shifts.get((kind, i), time)
    duration = (
        0
        if bad and kind == 0 and x % 3 == 0
        else 5 + x % (180 if bad else 650 if kind == 0 else 3600)
    )
    return u, w, m.tech[w], time, time + timedelta(seconds=duration), bad, x


def cdr(m, t, i, x):
    n = m.n
    if t.endswith("reasons"):
        names = {
            "cdr_call_failure_reasons": ["Setup failed", "Radio link failure", "Busy"],
            "cdr_data_disconnect_reasons": [
                "Signal loss",
                "Session timeout",
                "User release",
            ],
            "cdr_wifi_disconnect_reasons": [
                "Access point unreachable",
                "Idle timeout",
                "Logout",
            ],
            "cdr_wifi_auth_failure_reasons": [
                "Invalid credentials",
                "Expired token",
                "Account disabled",
            ],
        }[t]
        return (
            names[i - 1],
            ("Network" if i < 3 else "User") if "auth" not in t else "Authentication",
            names[i - 1] + " reported by the access network.",
            "Reference",
            m.start,
        )
    if t == "cdr_network_types":
        name = (
            "Global System for Mobile Communications",
            "Universal Mobile Telecommunications System",
            "Long Term Evolution",
            "New Radio",
        )[i - 1]
        return (
            ("GSM", "UMTS", "LTE", "NR")[i - 1],
            name,
            f"{i+1}G",
            name + " radio access",
            "Active",
            "Reference",
            m.start,
        )
    if t == "cdr_apn_profiles":
        return (
            ("internet", "enterprise")[i - 1],
            ("Public", "Private")[i - 1],
            "IPv4",
            ("Consumer Internet", "Enterprise Data")[i - 1],
            "Active",
            "Reference",
            m.start,
        )
    kind = 0 if "call" in t else 1 if "data" in t else 2
    parent = ("cdr_call_records", "cdr_data_sessions", "cdr_wifi_sessions")[kind]
    j = (i - 1) % n[parent] + 1
    seq = (i - 1) // n[parent] + 1
    u, w, k, start, end, bad, z = session(m, j, kind)
    tech = f"{k+1}G"
    src = ("MSC", "PGW", "WiFi")[kind]
    load = end + timedelta(seconds=45)
    status = "INTERRUPTED" if bad else "COMPLETED"
    if t == "cdr_call_records":
        dest = (u - 1 + 1 + z % (n["crm_customers"] - 1)) % n["crm_customers"] + 1
        return (
            u,
            w,
            start,
            None if start == end else start + timedelta(seconds=3),
            end,
            (end - start).seconds,
            "FAILED" if start == end else "DROPPED" if bad else "SUCCESS",
            1 if start == end else 2 if bad else None,
            tech,
            "On-net",
            load,
            m.phone[u],
            m.phone[dest],
            "Outgoing",
            w,
            k,
            src,
        )
    if t == "cdr_data_sessions":
        return (
            u,
            w,
            u,
            start,
            end,
            tech,
            1 + int(u <= n["crm_contracts"]),
            status,
            1 if bad else None,
            w,
            k,
            ip(z),
            src,
            load,
        )
    if t == "cdr_wifi_sessions":
        return (
            u,
            w,
            start,
            end,
            status,
            u,
            f"EG-Hotspot-{w}",
            "Portal",
            ip(z),
            1 if bad else None,
            src,
            load,
        )
    if t == "cdr_wifi_auth_events":
        fail = i - n[parent] - 1 in m.failed_attempts
        return (
            u,
            w,
            start - timedelta(seconds=5 + seq),
            "FAILED" if fail else "SUCCESS",
            "Invalid credentials" if fail else None,
            u,
            None if fail else j,
            "Portal",
            1 if fail else None,
            src,
            load,
        )
    parts = 1 + (n[t] - j) // n[parent]
    if "usage" in t:
        seconds = (end - start).seconds
        a = start + timedelta(seconds=seconds * (seq - 1) // parts)
        b = start + timedelta(seconds=seconds * seq // parts)
        up = 100 + x % 500000
        down = 120 + x % 9000000
        if kind == 1:
            return j, u, a, b, up, down, up + down, tech, k, src, load
        return j, up, down, up + down, a, b, src, load
    if seq == 1:
        time, event = start, "CALL_STARTED" if not kind else "SESSION_STARTED"
    elif seq == parts:
        time, event = end, (
            "DISCONNECTED"
            if kind
            else "FAILED" if start == end else "DROPPED" if bad else "CALL_ENDED"
        )
    else:
        time, event = (
            start + timedelta(seconds=(end - start).seconds * (seq - 1) // parts),
            "STATUS_UPDATE",
        )
    reason = None
    if seq == parts and seq > 1 and bad:
        reason = (
            "Signal loss"
            if kind
            else "Setup failed" if start == end else "Radio link failure"
        )
    return (
        (j, time, event)
        + ((w, reason) if kind == 0 else (reason, w))
        + (seq, k, src, load)
    )
