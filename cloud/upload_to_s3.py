
"""Upload locally processed network traffic data to AWS S3."""

import sys
from pathlib import Path

import boto3

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.config import load_config, ROOT


def clear_s3_prefix(s3, bucket, prefix):
    """Delete existing objects under a specific S3 prefix."""
    paginator = s3.get_paginator("list_objects_v2")

    for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
        objects = [
            {"Key": obj["Key"]}
            for obj in page.get("Contents", [])
        ]

        if objects:
            s3.delete_objects(
                Bucket=bucket,
                Delete={"Objects": objects}
            )

    print(f"Cleared old S3 files: {prefix}")


def upload_dir(s3, bucket, local_dir, prefix):
    count = 0

    for path in local_dir.rglob("*"):
        if (
            path.is_file()
            and not path.name.startswith(".")
            and not path.name.endswith(".crc")
        ):
            key = f"{prefix}/{path.relative_to(local_dir).as_posix()}"
            s3.upload_file(str(path), bucket, key)
            count += 1
            print("Uploaded:", key)

    return count


def main():
    cfg = load_config()
    aws = cfg["aws"]

    s3 = boto3.client("s3", region_name=aws["region"])
    bucket = aws["s3_bucket"]
    prefix = aws["s3_prefix"].strip("/")

    processed = ROOT / cfg["paths"]["local_processed"]

    cleaned_dir = processed / "cleaned_parquet"
    aggregates_dir = processed / "aggregates"

    if not cleaned_dir.exists():
        raise FileNotFoundError(f"Missing folder: {cleaned_dir}")

    if not aggregates_dir.exists():
        raise FileNotFoundError(f"Missing folder: {aggregates_dir}")

    # Replace previous cleaned Parquet output.
    clear_s3_prefix(s3, bucket, f"{prefix}/cleaned/")

    n1 = upload_dir(
        s3, bucket, cleaned_dir, f"{prefix}/cleaned"
    )

    n2 = upload_dir(
        s3, bucket, aggregates_dir, f"{prefix}/aggregates"
    )

    print(f"\nUpload complete: {n1} cleaned files and {n2} aggregate files.")
    print(f"S3 location: s3://{bucket}/{prefix}/")


if __name__ == "__main__":
    main()
