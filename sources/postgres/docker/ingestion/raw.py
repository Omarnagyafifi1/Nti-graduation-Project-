"""Verify the raw delivery without repairing domain or referential defects."""

import hashlib
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as csv

from impactgraph_generator.source_schema import ROOT, SCHEMA, arrow, check

COUNTS = json.loads((ROOT / "config/source_counts.json").read_text())
check(COUNTS.keys() == SCHEMA.keys(), "Counts must cover exactly the source tables.")
check(all(type(n) is int and n > 0 for n in COUNTS.values()), "Invalid row counts.")
RAW = Path("/raw")


def snapshot(folder=RAW):
    """Hash the actual bytes, even if a replacement kept the size and timestamp."""
    files = {p.name for p in folder.iterdir() if p.suffix.lower() == ".csv"}
    expected = {f"{table}.csv" for table in COUNTS}
    check(
        files == expected,
        f"Expected {len(expected)} CSVs directly in raw/. "
        f"Missing: {sorted(expected - files)}. Unexpected: {sorted(files - expected)}.",
    )
    hashes = {}
    for table in COUNTS:
        path = folder / f"{table}.csv"
        check(path.is_file() and not path.is_symlink(), f"Invalid file: {path.name}")
        with path.open("rb") as src:
            hashes[table] = hashlib.file_digest(src, "sha256").hexdigest()
    return hashes


def fingerprint(hashes):
    payload = json.dumps(hashes, sort_keys=True).encode("ascii")
    return hashlib.sha256(payload).hexdigest()


def batches(table, digest, folder=RAW):
    # A single immutable file at a time. Never parse different bytes from the ones hashed.
    data = (folder / f"{table}.csv").read_bytes()
    check(
        hashlib.sha256(data).hexdigest() == digest, f"{table}.csv changed during load."
    )
    schema = arrow(table)
    seen = 0
    try:
        reader = csv.open_csv(
            pa.BufferReader(data),
            parse_options=csv.ParseOptions(
                ignore_empty_lines=False, newlines_in_values=True
            ),
            convert_options=csv.ConvertOptions(
                column_types=schema,
                strings_can_be_null=True,
                quoted_strings_can_be_null=False,
                null_values=[""],
            ),
        )
        check(reader.schema.names == schema.names, f"Header mismatch: {table}.csv")
        for block in reader:
            # The exported bundle uses consecutive BIGINT identifiers for every table.
            keys = pa.array(range(seen + 1, seen + 1 + len(block)), type=pa.int64())
            check(block.column(0).equals(keys), f"Invalid key sequence: {table}.csv")
            seen += len(block)
            for offset in range(0, len(block), 5000):
                yield block.slice(offset, 5000)
    except pa.ArrowException as exc:
        # Arrow diagnostics can include raw values. Report only the file and position.
        raise ValueError(
            f"Invalid CSV or type in {table}.csv after {seen} rows."
        ) from exc
    check(
        seen == COUNTS[table], f"{table}.csv has {seen} rows, expected {COUNTS[table]}."
    )


def check_strings(table, batch):
    # Avoid implicit code-page substitutions and truncation of trailing spaces.
    for name, (kind, _, _) in SCHEMA[table].items():
        if "CHAR" not in kind:
            continue
        values = batch.column(name)
        ascii_only = pc.all(pc.string_is_ascii(values)).as_py()
        if kind == "VARCHAR(20)":
            check(ascii_only is not False, f"{table}.{name} requires ASCII input.")
            fits = (pc.max(pc.binary_length(values)).as_py() or 0) <= 20
        elif ascii_only is False:
            fits = all(
                v is None or len(v.encode("utf-16-le")) <= 510
                for v in values.to_pylist()
            )
        else:
            fits = (pc.max(pc.binary_length(values)).as_py() or 0) <= 255
        check(fits, f"Value too long for {table}.{name}.")


def preflight(hashes, folder=RAW):
    for table, digest in hashes.items():
        for batch in batches(table, digest, folder):
            check_strings(table, batch)
    check(snapshot(folder) == hashes, "CSV files changed during validation.")
    print(f"Validated {len(hashes)} CSV files, {sum(COUNTS.values()):,} rows.")
