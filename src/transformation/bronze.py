
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    current_timestamp,
    lit,
    to_date,
    to_timestamp
)
from pyspark.sql.types import (
    StructType,
    StructField,
    LongType,
    StringType,
    DoubleType
)

from delta import configure_spark_with_delta_pip


# 1. Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT / "data" / "raw"
    / "openaq_pm25_measurements.json"
)

OUTPUT_PATH = (
    PROJECT_ROOT / "data" / "delta"
    / "bronze" / "pm25_measurements"
)


# 2. Define the schema
schema = StructType([
    StructField("sensor_id", LongType(), True),
    StructField("location_id", LongType(), True),
    StructField("location_name", StringType(), True),
    StructField("parameter", StringType(), True),
    StructField("unit", StringType(), True),
    StructField("value", DoubleType(), True),
    StructField("datetime_from", StringType(), True),
    StructField("datetime_to", StringType(), True)
])


# 3. Create Spark session with Delta Lake
builder = (
    SparkSession.builder
    .appName("DataInsightAI-Bronze")
    .master("local[*]")
    .config(
        "spark.sql.extensions",
        "io.delta.sql.DeltaSparkSessionExtension"
    )
    .config(
        "spark.sql.catalog.spark_catalog",
        "org.apache.spark.sql.delta.catalog.DeltaCatalog"
    )
)

spark = configure_spark_with_delta_pip(builder).getOrCreate()

spark.sparkContext.setLogLevel("WARN")


try:
    # 4. Read raw JSON
    print("Reading raw OpenAQ measurements...")

    df = (
        spark.read
        .schema(schema)
        .option("multiLine", "true")
        .json(str(INPUT_FILE))
    )

    print("Raw record count:", df.count())

    # 5. Add ingestion metadata and date partition
    bronze_df = (
        df
        .withColumn(
            "measurement_timestamp",
            to_timestamp(
                col("datetime_from"),
                "yyyy-MM-dd'T'HH:mm:ssX"
            )
        )
        .withColumn(
            "measurement_date",
            to_date(col("measurement_timestamp"))
        )
        .withColumn("ingested_at", current_timestamp())
        .withColumn("source", lit("OpenAQ API"))
    )

    # 6. Save as Delta Lake Bronze table
    print("Writing Bronze Delta table...")

    (
        bronze_df.write
        .format("delta")
        .mode("overwrite")
        .partitionBy("measurement_date")
        .save(str(OUTPUT_PATH))
    )

    # 7. Verify saved data
    saved_df = spark.read.format("delta").load(str(OUTPUT_PATH))

    print("\nBRONZE LAYER COMPLETED!")
    print("Total records:", saved_df.count())

    print("\nBronze table schema:")
    saved_df.printSchema()

    print("\nSample Bronze records:")
    saved_df.show(5, truncate=False)

    print("\nDelta table saved at:", OUTPUT_PATH)

finally:
    spark.stop()
