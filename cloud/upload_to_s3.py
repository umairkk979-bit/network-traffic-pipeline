"""Step 4: Copy processed (clean) data from HDFS to AWS S3."""
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import boto3
from common.config import load_config, ROOT


def upload_dir(s3, bucket, local_dir: Path, prefix: str):
    count = 0
    for p in local_dir.rglob("*"):
        if p.is_file() and not p.name.startswith(".") and not p.name.endswith(".crc"):
            key = f"{prefix}/{p.relative_to(local_dir).as_posix()}"
            s3.upload_file(str(p), bucket, key)
            count += 1
            print("uploaded", key)
    return count


def main():
    cfg = load_config()
    aws = cfg["aws"]
    local_clean = ROOT / cfg["paths"]["local_processed"] / "cleaned"
    if local_clean.exists():
        shutil.rmtree(local_clean)
    subprocess.run(["hdfs", "dfs", "-get", cfg["paths"]["hdfs_clean"], str(local_clean)], check=True)

    s3 = boto3.client("s3", region_name=aws["region"])  # uses `aws configure` credentials
    n1 = upload_dir(s3, aws["s3_bucket"], local_clean, f"{aws['s3_prefix']}/cleaned")
    agg_dir = ROOT / cfg["paths"]["local_processed"] / "aggregates"
    n2 = upload_dir(s3, aws["s3_bucket"], agg_dir, f"{aws['s3_prefix']}/aggregates")
    print(f"Done. {n1} cleaned files + {n2} aggregate files uploaded to s3://{aws['s3_bucket']}")


if __name__ == "__main__":
    main()
