"""PostgreSQL source routing and DDL derived from the export contract."""

from impactgraph_generator.source_schema import DOMAINS, SCHEMA
from raw import COUNTS

READER = "impactgraph_reader"
DBS = {
    "impactgraph_cdr": ("cdr",),
    "impactgraph_crm": ("crm",),
    "impactgraph_network": ("inventory", "monitoring", "audit"),
}
TYPES = {
    "BIGINT": "bigint",
    "INT": "integer",
    "DATETIME2(3)": "timestamp(3) without time zone",
    "DATE": "date",
    "FLOAT": "double precision",
    "DECIMAL(18,4)": "numeric(18,4)",
    "NVARCHAR(255)": "varchar(255)",
    "VARCHAR(20)": "varchar(20)",
}


def name(table):
    prefix, local = table.split("_", 1)
    if prefix not in ("inv", "crm", "cdr"):
        local = table
    return f"{DOMAINS[prefix]}.{local}"


def tables(database):
    return [t for t in COUNTS if name(t).split(".")[0] in DBS[database]]


def ddl(database):
    for schema in DBS[database]:
        yield f"CREATE SCHEMA {schema}"
        yield f"GRANT USAGE ON SCHEMA {schema} TO {READER}"
    for table in tables(database):
        fields = []
        for col, (kind, _, _) in SCHEMA[table].items():
            key = " PRIMARY KEY" if not fields else ""
            fields.append(f'"{col}" {TYPES[kind]}{key}')
        yield f"CREATE TABLE {name(table)} (" + ", ".join(fields) + ")"
        yield f"GRANT SELECT ON {name(table)} TO {READER}"
        for col, (_, _, reference) in SCHEMA[table].items():
            if reference:
                yield f'CREATE INDEX ON {name(table)} ("{col}")'
