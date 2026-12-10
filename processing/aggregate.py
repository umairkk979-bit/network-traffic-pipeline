"""Step 3: Build aggregated analytics tables with PySpark.

Run:  spark-submit processing/aggregate.py
Output: Parquet in HDFS + small CSV files in data/processed/aggregates (used by RDS loader & dashboard)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pyspark.sql import SparkSession, functions as F
from common.config import load_config, ROOT

DAY_ORDER = {"Monday": 1, "Tuesday": 2, "Wednesday": 3, "Thursday": 4, "Friday": 5}


def main():
    cfg = load_config()
    spark = SparkSession.builder.appName("CICIDS2017-Aggregate").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    df = spark.read.parquet(cfg["paths"]["hdfs_clean"]).cache()

    label_summary = df.groupBy("label", "traffic_type").agg(
        F.count("*").alias("flows"),
        F.sum("total_fwd_packets").alias("total_fwd_packets"),
        F.sum("total_backward_packets").alias("total_bwd_packets"),
        F.round(F.avg("flow_duration"), 2).alias("avg_flow_duration"),
        F.round(F.avg("flow_bytes_per_s"), 2).alias("avg_bytes_per_s"),
        F.round(F.avg("flow_packets_per_s"), 2).alias("avg_packets_per_s"),
    ).orderBy(F.desc("flows"))

    protocol_summary = df.groupBy("protocol_name", "traffic_type").agg(
        F.count("*").alias("flows")
    ).orderBy(F.desc("flows"))

    day_order = F.create_map(*[x for k, v in DAY_ORDER.items() for x in (F.lit(k), F.lit(v))])
    daily_summary = df.groupBy("day", "traffic_type").agg(
        F.count("*").alias("flows"),
        F.sum("total_bytes").alias("total_bytes"),
    ).withColumn("day_order", day_order[F.col("day")]).orderBy("day_order", "traffic_type")

    daily_label_summary = df.groupBy("day", "label").agg(F.count("*").alias("flows")) \
        .withColumn("day_order", day_order[F.col("day")]).orderBy("day_order", F.desc("flows"))

    top_ports = df.withColumn("destination_port", F.col("destination_port").cast("int")) \
        .groupBy("destination_port", "traffic_type").agg(F.count("*").alias("flows")) \
        .orderBy(F.desc("flows")).limit(100)

    tables = {
        "label_summary": label_summary,
        "protocol_summary": protocol_summary,
        "daily_summary": daily_summary,
        "daily_label_summary": daily_label_summary,
        "top_ports": top_ports,
    }

    local_dir = ROOT / cfg["paths"]["local_processed"] / "aggregates"
    local_dir.mkdir(parents=True, exist_ok=True)
    for name, sdf in tables.items():
        sdf.write.mode("overwrite").parquet(f"{cfg['paths']['hdfs_agg']}/{name}")
        sdf.toPandas().to_csv(local_dir / f"{name}.csv", index=False)  # tiny tables
        print(f"Saved {name}")
    spark.stop()


if __name__ == "__main__":
    main()
