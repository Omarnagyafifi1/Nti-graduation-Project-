import json
from pathlib import Path
from unittest.mock import patch
import pytest
import pyarrow.parquet as pq
from impactgraph_generator.config import SCHEMA, arrow, load, plan, GEO
from impactgraph_generator.pipeline import generate
from impactgraph_generator.validate import validate
from impactgraph_generator.model import Model, international
from impactgraph_generator.storage import paths, read, raw_schema
from impactgraph_generator.sqlserver import ddl, bulk, engine
from impactgraph_generator.quality import ISSUES


@pytest.fixture
def cfg(tmp_path):
    c = load()
    c["generation"]["total_records"] = 10000
    c["output"]["directory"] = str(tmp_path / "data")
    return c


def test_plan(cfg):
    assert len(SCHEMA) == 34 and sum(plan(load()).values()) == 3000000
    assert json.loads(Path("config/source_counts.json").read_text()) == plan(load())
    assert sum(len(x) for x in SCHEMA.values()) > 280
    for t, x in SCHEMA.items():
        assert not arrow(t)[0].nullable
        for typ, null, f in x.values():
            assert not f or f in SCHEMA
    assert SCHEMA["crm_customers"]["phone_number"] == ["VARCHAR(20)", False, None]
    assert not SCHEMA["sla_breach_evidence"]["source_record_id"][2]
    cfg["tables"] = dict(distribution_mode="explicit", counts=plan(cfg))
    plan(cfg)
    cfg["tables"]["counts"]["crm_customers"] = 1
    with pytest.raises(ValueError):
        plan(cfg)


@pytest.mark.parametrize(
    "key,value",
    [("total_records", 100), ("batch_size", 0), ("phone_number_prefixes", ["013"])],
)
def test_invalid(cfg, key, value):
    cfg["generation"][key] = value
    with pytest.raises(ValueError):
        plan(cfg)


def test_equivalence(cfg, tmp_path):
    assert len(GEO) == 27 and str(GEO).isascii()
    cfg["generation"]["batch_size"] = 377
    outputs = []
    for fmt in ("parquet", "csv"):
        cfg["output"]["format"] = fmt
        report = generate(cfg)
        geo = validate(cfg)
        assert len(geo["governorates"]) == 27 and all(
            v["customers"] and v["towers"] for v in geo["governorates"].values()
        )
        assert (
            report["affected_records"] == 3000 < report["total_issues"]
            and len(report["by_category"]) == 6
        )
        assert "crm_customers.phone_number" in report["by_column"]
        assert all(
            p.read_text(encoding="utf8").isascii() for p in tmp_path.glob("*.md")
        )
        data = {}
        for t in SCHEMA:
            for raw, p in enumerate(paths(cfg, t)):
                schema = raw_schema(arrow(t)) if raw else arrow(t)
                data[t, raw] = [r for b in read(p, schema, 377) for r in b.to_pylist()]
                assert len(data[t, raw]) == plan(cfg)[t]
        data["issues"] = [
            tuple(r.values())[:-1]
            for b in read(tmp_path / ("dq_issues." + fmt), ISSUES, 377)
            for r in b.to_pylist()
        ]
        assert len(set((r[1], r[2]) for r in data["issues"])) == 3000
        outputs.append(data)
    assert outputs[0] == outputs[1]
    assert (
        pq.ParquetFile(tmp_path / "data/crm_customers.parquet")
        .metadata.row_group(0)
        .column(0)
        .compression
        == "SNAPPY"
    )
    assert all(
        r["phone_number"].startswith(("010", "011", "012", "015"))
        and len(r["phone_number"]) == 11
        and "Egypt" in r["address"]
        for r in data["crm_customers", 0]
    )
    assert international("01012345678") == "+201012345678"
    assert {r["compliance_status"] for r in data["sla_measurements", 0]} == {
        "MET",
        "BREACHED",
        "INSUFFICIENT_DATA",
    }


def test_disabled_and_loader(cfg, tmp_path):
    cfg["data_quality"]["enabled"] = False
    assert generate(cfg)["total_issues"] == 0
    validate(cfg)
    ddl(cfg, tmp_path)
    sql = " ".join(p.read_text() for p in tmp_path.glob("*.sql"))
    assert (
        "VARCHAR(20)" in sql
        and (tmp_path / "03_create_tables.sql").read_text().count("CREATE TABLE") == 34
        and (tmp_path / "04_create_constraints.sql").read_text().count("PRIMARY KEY")
        == 34
        and "FOREIGN KEY ([source_record_id])" not in sql
    )
    with patch("impactgraph_generator.sqlserver.sa.create_engine") as connect:
        bulk(cfg)
        assert connect.call_args.kwargs["fast_executemany"]
        assert (
            connect.return_value.begin.return_value.__enter__.return_value.exec_driver_sql.call_count
            == 34
        )
        cfg["database"]["authentication"]["type"] = "sql_server"
        with patch.dict("os.environ", DB_USERNAME="unit", DB_PASSWORD="fixture"):
            engine(cfg)
            assert connect.call_args.args[0].username == "unit"


def test_domains(cfg, tmp_path):
    from collections import Counter
    from impactgraph_generator.sqlserver import source_name

    names = {source_name(t) for t in SCHEMA}
    assert len(names) == 34
    assert Counter(n.split(".")[0] for n in names) == {
        "[crm]": 6,
        "[cdr]": 14,
        "[monitoring]": 7,
        "[inventory]": 6,
        "[audit]": 1,
    }
    ddl(cfg, tmp_path)
    scripts = list(tmp_path.glob("*.sql"))
    assert len(scripts) == 5
    sql = " ".join(p.read_text() for p in scripts)
    assert "CREATE VIEW" not in sql and "FOREIGN KEY" not in sql and "UNIQUE" not in sql
    assert sql.count("NOT NULL") == 34 and "dq_issues" not in sql
    assert all(f"CREATE TABLE {name} (" in sql for name in names)
    with patch("impactgraph_generator.sqlserver.sa.create_engine") as create:
        engine(cfg)
        assert create.call_args.args[0].database == "ImpactGraph_Source"


@pytest.mark.parametrize("fmt", ["csv", "parquet"])
def test_source_preserves_issues(cfg, tmp_path, fmt):
    from impactgraph_generator.sqlserver import source_name

    cfg["output"]["format"] = fmt
    generate(cfg)
    (tmp_path / "clean").rename(tmp_path / "offline")
    (tmp_path / ("dq_issues." + fmt)).rename(tmp_path / "offline" / "ledger")
    with patch("impactgraph_generator.sqlserver.sa.create_engine") as create:
        bulk(cfg)
        calls = (
            create.return_value.begin.return_value.__enter__.return_value.exec_driver_sql.call_args_list
        )
    assert len(calls) == 34
    for t in SCHEMA:
        rows = next(
            call.args[1]
            for call in calls
            if call.args[0].startswith("INSERT INTO " + source_name(t) + " ")
        )
        expected = [
            tuple(r.values())
            for batch in read(paths(cfg, t)[1], raw_schema(arrow(t)), 10000)
            for r in batch.to_pylist()
        ]
        assert rows == expected


def test_authentication_budget(cfg):
    cfg["scenarios"]["auth_failure_share"] = 0.5
    with pytest.raises(ValueError, match="successful authentication"):
        plan(cfg)
