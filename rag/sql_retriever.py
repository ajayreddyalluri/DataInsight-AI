
from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[1]
GOLD_PATH = PROJECT_ROOT / "data" / "processed" / "gold_air_quality_clean"
PARQUET_PATH = str(GOLD_PATH / "**" / "*.parquet")


def get_connection():
    if not GOLD_PATH.exists() or not list(GOLD_PATH.rglob("*.parquet")):
        raise FileNotFoundError(f"Gold data not found: {GOLD_PATH}")

    return duckdb.connect(database=":memory:")


def get_station_averages():
    with get_connection() as con:
        return con.execute("""
            SELECT
                location_id,
                location_name,
                SUM(avg_pm25 * measurement_count)
                    / SUM(measurement_count) AS weighted_avg_pm25,
                SUM(measurement_count) AS total_measurements
            FROM read_parquet(?, hive_partitioning = true)
            GROUP BY location_id, location_name
            ORDER BY weighted_avg_pm25 DESC
        """, [PARQUET_PATH]).fetchdf()


def get_highest_daily_average():
    with get_connection() as con:
        return con.execute("""
            SELECT
                location_name,
                measurement_date,
                avg_pm25,
                max_pm25,
                measurement_count
            FROM read_parquet(?, hive_partitioning = true)
            ORDER BY avg_pm25 DESC
            LIMIT 1
        """, [PARQUET_PATH]).fetchdf()


def get_daily_trend():
    with get_connection() as con:
        return con.execute("""
            SELECT
                measurement_date,
                SUM(avg_pm25 * measurement_count)
                    / SUM(measurement_count) AS avg_pm25,
                SUM(measurement_count) AS total_measurements
            FROM read_parquet(?, hive_partitioning = true)
            GROUP BY measurement_date
            ORDER BY measurement_date
        """, [PARQUET_PATH]).fetchdf()


def get_station_daily_summary(station_name, measurement_date):
    with get_connection() as con:
        return con.execute("""
            SELECT
                location_name,
                measurement_date,
                avg_pm25,
                max_pm25,
                measurement_count
            FROM read_parquet(?, hive_partitioning = true)
            WHERE LOWER(location_name) LIKE LOWER(?)
              AND CAST(measurement_date AS VARCHAR) = ?
            ORDER BY avg_pm25 DESC
        """, [
            PARQUET_PATH,
            f"%{station_name}%",
            measurement_date
        ]).fetchdf()
