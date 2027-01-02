import json, logging, time, hashlib
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from .config import plan, arrow
from .model import Model
from .storage import Writer, paths, raw_schema
from .quality import Defects, ISSUES


def now():
    return datetime.now(ZoneInfo("Africa/Cairo"))


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf8")


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def generate(c):
    start = now()
    clock = time.perf_counter()
    g, o, q = c["generation"], c["output"], c["data_quality"]
    root = Path(o["directory"]).parent
    root.mkdir(parents=True, exist_ok=True)
    counts = plan(c)
    logging.info("Source plan %s", counts)
    m = Model(c)
    dq = Defects(m, c)
    size = g["batch_size"]
    total = sum(counts.values())
    fmt = o["format"]
    compression = o["compression"] if fmt == "parquet" else "none"
    stamp = start.replace(tzinfo=None, microsecond=0)
    files = {}
    names = ["by_column", "by_category", "by_severity", "by_table"]
    stats = {name: Counter() for name in names}
    issues = affected = 0
    ledger = Writer(root / ("dq_issues." + fmt), ISSUES, compression)
    with ThreadPoolExecutor(max_workers=g["parallel_workers"]) as pool:
        for t, n in counts.items():
            mask = dq.mask(t)
            a, b = paths(c, t)
            clean = Writer(a, arrow(t), compression)
            raw = Writer(b, raw_schema(arrow(t)), compression)
            anchor = None
            for offset in range(1, n + 1, size):
                base = [m.row(t, i) for i in range(offset, min(n + 1, offset + size))]
                task = pool.submit(clean.write, base)
                dirty = []
                logs = []
                for row in base:
                    i = row[0]
                    if not mask[i]:
                        anchor = row
                        dirty.append(row)
                        continue
                    changed, entries = dq.change(t, row, mask[i], anchor)
                    dirty.append(changed)
                    affected += 1
                    for col, label, desc, severity in entries:
                        issues += 1
                        logs.append((issues, t, i, col, label, desc, severity, stamp))
                        for key, value in zip(
                            names, [t + "." + col, label, severity, t]
                        ):
                            stats[key][value] += 1
                other = pool.submit(raw.write, dirty)
                ledger.write(logs)
                task.result()
                other.result()
            files["clean/" + t] = clean.close()
            files["raw/" + t] = raw.close()
            logging.info("Wrote %s %d", t, n)
    files["issues"] = ledger.close()
    for item in files.values():
        item["sha256"] = digest(item["path"])
    pct = 100 * affected / total
    report = dict(
        total_records=total,
        clean_records=total - affected,
        affected_records=affected,
        affected_percentage=pct,
        actual_percentage=pct,
        target_percentage=q["issue_percentage"] if q["enabled"] else 0,
        total_issues=issues,
        **stats,
    )
    save(root / "dq_report.json", report)
    (root / "dq_report.md").write_text(
        "# Data quality\n\n"
        + f'{affected:,} of {total:,} rows affected ({pct:.4f}%). Target {report["target_percentage"]}%. {total-affected:,} unaffected. {issues:,} defects.\n'
        + "".join(
            "\n## Issues "
            + key.replace("_", " ")
            + "\n\nGroup | Count\n---|---:\n"
            + "".join(f"{k} | {v:,}\n" for k, v in data.most_common())
            for key, data in stats.items()
        ),
        encoding="utf8",
    )
    elapsed = time.perf_counter() - clock
    common = dict(
        project=c["project"]["name"],
        generation_timestamp=start.isoformat(),
        random_seed=g["random_seed"],
        total_source_records=total,
        table_count=len(counts),
        counts=counts,
        format=fmt,
        compression=compression,
    )
    save(
        root / "generation_report.json",
        dict(
            **common,
            start=start.isoformat(),
            end=now().isoformat(),
            duration_seconds=elapsed,
            rows_per_second=total / elapsed,
            file_sizes={k: v["bytes"] for k, v in files.items()},
            errors=[],
            warnings=(
                []
                if dq.target == affected
                else ["Affected count capped by available fact rows"]
            ),
        ),
    )
    save(
        root / "manifest.json",
        dict(
            **common,
            files=files,
            data_quality=q,
            affected_records=affected,
            total_issues=issues,
        ),
    )
    return report
