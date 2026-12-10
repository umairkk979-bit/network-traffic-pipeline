"""Generate small CIC-IDS2017-style CSVs (same quirks as the real data) for testing the pipeline.
Run:  python scripts/generate_sample_data.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.config import load_config, ROOT

rng = np.random.default_rng(42)
DASH = "\u2013"  # en dash, the character that breaks UTF-8 in the real files
PLAN = {
    "Monday-WorkingHours.pcap_ISCX.csv": ["BENIGN"],
    "Tuesday-WorkingHours.pcap_ISCX.csv": ["BENIGN", "FTP-Patator", "SSH-Patator"],
    "Wednesday-workingHours.pcap_ISCX.csv": ["BENIGN", "DoS Hulk", "DoS GoldenEye", "DoS slowloris", "Heartbleed"],
    "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv":
        ["BENIGN", f"Web Attack {DASH} Brute Force", f"Web Attack {DASH} XSS", "Infiltration"],
    "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv": ["BENIGN", "DDoS", "PortScan", "Bot"],
}
WEIGHTS = {"BENIGN": 0.8}
PORTS = {"FTP-Patator": 21, "SSH-Patator": 22, "DDoS": 80, "PortScan": 445, "BENIGN": None}


def make(labels, n=20000):
    p = [0.8 if l == "BENIGN" else 0.2 / max(len(labels) - 1, 1) for l in labels]
    p = np.array(p) / sum(p)
    lab = rng.choice(labels, n, p=p)
    port = np.array([PORTS.get(l) or rng.choice([80, 443, 53, 8080, 22]) for l in lab])
    df = pd.DataFrame({
        " Destination Port": port,
        " Protocol": rng.choice([6, 17, 1], n, p=[0.7, 0.28, 0.02]),
        " Flow Duration": rng.integers(1, 10_000_000, n),
        " Total Fwd Packets": rng.integers(1, 200, n),
        " Total Backward Packets": rng.integers(0, 200, n),
        "Total Length of Fwd Packets": rng.integers(0, 50000, n),
        " Total Length of Bwd Packets": rng.integers(0, 100000, n),
        " Flow Bytes/s": rng.random(n) * 1e6,
        " Flow Packets/s": rng.random(n) * 1e4,
        " Label": lab,
    })
    bad = rng.choice(n, 100, replace=False)
    df[" Flow Bytes/s"] = df[" Flow Bytes/s"].astype(object)
    df.loc[bad[:50], " Flow Bytes/s"] = "Infinity"
    df.loc[bad[50:], " Flow Packets/s"] = np.nan
    return df


def main():
    out = ROOT / load_config()["paths"]["local_raw"]
    out.mkdir(parents=True, exist_ok=True)
    for name, labels in PLAN.items():
        make(labels).to_csv(out / name, index=False, encoding="cp1252")
        print("created", out / name)


if __name__ == "__main__":
    main()
