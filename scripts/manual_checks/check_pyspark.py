
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("DataInsightAI")
    .master("local[*]")
    .getOrCreate()
)

data = [
    (1, "Hyderabad", 45.5),
    (2, "Delhi", 120.3),
    (3, "Mumbai", 65.8),
]

columns = ["id", "city", "pm25"]

df = spark.createDataFrame(data, columns)

df.show()

print("Total records:", df.count())

spark.stop()
