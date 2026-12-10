
import pytest

from rag.sql_retriever import (
    get_station_averages,
    get_highest_daily_average,
    get_daily_trend,
)


def test_station_averages():
    df = get_station_averages()

    assert not df.empty
    assert len(df) == 3

    assert {
        "location_id",
        "location_name",
        "weighted_avg_pm25",
        "total_measurements",
    }.issubset(df.columns)

    # Results must be sorted from highest to lowest.
    assert df["weighted_avg_pm25"].is_monotonic_decreasing

    # Verify the highest station for the current dataset.
    assert df.iloc[0]["location_name"] == "Punjabi Bagh, Delhi - DPCC"
    assert df.iloc[0]["weighted_avg_pm25"] == pytest.approx(
        145.78246, abs=0.01
    )


def test_highest_daily_average():
    df = get_highest_daily_average()

    assert len(df) == 1

    row = df.iloc[0]

    assert row["location_name"] == "Punjabi Bagh, Delhi - DPCC"
    assert row["avg_pm25"] == pytest.approx(205.83, abs=0.01)
    assert row["measurement_count"] == 16


def test_daily_trend():
    df = get_daily_trend()

    assert not df.empty
    assert len(df) == 8

    assert {
        "measurement_date",
        "avg_pm25",
        "total_measurements",
    }.issubset(df.columns)

    # Dates must be in ascending order.
    assert df["measurement_date"].is_monotonic_increasing

    # Verify the first and last daily averages.
    assert df.iloc[0]["avg_pm25"] == pytest.approx(
        178.2458, abs=0.01
    )
    assert df.iloc[-1]["avg_pm25"] == pytest.approx(
        102.8767, abs=0.01
    )


def test_daily_trend_values_are_valid():
    df = get_daily_trend()

    assert (df["avg_pm25"] >= 0).all()
    assert (df["total_measurements"] > 0).all()
