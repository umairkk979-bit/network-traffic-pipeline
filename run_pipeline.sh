#!/usr/bin/env bash
# Run the whole pipeline from the project root.  Usage: bash run_pipeline.sh
set -e
echo "== 1/6 Ingest to HDFS ==";      python ingestion/ingest_to_hdfs.py
echo "== 2/6 Clean & transform ==";   spark-submit processing/clean_transform.py
echo "== 3/6 Aggregate ==";           spark-submit processing/aggregate.py
echo "== 4/6 Upload to S3 ==";        python cloud/upload_to_s3.py
echo "== 5/6 Load to RDS MySQL ==";   python cloud/load_to_rds.py
echo "== 6/6 Dashboard ==";           streamlit run dashboard/app.py
