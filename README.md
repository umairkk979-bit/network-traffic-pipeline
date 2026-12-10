# End-to-End Network Traffic Big Data Analytics Pipeline
**Hadoop HDFS | PySpark | AWS S3 | AWS RDS MySQL | Streamlit**  
Team: Umair | Dataset: CIC-IDS2017

## Architecture
```
CIC-IDS2017 CSVs -> Python ingest -> HDFS (raw) -> PySpark clean/transform -> HDFS (Parquet)
                                                         |                        |
                                                   PySpark aggregate        AWS S3 (data lake)
                                                         |
                                                  AWS RDS MySQL -> SQL analysis -> Streamlit dashboard
```

## Setup
```bash
pip install -r requirements.txt
```
Requirements: Java 11/17, Hadoop (HDFS running: `start-dfs.sh`), Spark, AWS CLI configured (`aws configure`).

Dataset: download **CIC-IDS2017** (use the *TrafficLabelling* / GeneratedLabelledFlows CSVs, which include
the `Protocol` column) and place all CSVs in `data/raw/`.  
No dataset yet? Run `python scripts/generate_sample_data.py` to create test files.

Edit `config/config.yaml` (S3 bucket, RDS host). Pass secrets as env vars:
```bash
export RDS_HOST=your-db.xxxx.rds.amazonaws.com
export RDS_USER=admin
export RDS_PASSWORD=yourpassword
```

## Run
```bash
python ingestion/ingest_to_hdfs.py          # 1. raw CSVs -> HDFS
spark-submit processing/clean_transform.py  # 2. clean -> Parquet in HDFS
spark-submit processing/aggregate.py        # 3. aggregates -> HDFS + local CSV
python cloud/upload_to_s3.py                # 4. -> S3
python cloud/load_to_rds.py                 # 5. -> RDS MySQL
streamlit run dashboard/app.py              # 6. dashboard
```
Or all at once: `bash run_pipeline.sh`

Test without AWS: run steps 1-3, then in the dashboard choose **Local CSV (aggregates)**.  
Test without Hadoop: set the `hdfs_*` paths in config.yaml to `file:///...` and skip the `hdfs` commands.

## AWS setup
1. **S3**: create a bucket, put its name in `config.yaml`.
2. **RDS**: create a MySQL instance (free tier), set *Public access = Yes*, and in its security group allow
   inbound TCP 3306 from your IP. Use the endpoint as `RDS_HOST`.
3. **IAM**: user/credentials with S3 write access, set via `aws configure`.
4. Stop/delete RDS after the presentation to avoid charges.

## Data cleaning handled
- Leading/trailing spaces in column names, duplicate column names
- `Infinity` / `NaN` values in rate columns
- Non-UTF-8 characters in Web Attack labels
- Duplicate rows, repeated header rows
- Derived columns: `day`, `traffic_type` (Normal/Attack), `protocol_name`, `total_bytes`

## SQL analysis
See `sql/analysis_queries.sql` (normal vs attack, attack categories, protocols, daily trends, top ports).
# network-traffic-pipeline
