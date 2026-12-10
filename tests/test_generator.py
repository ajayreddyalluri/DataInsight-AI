
import pytest

from rag.generator import generate_answer


def test_highest_average_station_answer():
    result = generate_answer(
        "Which monitoring station recorded the highest average PM2.5?"
    )

    assert isinstance(result, dict)
    assert "Punjabi Bagh" in result["answer"]
    assert "145.78" in result["answer"]
    assert result["confidence"] == 0.80

    assert result["sources"]
    assert all(
        source["type"] == "DuckDB SQL"
        for source in result["sources"]
    )


def test_highest_daily_average_answer():
    result = generate_answer(
        "Which station recorded the highest daily average PM2.5?"
    )

    assert "Punjabi Bagh" in result["answer"]
    assert "205.83" in result["answer"]
    assert "2026-12-02" in result["answer"]
    assert result["confidence"] == 0.80


def test_daily_trend_answer():
    result = generate_answer(
        "Show the daily PM2.5 trend across all monitoring stations."
    )

    assert isinstance(result["answer"], str)
    assert "2026-12-02" in result["answer"]
    assert "2026-12-09" in result["answer"]
    assert result["confidence"] == 0.80
    assert result["sources"]

    assert all(
        source["type"] == "DuckDB SQL"
        for source in result["sources"]
    )
