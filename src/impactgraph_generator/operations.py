from datetime import timedelta
from decimal import Decimal


def inventory(m, t, i, x):
    n = m.n
    date = m.start.date()
    if t == "inv_areas":
        return m.places[i][:5]
    if t == "inv_sites":
        k = m.site[i]
        p = m.places[k]
        return (
            f"{p[0]} Site {i}",
            k,
            p[5],
            p[6],
            ("Ground", "Rooftop")[x % 2],
            "Active",
            date,
        )
    w = (i - 1) % n["inv_towers"] + 1
    site = m.tower_site[w]
    tech = m.tech[w]
    if t == "inv_towers":
        return (
            site,
            f"{m.places[m.site[site]][0]} Tower {i}",
            f"{tech+1}G",
            ("Macro", "Micro")[x % 2],
            date,
            "Operational",
            1000 + x % 1800,
        )
    if t == "inv_cells":
        return (
            w,
            f"Sector {i}",
            (i - 1) // n["inv_towers"] + 1,
            ("900 MHz", "2100 MHz", "1800 MHz", "3500 MHz")[tech - 1],
            f"{tech+1}G",
            "Active",
        )
    if t == "inv_network_assets":
        ap = i <= n["inv_towers"]
        return (
            site,
            w,
            f"Network asset {i}",
            "Access Point" if ap else "Router",
            "Cisco",
            "Catalyst AP" if ap else "ISR",
            date,
            m.end.date(),
            "Active",
        )
    return (
        i,
        "Installed",
        "Active",
        m.start + timedelta(hours=1 + x % 22),
        "Commissioning completed",
    )


def complaint(m, i):
    j = (i - 1) % m.n["network_incidents"] + 1
    user, w, time = m.inc[j]
    if i <= round(m.s["incident_complaint_share"] * m.n["crm_complaints"]):
        return user, time + timedelta(minutes=5 + i % 18), True
    return (i - 1) % m.n["crm_customers"] + 1, m.time(i * 3571), False


