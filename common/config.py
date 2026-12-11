
import os
from pathlib import Path
import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def load_config():
    load_dotenv(ROOT / ".env")

    with open(ROOT / "config" / "config.yaml") as f:
        cfg = yaml.safe_load(f)

    rds = cfg["rds"]

    rds["host"] = os.getenv("DB_HOST", rds["host"])
    rds["port"] = int(os.getenv("DB_PORT", rds["port"]))
    rds["user"] = os.getenv("DB_USER", rds["user"])
    rds["password"] = os.getenv("DB_PASSWORD", rds["password"])
    rds["database"] = os.getenv("DB_NAME", rds["database"])

    return cfg
