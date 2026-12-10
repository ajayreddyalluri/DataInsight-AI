
from pyspark.sql import SparkSession
from delta import configure_spark_with_delta_pip
import os

# 1. Configure Spark with Delta Lake
builder = (
    SparkSession.builder
    .appName("DataInsightAI-Delta-Test")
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

# 2. Create Spark session
spark = configure_spark_with_delta_pip(builder).getOrCreate()

print("Spark session created successfully!")

# 3. Create sample air quality data
data = [
    (1, "Hyderabad", 45.5),
    (2, "Delhi", 120.3),
    (3, "Mumbai", 65.8),
    (4, "Chennai", 38.2),
    (5, "Bangalore", 52.4)
]

columns = ["id", "city", "pm25"]

df = spark.createDataFrame(data, columns)

print("\nOriginal Data:")
df.show()

# 4. Define Delta table location
delta_path = os.path.abspath("data/delta_test")

# 5. Write data into Delta Lake
df.write \
    .format("delta") \
    .mode("overwrite") \
    .save(delta_path)

print("Data written to Delta Lake successfully!")

# 6. Read data from Delta Lake
delta_df = (
    spark.read
    .format("delta")
    .load(delta_path)
)

print("\nData read from Delta Lake:")
delta_df.show()

# 7. Verify record count
total_records = delta_df.count()

print("Total records:", total_records)

# 8. Verify Delta transaction log
log_path = os.path.join(delta_path, "_delta_log")

if os.path.exists(log_path):
    print("Delta transaction log exists!")
else:
    print("Delta transaction log is missing!")

# 9. Stop Spark
spark.stop()

print("\nDELTA LAKE TEST COMPLETED!")
