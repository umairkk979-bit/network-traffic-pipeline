import os
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]


def load_config():
    with open(ROOT / "config" / "config.yaml") as f:
        cfg = yaml.safe_load(f)
    rds = cfg["rds"]
    rds["host"] = os.getenv("RDS_HOST", rds["host"])
    rds["user"] = os.getenv("RDS_USER", rds["user"])
    rds["password"] = os.getenv("RDS_PASSWORD", rds["password"])
    rds["database"] = os.getenv("RDS_DB", rds["database"])
    return cfg
