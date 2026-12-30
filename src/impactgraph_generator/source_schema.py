"""Shared CSV types and SQL names, independent of the generator and geography files."""

import json
from pathlib import Path

import pyarrow as pa

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "config/schema.json").read_text())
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


DOMAINS = {
    "crm": "crm",
    "cdr": "cdr",
    "inv": "inventory",
    "network": "monitoring",
    "sla": "monitoring",
    "pipeline": "audit",
}


def source_name(table):
    prefix, short = table.split("_", 1)
    local = short if prefix in ("crm", "cdr", "inv") else table
    return f"[{DOMAINS[prefix]}].[{local}]"
