
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    avg,
    count,
    max,
    min,
    round
)

from delta import configure_spark_with_delta_pip


# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SILVER_PATH = (
    PROJECT_ROOT
    / "data"
    / "delta"
    / "silver"
    / "pm25_measurements"
)

GOLD_DELTA_PATH = (
    PROJECT_ROOT
    / "data"
    / "delta"
    / "gold"
    / "daily_station_metrics"
)

GOLD_PARQUET_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "gold_air_quality"
)


# ==========================================
# 2. SPARK SESSION
# ==========================================

builder = (
    SparkSession.builder
    .appName("DataInsightAI-Gold")
    .master("local[*]")
    .config(
        "spark.sql.extensions",
        "io.delta.sql.DeltaSparkSessionExtension"
    )
    .config(
        "spark.sql.catalog.spark_catalog",
        "org.apache.spark.sql.delta.catalog.DeltaCatalog"
    )
    .config(
        "spark.sql.session.timeZone",
        "UTC"
    )
)

spark = configure_spark_with_delta_pip(
    builder
).getOrCreate()

spark.sparkContext.setLogLevel("WARN")


# ==========================================
# 3. GOLD TRANSFORMATION
# ==========================================

try:

    print("\n========== GOLD TRANSFORMATION ==========")

    # Read Silver data
    print("\nReading Silver Delta table...")

    silver_df = (
        spark.read
        .format("delta")
        .load(str(SILVER_PATH))
    )

    silver_count = silver_df.count()

    print("Silver records:", silver_count)

    if silver_count == 0:
        raise ValueError("Silver table is empty.")

    # Check required columns
    required_columns = {
        "location_id",
        "location_name",
        "measurement_date",
        "value"
    }

    missing_columns = (
        required_columns - set(silver_df.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    # Group by station and measurement date
    print("\nCalculating daily station metrics...")

    gold_df = (
        silver_df
        .groupBy(
            "location_id",
            "location_name",
            "measurement_date"
        )
        .agg(
            round(avg("value"), 2).alias("avg_pm25"),
            round(max("value"), 2).alias("max_pm25"),
            round(min("value"), 2).alias("min_pm25"),
            count("value").alias("measurement_count")
        )
    )

    gold_count = gold_df.count()

    print("Gold records:", gold_count)

    if gold_count == 0:
        raise ValueError("Gold aggregation is empty.")

    # ======================================
    # 4. SAVE GOLD DELTA
    # ======================================

    print("\nSaving Gold Delta table...")

    (
        gold_df.write
        .format("delta")
        .mode("overwrite")
        .partitionBy("measurement_date")
        .save(str(GOLD_DELTA_PATH))
    )

    # ======================================
    # 5. SAVE GOLD PARQUET
    # ======================================

    print("\nSaving Gold Parquet dataset...")

    (
        gold_df.write
        .mode("overwrite")
        .partitionBy("measurement_date")
        .parquet(str(GOLD_PARQUET_PATH))
    )

    # ======================================
    # 6. VERIFY GOLD OUTPUT
    # ======================================

    result_df = (
        spark.read
        .format("delta")
        .load(str(GOLD_DELTA_PATH))
    )

    result_count = result_df.count()

    if result_count != gold_count:
        raise RuntimeError(
            "Gold record count verification failed."
        )

    print("\n========== GOLD RESULTS ==========")

    print("Silver records:", silver_count)
    print("Gold records:", result_count)

    print("\nGold schema:")
    result_df.printSchema()

    print("\nGold data preview:")

    result_df.orderBy(
        "measurement_date",
        "location_name"
    ).show(20, truncate=False)

    print("\nDelta output:", GOLD_DELTA_PATH)
    print("Parquet output:", GOLD_PARQUET_PATH)

    print("\nGOLD TRANSFORMATION SUCCESSFUL!")

finally:

    spark.stop()
