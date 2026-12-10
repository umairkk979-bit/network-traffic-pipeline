"""Step 5: Load aggregated CSV tables into AWS RDS MySQL."""
import sys
from pathlib import Path
from urllib.parse import quote_plus

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from sqlalchemy import create_engine, text
from common.config import load_config, ROOT

TABLES = ["label_summary", "protocol_summary", "daily_summary", "daily_label_summary", "top_ports"]


def main():
    cfg = load_config()
    r = cfg["rds"]
    # connect without a DB first so we can create it
    base = f"mysql+pymysql://{r['user']}:{quote_plus(r['password'])}@{r['host']}:{r['port']}"
    with create_engine(base).begin() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {r['database']}"))
    engine = create_engine(f"{base}/{r['database']}")

    schema = (ROOT / "sql" / "schema.sql").read_text()
    with engine.begin() as conn:
        for stmt in [s.strip() for s in schema.split(";") if s.strip()]:
            conn.execute(text(stmt))

    agg_dir = ROOT / cfg["paths"]["local_processed"] / "aggregates"
    for t in TABLES:
        df = pd.read_csv(agg_dir / f"{t}.csv")
        df.to_sql(t, engine, if_exists="append", index=False)
        print(f"Loaded {len(df)} rows into {t}")


if __name__ == "__main__":
    main()
