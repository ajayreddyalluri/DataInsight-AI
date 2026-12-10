
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    trim,
    lower,
    to_timestamp,
    to_date
)
from delta import configure_spark_with_delta_pip


# 1. Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

BRONZE_PATH = (
    PROJECT_ROOT / "data" / "delta"
    / "bronze" / "pm25_measurements"
)

SILVER_PATH = (
    PROJECT_ROOT / "data" / "delta"
    / "silver" / "pm25_measurements"
)


# 2. Create Spark session
builder = (
    SparkSession.builder
    .appName("DataInsightAI-Silver")
    .master("local[*]")
    .config(
        "spark.sql.extensions",
        "io.delta.sql.DeltaSparkSessionExtension"
    )
    .config(
        "spark.sql.catalog.spark_catalog",
        "org.apache.spark.sql.delta.catalog.DeltaCatalog"
    )
    .config("spark.sql.session.timeZone", "UTC")
)

spark = configure_spark_with_delta_pip(builder).getOrCreate()

spark.sparkContext.setLogLevel("WARN")


try:
    # 3. Read Bronze data
    print("Reading Bronze Delta table...")

    bronze_df = (
        spark.read
        .format("delta")
        .load(str(BRONZE_PATH))
    )

    print("Bronze records:", bronze_df.count())

    # 4. Standardize columns
    silver_df = (
        bronze_df
        .withColumn(
            "location_name",
            trim(col("location_name"))
        )
        .withColumn(
            "parameter",
            lower(trim(col("parameter")))
        )
        .withColumn(
            "unit",
            trim(col("unit"))
        )
        .withColumn(
            "measurement_timestamp",
            to_timestamp(col("datetime_from"))
        )
        .withColumn(
            "measurement_date",
            to_date(col("measurement_timestamp"))
        )
    )

    # 5. Remove invalid records
    silver_df = silver_df.filter(
        col("sensor_id").isNotNull()
        & col("location_id").isNotNull()
        & col("location_name").isNotNull()
        & col("value").isNotNull()
        & col("measurement_timestamp").isNotNull()
        & (col("value") >= 0)
        & (col("parameter") == "pm25")
    )

    # 6. Remove duplicate measurements
    silver_df = silver_df.dropDuplicates([
        "sensor_id",
        "datetime_from",
        "datetime_to"
    ])

    # 7. Write Silver Delta table
    print("Writing Silver Delta table...")

    (
        silver_df.write
        .format("delta")
        .mode("overwrite")
        .partitionBy("measurement_date")
        .save(str(SILVER_PATH))
    )

    # 8. Verify output
    result_df = (
        spark.read
        .format("delta")
        .load(str(SILVER_PATH))
    )

    print("\nSILVER LAYER COMPLETED!")
    print("Bronze records:", bronze_df.count())
    print("Silver records:", result_df.count())

    print("\nSilver sample:")
    result_df.show(5, truncate=False)

    print("\nSilver table saved at:", SILVER_PATH)

finally:
    spark.stop()
