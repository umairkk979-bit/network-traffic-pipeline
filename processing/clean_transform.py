"""Step 2: Clean and transform raw CIC-IDS2017 data with PySpark.

Run:  spark-submit processing/clean_transform.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pyspark.sql import SparkSession, functions as F
from common.config import load_config

STRING_COLS = ["source_file", "label"]
NUMERIC_COLS = [
    "destination_port", "protocol", "flow_duration",
    "total_fwd_packets", "total_backward_packets",
    "total_length_of_fwd_packets", "total_length_of_bwd_packets",
    "flow_bytes_per_s", "flow_packets_per_s",
    "fwd_packet_length_mean", "bwd_packet_length_mean", "average_packet_size",
]


def normalize(name: str) -> str:
    """' Flow Bytes/s ' -> 'flow_bytes_per_s'"""
    n = name.strip().lower().replace("/s", "_per_s")
    return re.sub(r"[^a-z0-9]+", "_", n).strip("_")


def main():
    cfg = load_config()
    spark = SparkSession.builder.appName("CICIDS2017-Clean").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    # Some CIC-IDS2017 files are not UTF-8 (broken characters in Web Attack labels)
    df = (
        spark.read.option("header", True)
        .option("encoding", "ISO-8859-1")
        .csv(cfg["paths"]["hdfs_raw"] + "/*.csv")
        .withColumn("source_file", F.input_file_name())
    )
    print("Raw rows:", df.count())

    # 1. Trim / normalize column names (and de-duplicate repeated names)
    seen, new_cols = {}, []
    for c in df.columns:
        n = normalize(c)
        if n in seen:
            seen[n] += 1
            n = f"{n}_{seen[n]}"
        else:
            seen[n] = 0
        new_cols.append(n)
    df = df.toDF(*new_cols)

    # 2. Keep only the columns we need
    numeric = [c for c in NUMERIC_COLS if c in df.columns]
    df = df.select(*STRING_COLS, *numeric)

    # 3. Cast to numeric, turn Infinity / NaN into null, then fill with 0
    inf, ninf = float("inf"), float("-inf")
    for c in numeric:
        col = F.col(c).cast("double")
        df = df.withColumn(c, F.when(F.isnan(col) | col.isin(inf, ninf), None).otherwise(col))
    df = df.na.fill(0, subset=numeric)

    # 4. Clean labels (repair broken characters) and drop bad rows / repeated header rows
    df = df.withColumn("label", F.trim(F.regexp_replace("label", r"[^\x20-\x7E]+", "-")))
    df = df.filter(F.col("label").isNotNull() & (F.col("label") != "") & (F.col("label") != "Label"))

    # 5. Remove duplicates
    df = df.dropDuplicates()

    # 6. Feature engineering
    df = df.withColumn(
        "day", F.regexp_extract("source_file", r"(Monday|Tuesday|Wednesday|Thursday|Friday)", 1)
    ).withColumn(
        "traffic_type", F.when(F.col("label") == "BENIGN", "Normal").otherwise("Attack")
    )
    if "protocol" in df.columns:
        df = df.withColumn(
            "protocol_name",
            F.when(F.col("protocol") == 6, "TCP")
            .when(F.col("protocol") == 17, "UDP")
            .when(F.col("protocol") == 1, "ICMP")
            .otherwise("Other"),
        )
    else:  # MachineLearningCVE version of the dataset has no Protocol column
        df = df.withColumn("protocol_name", F.lit("Unknown"))
    if "total_length_of_fwd_packets" in df.columns:
        df = df.withColumn(
            "total_bytes",
            F.col("total_length_of_fwd_packets") + F.col("total_length_of_bwd_packets"),
        )
    df = df.drop("source_file")

    out = cfg["paths"]["hdfs_clean"]
    df.write.mode("overwrite").partitionBy("day").parquet(out)
    print("Clean rows:", df.count())
    print("Written to", out)
    df.groupBy("traffic_type").count().show()
    spark.stop()


if __name__ == "__main__":
    main()
