
import duckdb

# Connect to DuckDB
con = duckdb.connect()

# Read Gold Parquet files
query = """
SELECT *
FROM read_parquet(
    'data/processed/gold_air_quality/**/*.parquet',
    hive_partitioning = true
)
LIMIT 5;
"""

# Execute SQL query
result = con.execute(query).df()

# Display results
print("\n========== GOLD DATA ==========\n")
print(result.to_string(index=False))

# Display number of columns
print("\nColumns:")
print(result.columns.tolist())

con.close()
