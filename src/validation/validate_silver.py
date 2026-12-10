
import os
import sys
from pathlib import Path

import great_expectations as gx
from great_expectations import expectations as gxe

from pyspark.sql import SparkSession
from delta import configure_spark_with_delta_pip


# --------------------------------------------------
# 1. Project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SILVER_PATH = (
    PROJECT_ROOT
    / "data"
    / "delta"
    / "silver"
    / "pm25_measurements"
)


# --------------------------------------------------
# 2. Configure Spark temporary directory
# --------------------------------------------------

SPARK_TEMP = Path("C:/spark-temp")
SPARK_TEMP.mkdir(parents=True, exist_ok=True)

os.environ.setdefault("SPARK_LOCAL_DIRS", str(SPARK_TEMP))


# --------------------------------------------------
# 3. Create Spark session with Delta support
# --------------------------------------------------

builder = (
    SparkSession.builder
    .appName("DataInsightAI-Silver-Validation")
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


def main():

    try:
        print("\n========== SILVER DATA VALIDATION ==========\n")

        # --------------------------------------------------
        # 4. Read Silver Delta table
        # --------------------------------------------------

        if not SILVER_PATH.exists():
            raise FileNotFoundError(
                f"Silver Delta table not found: {SILVER_PATH}"
            )

        silver_df = (
            spark.read
            .format("delta")
            .load(str(SILVER_PATH))
        )

        row_count = silver_df.count()

        print(f"Silver records: {row_count}")
        print(f"Silver columns: {silver_df.columns}")

        if row_count == 0:
            raise ValueError("Silver table is empty.")

        # --------------------------------------------------
        # 5. Create Great Expectations context
        # --------------------------------------------------

        context = gx.get_context(mode="ephemeral")

        data_source = context.data_sources.add_spark(
            name="silver_spark_source"
        )

        data_asset = data_source.add_dataframe_asset(
            name="silver_pm25_asset"
        )

        batch_definition = (
            data_asset.add_batch_definition_whole_dataframe(
                "silver_batch"
            )
        )

        batch = batch_definition.get_batch(
            batch_parameters={"dataframe": silver_df}
        )

        # --------------------------------------------------
        # 6. Define the expectation suite
        # --------------------------------------------------

        suite = gx.ExpectationSuite(
            name="silver_pm25_validation_suite"
        )

        # Check 1: Required columns must not contain nulls.
        required_non_null_columns = [
            "sensor_id",
            "location_id",
            "location_name",
            "value",
            "measurement_timestamp",
            "measurement_date",
        ]

        for column in required_non_null_columns:
            suite.add_expectation(
                gxe.ExpectColumnValuesToNotBeNull(
                    column=column
                )
            )

        # Check 2: PM2.5 measurements cannot be negative.
        suite.add_expectation(
            gxe.ExpectColumnValuesToBeBetween(
                column="value",
                min_value=0
            )
        )

        # Check 3: Required Silver schema must be present.
        expected_columns = [
            "sensor_id",
            "location_id",
            "location_name",
            "parameter",
            "unit",
            "value",
            "datetime_from",
            "datetime_to",
            "measurement_timestamp",
            "measurement_date",
            "ingested_at",
            "source",
        ]

        suite.add_expectation(
            gxe.ExpectTableColumnsToMatchSet(
                column_set=expected_columns,
                exact_match=False
            )
        )

        # --------------------------------------------------
        # 7. Validate Silver data
        # --------------------------------------------------

        print("\nRunning Great Expectations checks...\n")

        validation_result = batch.validate(suite)

        # --------------------------------------------------
        # 8. Display individual results
        # --------------------------------------------------

        passed = 0
        failed = 0

        for index, check in enumerate(
            validation_result.results,
            start=1
        ):
            if check.success:
                passed += 1
                status = "PASS"
            else:
                failed += 1
                status = "FAIL"

            print(f"Check {index}: {status}")
            print(f"Details: {check.expectation_config}")
            print("-" * 60)

        # --------------------------------------------------
        # 9. Final summary
        # --------------------------------------------------

        print("\n========== VALIDATION SUMMARY ==========")
        print(f"Total checks: {passed + failed}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")

        if validation_result.success:
            print("\nSUCCESS: Silver data passed validation.")
        else:
            print("\nWARNING: Some Silver data checks failed.")

        print("\nSilver data validation completed.")

        if not validation_result.success:
            sys.exit(1)

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
