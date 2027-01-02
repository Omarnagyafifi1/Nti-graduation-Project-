import argparse, logging
from pathlib import Path
from .config import load
from .pipeline import generate
from .validate import validate
from .sqlserver import ddl, bulk


def main(action):
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config/config.yaml")
    args = parser.parse_args()
    c = load(args.config)
    logs = Path(c["logging"]["directory"])
    logs.mkdir(exist_ok=True, parents=True)
    logging.basicConfig(
        level=c["logging"]["level"],
        format="%(asctime)s %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(logs / "generator.log")],
    )
    if action in ("generate_ddl", "run_all"):
        ddl(c)
    if action in ("generate_data", "run_all"):
        generate(c)
    if action in ("generate_data", "validate_data", "run_all"):
        validate(c)
        logging.info("Validation passed")
    if action == "load_sqlserver":
        bulk(c)
