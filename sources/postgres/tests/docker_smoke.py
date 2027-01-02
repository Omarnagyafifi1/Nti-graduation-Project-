"""Opt-in end-to-end test against a disposable, uniquely named Compose project."""

import json
import os
from pathlib import Path
import secrets
import subprocess
import tempfile
import uuid

ROOT = Path(__file__).resolve().parents[1]


def exercise(directory):
    project = "ig-test-" + uuid.uuid4().hex[:12]
    env = dict(
        os.environ,
        PG_PORT="0",
        POSTGRES_PASSWORD="Ig7!" + secrets.token_hex(16),
        IMPACTGRAPH_PASSWORD="Ig8!" + secrets.token_hex(16),
    )
    csv_dir = directory / "raw"
    csv_dir.mkdir()
    backups = directory / "backups"
    backups.mkdir()
    tables = json.loads((ROOT / "config/schema.json").read_text())
    # The team's CSV export has single-line records and at least two rows per table.
    for table in tables:
        filename = table + ".csv"
        with (ROOT / "raw" / filename).open("rb") as src:
            (csv_dir / filename).write_bytes(b"".join(next(src) for _ in range(3)))
    counts = directory / "counts.json"
    counts.write_text(json.dumps(dict.fromkeys(tables, 2)))
    override = directory / "compose.json"
    override.write_text(
        json.dumps(
            {
                "services": {
                    "ingest": {
                        "volumes": [
                            f"{csv_dir.as_posix()}:/raw:ro",
                            f"{backups.as_posix()}:/backups",
                            f"{counts.as_posix()}:/app/config/source_counts.json:ro",
                        ]
                    },
                }
            }
        )
    )

    def compose(*args, failure=False):
        result = subprocess.run(
            [
                "docker",
                "compose",
                "-p",
                project,
                "-f",
                "docker-compose.yml",
                "-f",
                str(override),
                *args,
            ],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=600,
        )
        output = result.stdout + result.stderr
        if (result.returncode != 0) != failure:
            raise RuntimeError(f"Unexpected status for {args[0]}: {output[-1800:]}")
        return output

    def sql(query, database="impactgraph_network"):
        return compose(
            "exec",
            "-T",
            "postgres",
            "psql",
            "-U",
            "postgres",
            "-d",
            database,
            "-v",
            "ON_ERROR_STOP=1",
            "-Atc",
            query,
        )

    def start(status):
        compose("up", "-d")
        compose("wait", "ingest")
        log = compose("logs", "--tail", "1", "ingest")
        assert status in log, log
        print(log.strip(), flush=True)

    try:
        compose("build")
        start("COMMITTED")
        area = csv_dir / "inv_areas.csv"
        original = area.read_bytes()
        query = "SELECT area_name FROM inventory.areas WHERE area_id = 1"
        sql("UPDATE inventory.areas SET area_name='LocalEdit' WHERE area_id = 1")
        compose("up", "-d", "--force-recreate", "postgres")
        start("UNCHANGED")
        assert "LocalEdit" in sql(query)
        area.unlink()
        assert "Missing:" in compose("run", "--rm", "ingest", failure=True)
        area.write_bytes(original.replace(b'"Cairo"', b'"Updated"', 1))
        assert area.read_bytes() != original, "Use the standard team export."
        failure = compose(
            "run",
            "--rm",
            "--entrypoint",
            "python",
            "ingest",
            "-c",
            "import ingest; ingest.ARCHIVE=ingest.Path('/no-such-dir'); ingest.main()",
            failure=True,
        )
        assert "no-such-dir" in failure, failure
        assert "LocalEdit" in sql(query)
        print("Missing file and failed backup preserved local rows.", flush=True)
        sql(
            "ALTER TABLE inventory.areas ADD CONSTRAINT fail_load CHECK (area_name <> 'Updated')"
        )
        result = compose("run", "--rm", "ingest", failure=True)
        if "23514" not in result:
            print(compose("logs", "--tail", "12", "postgres"))
            raise RuntimeError(result)
        assert "LocalEdit" in sql(query)
        sql("ALTER TABLE inventory.areas DROP CONSTRAINT fail_load")
        print("Failed insert rolled back the entire refresh.", flush=True)
        start("COMMITTED")
        assert "Updated" in sql(query)
        start("UNCHANGED")
        snapshots = [
            p
            for p in backups.iterdir()
            if p.is_dir() and not p.name.endswith(".partial")
        ]
        assert len(snapshots) == 2
        print(compose("run", "--rm", "ingest", "restore", snapshots[0].name).strip())
        assert "LocalEdit" in sql(query, "impactgraph_network_restored")
        assert "Updated" in sql(query)
        assert "Refusing" in compose(
            "run", "--rm", "ingest", "restore", snapshots[0].name, failure=True
        )
        print("PASS: isolated refresh, recovery and overwrite protection.")
    finally:
        # Only the random test project owns these resources. Never touch the user's volume.
        compose("down", "--volumes", "--rmi", "local")


if __name__ == "__main__":
    (ROOT / "tmp").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as directory:
        exercise(Path(directory))
