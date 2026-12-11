#!/usr/bin/env bash

# End-to-End Network Traffic Analytics Pipeline
# Run from the project root: bash run_pipeline.sh

set -euo pipefail

echo "======================================"
echo " NETWORK TRAFFIC ANALYTICS PIPELINE"
echo "======================================"

echo ""
echo "== Step 1/5: Ingest raw data into HDFS =="
python ingestion/ingest_to_hdfs.py

echo ""
echo "== Step 2/5: Clean and transform with PySpark =="
spark-submit processing/clean_transform.py

echo ""
echo "== Step 3/5: Generate Spark aggregations =="
spark-submit processing/aggregate.py

echo ""
echo "== Step 4/5: Upload processed data to AWS S3 =="
python cloud/upload_to_s3.py

echo ""
echo "== Step 5/5: Refresh AWS RDS MySQL =="
python cloud/load_to_rds.py

echo ""
echo "======================================"
echo " PIPELINE COMPLETED SUCCESSFULLY"
echo "======================================"

echo ""
echo "To launch the dashboard separately, run:"
echo "streamlit run dashboard/app.py"
