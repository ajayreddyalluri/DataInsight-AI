
from pathlib import Path
import duckdb


# --------------------------------------------------
# 1. Project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

GOLD_PATH = PROJECT_ROOT / "data" / "processed" / "gold_air_quality_clean"


# --------------------------------------------------
# 2. Connect to DuckDB
# --------------------------------------------------

def main():

    con = duckdb.connect()

    try:
        parquet_files = list(GOLD_PATH.rglob("*.parquet"))

        if not parquet_files:
            raise FileNotFoundError(
                f"No Parquet files found in: {GOLD_PATH}"
            )

        parquet_glob = (
            str(GOLD_PATH / "**" / "*.parquet")
            .replace("\\", "/")
        )

        # Create a SQL view over Gold Parquet files.
        con.execute(f"""
            CREATE VIEW gold AS
            SELECT *
            FROM read_parquet(
                '{parquet_glob}',
                hive_partitioning = true
            )
        """)

        print("\n========== DATAINSIGHT AI ==========")
        print("DuckDB connected to Gold Parquet data.")

        # --------------------------------------------------
        # QUERY 1: Average PM2.5 by station
        # --------------------------------------------------

        print("\n1. AVERAGE PM2.5 BY STATION")

        query1 = """
            SELECT
                location_name,
                ROUND(
                    SUM(avg_pm25 * measurement_count)
                    / SUM(measurement_count),
                    2
                ) AS weighted_avg_pm25,
                SUM(measurement_count) AS total_measurements
            FROM gold
            GROUP BY location_name
            ORDER BY weighted_avg_pm25 DESC;
        """

        print(con.execute(query1).df().to_string(index=False))

        # --------------------------------------------------
        # QUERY 2: Highest daily average PM2.5
        # --------------------------------------------------

        print("\n2. TOP 10 HIGHEST DAILY PM2.5 AVERAGES")

        query2 = """
            SELECT
                location_name,
                measurement_date,
                avg_pm25,
                max_pm25
            FROM gold
            ORDER BY avg_pm25 DESC
            LIMIT 10;
        """

        print(con.execute(query2).df().to_string(index=False))

        # --------------------------------------------------
        # QUERY 3: Daily PM2.5 trend by station
        # --------------------------------------------------

        print("\n3. DAILY PM2.5 TREND")

        query3 = """
            SELECT
                measurement_date,
                location_name,
                ROUND(avg_pm25, 2) AS avg_pm25
            FROM gold
            ORDER BY measurement_date, location_name;
        """

        print(con.execute(query3).df().to_string(index=False))

        # --------------------------------------------------
        # QUERY 4: Highest daily maximum reading
        # --------------------------------------------------

        print("\n4. HIGHEST DAILY MAXIMUM PM2.5")

        query4 = """
            SELECT
                location_name,
                measurement_date,
                max_pm25,
                measurement_count
            FROM gold
            ORDER BY max_pm25 DESC
            LIMIT 1;
        """

        print(con.execute(query4).df().to_string(index=False))

        print("\n========== ANALYTICS COMPLETED ==========")

    finally:
        con.close()


if __name__ == "__main__":
    main()
