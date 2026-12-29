"""Export and round-trip verify the existing Parquet run without resampling."""
import json
from pathlib import Path
import pyarrow.csv as csv
import pyarrow.parquet as pq

def main():
    root = Path("output")
    dest = root / "csv"
    manifest = json.loads((root / "manifest.json").read_text())
    files = {}
    for section in ("raw", "clean", "issues"):
        for name, info in manifest["files"].items():
            if name.split("/")[0] != section:
                continue
            path = dest / ("dq_issues.csv" if section == "issues" else name + ".csv")
            path.parent.mkdir(exist_ok=True, parents=True)
            with pq.ParquetFile(info["path"]) as source:
                schema = source.schema_arrow
                with csv.CSVWriter(path, schema) as writer:
                    for batch in source.iter_batches(batch_size=10000):
                        writer.write_batch(batch)
                reader = csv.open_csv(path, convert_options=csv.ConvertOptions(
                    column_types=schema, strings_can_be_null=True, null_values=[""]))
                if reader.schema.names != schema.names:
                    raise ValueError(str(path))
                count = 0
                batches = source.iter_batches(batch_size=10000)
                remaining = None
                for batch in reader:
                    offset = 0
                    while offset < len(batch):
                        if not remaining:
                            remaining = next(batches)
                        length = min(len(remaining), len(batch) - offset)
                        for a, b in zip(remaining.columns, batch.columns, strict=True):
                            if not a.slice(0, length).equals(b.slice(offset, length)):
                                raise ValueError(f"CSV mismatch at {path} near {count + offset}")
                        remaining = remaining.slice(length)
                        offset += length
                    count += batch.num_rows
                if count != info["rows"]:
                    raise ValueError(str(path))
            files[str(path)] = count
        print(section, len(files), sum(files.values()), flush=True)
    (dest / "manifest.json").write_text(json.dumps(files, indent=2))

if __name__ == "__main__":
    main()
