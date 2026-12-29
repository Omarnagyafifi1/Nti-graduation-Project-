from pathlib import Path
import csv
from datetime import date, datetime
from decimal import Decimal
import pyarrow as pa
import pyarrow.parquet as pq
from .config import check


class Writer:
    def __init__(self, path, schema, compression):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        self.schema = schema
        self.count = 0
        self.csv = path.suffix == ".csv"
        if self.csv:
            self.file = path.open("w", encoding="utf8", newline="")
            self.writer = csv.writer(self.file)
            self.writer.writerow(schema.names)
        else:
            self.file = pq.ParquetWriter(path, schema, compression=compression)

    def write(self, rows):
        if not rows:
            return
        self.count += len(rows)
        if self.csv:
            self.writer.writerows(rows)
        else:
            batch = pa.Table.from_arrays(
                [
                    pa.array(col, type=f.type)
                    for col, f in zip(zip(*rows), self.schema, strict=True)
                ],
                schema=self.schema,
            )
            self.file.write_table(batch)

    def close(self):
        self.file.close()
        return dict(
            path=str(self.path), rows=self.count, bytes=self.path.stat().st_size
        )


def read(path, schema, size):
    if path.suffix == ".parquet":
        with pq.ParquetFile(path) as f:
            check(f.schema_arrow == schema, f"Schema mismatch {path}")
            for batch in f.iter_batches(batch_size=size):
                yield batch
    else:
        with path.open(encoding="utf8", newline="") as f:
            reader = csv.reader(f)
            check(next(reader) == schema.names, f"CSV header {path}")
            parsers = [
                {
                    "timestamp[ms]": datetime.fromisoformat,
                    "date32[day]": date.fromisoformat,
                    "double": float,
                    "int64": int,
                    "int32": int,
                    "decimal128(18, 4)": Decimal,
                    "string": str,
                }[str(field.type)]
                for field in schema
            ]
            rows = []
            for row in reader:
                rows.append(
                    {
                        k: p(v) if v else None
                        for k, p, v in zip(schema.names, parsers, row, strict=True)
                    }
                )
                if len(rows) == size:
                    yield pa.RecordBatch.from_pylist(rows, schema=schema)
                    rows = []
            if rows:
                yield pa.RecordBatch.from_pylist(rows, schema=schema)


def raw_schema(schema):
    return pa.schema([(f.name, f.type) for f in schema])


def paths(c, t):
    o = c["output"]
    root = Path(o["directory"])
    name = t + "." + o["format"]
    return root.parent / "clean" / name, root / name