def crm(m, t, i, x):
    n = m.n
    u = (i - 1) % n["crm_customers"] + 1
    area = m.area[u]
    date = m.start.date()
    if t == "crm_customers":
        p = m.places[area]
        biz = i <= n["crm_contracts"]
        street = (
            "El Geish",
            "El Tahrir",
            "El Nasr",
            "El Gomhoria",
            "El Horreya",
            "Gamal Abdel Nasser",
            "El Salam",
            "El Nile",
        )[x % 8]
        return (
            date + timedelta(days=x % 2),
            "Business" if biz else "Individual",
            "SME" if biz else "Consumer",
            "Postpaid" if biz or x % 4 == 0 else "Prepaid",
            p[1],
            area,
            "Active",
            m.phone[i],
            m.names[i],
            f"{1+x%190} {street} Street, {p[0]}, {p[4]}, Egypt",
        )
    if t == "crm_subscriptions":
        k = x % 4 + 1
        return (
            u,
            k,
            ("Connect", "Plus", "Max", "Ultra")[k - 1],
            date + timedelta(days=2),
            None,
            Decimal(75 * k),
            "Active",
        )
    if t == "crm_contracts":
        return (
            u,
            f"Business Connectivity {i}",
            date + timedelta(days=2),
            m.end.date(),
            "Active",
            area,
        )
    if t == "crm_contract_sla_targets":
        return i, "Availability", Decimal("99.5"), ">=", "Daily", "Fixed", m.fee
    j = (i - 1) % n["crm_complaints"] + 1
    u, time, impact = complaint(m, j)
    channel = ("Call Center", "Website", "Mobile App")[j % 3]
    if t == "crm_interactions":
        return (
            u,
            j,
            time + timedelta(minutes=2 + 10 * ((i - 1) // n["crm_complaints"])),
            channel,
            "Follow-up",
            1 + x % 450,
            40 + x % 440,
            "Case reviewed",
        )
    closed = x % 5 != 0
    return (
        u,
        time,
        "Network" if impact else "Billing",
        "Service degradation" if impact else "Plan charge",
        (
            (
                "Customer reported frequent call drops.",
                "Mobile data has slowed considerably.",
                "Customer reported unstable mobile coverage.",
            )[x % 3]
            if impact
            else "Customer requested a review of the monthly fee."
        ),
        channel,
        "High" if impact else "Medium",
        "Resolved" if closed else "Open",
        time + timedelta(minutes=2),
        time + timedelta(hours=2) if closed else None,
        (
            "Service restored"
            if closed and impact
            else "Charge explained" if closed else None
        ),
        m.area[u],
    )


def network(m, t, i, x):
    if t == "network_metric_thresholds":
        k = (i - 1) // 4
        return (
            ("latency_ms", "packet_loss_pct", "signal_strength")[k],
            f"{2+(i-1)%4}G",
            (100, 2, -100)[k],
            (180, 5, -112)[k],
            ("<" if k == 2 else ">"),
            m.start,
            None,
        )
    bad = i < len(m.inc)
    if bad:
        _, w, time = m.inc[i]
    else:
        w = (i - 1) % m.n["inv_towers"] + 1
        slot = (i - 1) // m.n["inv_towers"]
        time = m.start + timedelta(
            days=3 + slot * m.days // (1 + m.n["network_metrics"] // m.n["inv_towers"]),
            seconds=3600 * 4 + (w * 43 + slot) % 10800,
        )
    if t == "network_incidents":
        closed = (
            i <= m.n["sla_breaches"] or x % 10000 >= 10000 * m.s["open_incident_share"]
        )
        return (
            w,
            time,
            time + timedelta(minutes=35 + x % 65) if closed else None,
            ("Congestion", "Degradation")[x % 2],
            ("High", "Medium", "Critical")[x % 3],
            "Automated" if x % 5 else "Manual",
            "Resolved" if closed else "Investigating",
            (
                "Suspected backhaul congestion"
                if x % 2 == 0
                else "Suspected radio interference"
            ),
            "Traffic rerouted and radio parameters adjusted." if closed else None,
        )
    return (
        w,
        time + timedelta(minutes=1),
        (-119 if bad else -93) + x % 15,
        (-18 if bad else -10) + x % 6,
        (200 if bad else 15) + x % 60,
        x % 50000 / 10,
        10 + x % 950,
        (6 if bad else 0) + x % 100 / 100,
        "DEGRADED" if bad else "AVAILABLE",
    )


def sla(m, t, i, x):
    n = m.n
    k = n["crm_contracts"]
    contract = (i - 1) % k + 1
    date = m.period(i)
    calculated = date + timedelta(days=1, minutes=5)
    if t == "sla_measurements":
        bad = i <= n["sla_breaches"]
        missing = not bad and x % 10000 < m.s["insufficient_share"] * 10000
        return (
            contract,
            contract,
            date.date(),
            date.date(),
            (
                None
                if missing
                else Decimal((9300 if bad else 9950) + x % (600 if bad else 51)) / 100
            ),
            Decimal("99.5"),
            "INSUFFICIENT_DATA" if missing else "BREACHED" if bad else "MET",
            calculated,
        )
    if t == "sla_breaches":
        return (
            i,
            contract,
            calculated + timedelta(minutes=1),
            "Availability",
            "High" if x % 2 else "Medium",
            "Under Review",
            m.fee,
        )
    if t == "sla_penalties":
        return (
            i,
            contract,
            "Fixed",
            m.fee,
            "EGP",
            "Estimated",
            calculated + timedelta(hours=1),
        )
    j = (i - 1) % n["sla_breaches"] + 1
    metric = i > n["sla_breaches"]
    return (
        j,
        "Metric" if metric else "Incident",
        j,
        m.inc[j][2] + timedelta(minutes=int(metric)),
        (
            "Degraded tower KPI during the evaluation day."
            if metric
            else "Service area incident during the evaluation day."
        ),
    )


def audit(m, t, i, x):
    time = m.time(x)
    seconds = 30 + x % 1800
    failed = x % 11 == 0
    src = ("CRM", "CDR", "Inventory", "Network", "SLA")[i % 5]
    return (
        src + " import",
        src,
        time,
        time + timedelta(seconds=seconds),
        seconds,
        "FAILED" if failed else "SUCCESS",
        1000 + x % 50000,
        1 + x % 30 if failed else 0,
        "Extract" if failed else "Load",
        "Validation" if failed else None,
        "Missing tower identifier" if failed else None,
        int(failed),
    )
