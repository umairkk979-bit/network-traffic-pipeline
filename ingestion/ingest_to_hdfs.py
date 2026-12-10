"""Step 1: Ingest raw CIC-IDS2017 CSV files from data/raw into HDFS."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.config import load_config, ROOT


def run(cmd):
    print(">>", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main():
    cfg = load_config()
    raw_dir = ROOT / cfg["paths"]["local_raw"]
    csv_files = sorted(raw_dir.glob("*.csv"))
    if not csv_files:
        sys.exit(f"No CSV files found in {raw_dir}. Put the CIC-IDS2017 CSVs there first.")

    dest = cfg["paths"]["hdfs_raw"]
    print(f"Found {len(csv_files)} files. Uploading to {dest}")
    run(["hdfs", "dfs", "-mkdir", "-p", dest])
    for f in csv_files:
        run(["hdfs", "dfs", "-put", "-f", str(f), dest])
    run(["hdfs", "dfs", "-ls", "-h", dest])
    print("Ingestion complete.")


if __name__ == "__main__":
    main()
