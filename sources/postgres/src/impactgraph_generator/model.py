"""Shared deterministic identities, topology and time windows. All internal indices are one-based."""

from datetime import datetime, timedelta
from decimal import Decimal
import numpy as np
from faker import Faker
from .config import GEO, plan
from .cdr import cdr
from .operations import inventory, network, crm, sla, audit


def international(phone):
    return "+20" + phone[1:] if phone.startswith("0") else phone


def cycle(i, n):
    return (i - 1) % n + 1


def mix(i, seed):
    x = (i + seed * 2654435761) & 0xFFFFFFFF
    x = ((x ^ (x >> 16)) * 0x7FEB352D) & 0xFFFFFFFF
    x = ((x ^ (x >> 15)) * 0x846CA68B) & 0xFFFFFFFF
    return x ^ (x >> 16)


class Model:
    def __init__(self, c):
        self.n = n = plan(c)
        self.s = s = c["scenarios"]
        g = c["generation"]
        self.seed = g["random_seed"]
        rng = np.random.default_rng(self.seed)
        a = c["localization"]["geography"]
        self.start = datetime.fromisoformat(g["date_start"])
        self.end = datetime.fromisoformat(g["date_end"])
        self.days = (self.end - self.start).days - 5
        self.fee = Decimal(str(s["fixed_estimate_egp"]))
        self.places = [None]
        weights = []
        for key in ["cities", "towns", "districts", "villages"]:
            if (
                key == "districts"
                and not a["include_districts"]
                or key == "villages"
                and not a["include_rural_areas"]
            ):
                continue
            for j, gov in enumerate(GEO):
                for point in gov[key]:
                    name = point["name"]
                    city = gov["administrative_center"] if key == "districts" else name
                    self.places.append(
                        (
                            name,
                            city,
                            gov["region"],
                            dict(
                                cities="Urban",
                                towns="Town",
                                villages="Rural",
                                districts="District",
                            )[key],
                            gov["governorate"],
                            point["latitude"],
                            point["longitude"],
                        )
                    )
                    weights.append(
                        (
                            1
                            if a["distribution_mode"] == "equal"
                            else s["governorate_weights"][j]
                        )
                        * dict(
                            cities=1,
                            towns=0.45,
                            districts=0.25,
                            villages=s["rural_weight"],
                        )[key]
                    )
        size = len(weights)
        for j, gov in enumerate(GEO):
            ids = [
                i for i, p in enumerate(self.places[1:]) if p[4] == gov["governorate"]
            ]
            total = sum(weights[i] for i in ids)
            for i in ids:
                weights[i] *= (
                    1
                    if a["distribution_mode"] == "equal"
                    else s["governorate_weights"][j]
                ) / total

        def distribute(count, minimum):
            ids = list(range(1, size + 1))
            for j, gov in enumerate(GEO):
                ids += [j + 1] * max(
                    0,
                    minimum - sum(p[4] == gov["governorate"] for p in self.places[1:]),
                )
            if len(ids) > count:
                raise ValueError(
                    "Too few rows for all localities plus geographic minima"
                )
            return (
                [0]
                + ids
                + rng.choice(
                    np.arange(1, size + 1),
                    count - len(ids),
                    p=np.array(weights) / sum(weights),
                ).tolist()
            )

        self.site = distribute(n["inv_sites"], 1)
        self.tower_site = list(range(n["inv_sites"] + 1))
        for j, gov in enumerate(GEO):
            self.tower_site += [j + 1] * max(
                0,
                a["minimum_towers_per_governorate"]
                - sum(self.places[k][4] == gov["governorate"] for k in self.site[1:]),
            )
        if len(self.tower_site) > n["inv_towers"] + 1:
            raise ValueError("Insufficient towers for minima")
        self.tower_site += rng.integers(
            1, n["inv_sites"] + 1, n["inv_towers"] + 1 - len(self.tower_site)
        ).tolist()
        towers = [[] for _ in self.places]
        for i, k in enumerate(self.tower_site[1:], 1):
            towers[self.site[k]].append(i)
        self.tech = [0] + rng.choice(
            [1, 2, 3, 4], n["inv_towers"], p=[0.07, 0.23, 0.62, 0.08]
        ).tolist()
        self.area = distribute(
            n["crm_customers"], a["minimum_customers_per_governorate"]
        )
        self.home = [0] + [
            towers[k][mix(i, self.seed) % len(towers[k])]
            for i, k in enumerate(self.area[1:])
        ]
        prefixes = list(dict.fromkeys(g["phone_number_prefixes"]))
        self.phone = [""]
        for i in range(n["crm_customers"]):
            number = (
                prefixes[i % len(prefixes)]
                + f"{(i//len(prefixes)*7393913+self.seed*17123)%100000000:08}"
            )
            self.phone.append(
                number
                if g["phone_number_format"] == "local_egyptian"
                else international(number)
            )
        fake = Faker("en_US")
        fake.seed_instance(self.seed)
        male = "Ahmed Mahmoud Mohamed Hassan Youssef Mostafa Sherif Amr Ibrahim Abdelrahman Mina Omar Ali Hany Khaled Karim Tarek Samir Adel Ashraf Magdy Ayman Fady Islam Osama Ziad Ehab Rami Walid Sameh Nader Hesham Hussein Abdelaziz Fawzy Essam Bassem Hamza".split()
        first = (
            male
            + "Mariam Salma Yara Nada Nour Farida Dina Aya Heba Hagar Mona Iman Mai Sara Rana Reem Yasmine Noura Rahma Asmaa Hala Laila Malak Menna Jana Fatma Amal Dalia Rania Basma Shimaa Marwa Hana Nesma".split()
        )
        self.names = [""] + [
            " ".join(fake.random_element(v) for v in [first, male, male])
            for _ in self.area[1:]
        ]
        self.inc = [None]
        for i in range(1, n["network_incidents"] + 1):
            user = (
                cycle(i, n["crm_contracts"])
                if i <= n["sla_breaches"]
                else cycle(i, n["crm_customers"])
            )
            time = self.period(i) + timedelta(
                seconds=8 * 3600 + mix(i, self.seed) % 39600
            )
            self.inc.append((user, self.home[user], time))

        # Resolve clock collisions once so every child reproduces its parent's time.
        from .cdr import session

        self.shifts = {}
        for kind, table in enumerate(
            ("cdr_call_records", "cdr_data_sessions", "cdr_wifi_sessions")
        ):
            seen = set()
            for i in range(1, n[table] + 1):
                user, _, _, start, *_ = session(self, i, kind)
                instant = start
                while (user, instant) in seen:
                    instant += timedelta(seconds=1)
                if instant != start:
                    self.shifts[kind, i] = instant
                seen.add((user, instant))
        # Additional attempts are either failures or successful repeat checks.
        total = n["cdr_wifi_auth_events"]
        self.failed_attempts = set(
            rng.choice(
                total - n["cdr_wifi_sessions"],
                round(total * s["auth_failure_share"]),
                replace=False,
            ).tolist()
        )

    def period(self, i):
        k = self.n["crm_contracts"]
        return self.start + timedelta(
            days=3 + (mix(cycle(i, k), self.seed) + (i - 1) // k) % self.days
        )

    def time(self, x):
        return self.start + timedelta(
            days=3 + x % self.days, seconds=3600 * 3 + (x // self.days) % 64800
        )

    def row(self, t, i):
        return (i,) + {
            "inv": inventory,
            "crm": crm,
            "network": network,
            "sla": sla,
            "pipeline": audit,
            "cdr": cdr,
        }[t.split("_")[0]](self, t, i, mix(i, self.seed))
