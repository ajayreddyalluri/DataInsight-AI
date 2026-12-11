
import re

from rag.sql_retriever import (
    get_station_averages,
    get_highest_daily_average,
    get_daily_trend,
    get_station_daily_summary,
)


def make_result(answer, records, query_type):
    return {
        "answer": answer,
        "sources": [
            {
                "type": "DuckDB SQL",
                "query_type": query_type,
                "records": records,
            }
        ],
        "confidence": 0.80,
    }


def generate_answer(question, retrieval_result=None):
    if not isinstance(question, str):
        raise TypeError("Question must be a string.")

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    q = question.lower()

    # 1. Highest measurement-weighted station average
    if (
        "highest average" in q
        or "highest pm2.5 average" in q
        or "most polluted station" in q
        or "which station" in q
        or "compare stations" in q
    ):
        df = get_station_averages()
        records = df.to_dict(orient="records")

        if df.empty:
            return make_result(
                "No station data is available.",
                [],
                "station_averages"
            )

        row = df.iloc[0]

        answer = (
            f"{row['location_name']} recorded the highest "
            f"measurement-weighted average PM2.5 at "
            f"{row['weighted_avg_pm25']:.2f} µg/m³, "
            f"based on {int(row['total_measurements'])} measurements."
        )

        return make_result(answer, records, "station_averages")

    # 2. Highest daily average
    if (
        "highest daily" in q
        or "maximum daily" in q
        or "worst day" in q
        or "highest daily pm2.5" in q
    ):
        df = get_highest_daily_average()
        records = df.to_dict(orient="records")

        if df.empty:
            return make_result(
                "No daily data is available.",
                [],
                "highest_daily_average"
            )

        row = df.iloc[0]

        answer = (
            f"{row['location_name']} recorded the highest daily "
            f"average PM2.5 of {row['avg_pm25']:.2f} µg/m³ "
            f"on {row['measurement_date']}. "
            f"The maximum recorded value was "
            f"{row['max_pm25']:.2f} µg/m³."
        )

        return make_result(answer, records, "highest_daily_average")

    # 3. Daily trend
    if any(term in q for term in [
        "trend",
        "over time",
        "day by day",
        "each day",
        "daily changes",
    ]):
        df = get_daily_trend()
        records = df.to_dict(orient="records")

        if df.empty:
            return make_result(
                "No daily trend data is available.",
                [],
                "daily_trend"
            )

        lines = [
            f"{row.measurement_date}: {row.avg_pm25:.2f} µg/m³"
            for row in df.itertuples()
        ]

        answer = (
            "The measurement-weighted daily PM2.5 averages are:\n"
            + "\n".join(lines)
        )

        return make_result(answer, records, "daily_trend")

    # 4. A particular station on a particular date
    date_match = re.search(r"\b\d{4}-\d{2}-\d{2}\b", q)

    if date_match:
        measurement_date = date_match.group(0)

        station_match = re.search(
            r"(?:for|at|in)\s+(.+?)\s+on\s+\d{4}-\d{2}-\d{2}",
            question,
            re.IGNORECASE
        )

        if station_match:
            station_name = station_match.group(1).strip()

            df = get_station_daily_summary(
                station_name,
                measurement_date
            )
            records = df.to_dict(orient="records")

            if df.empty:
                return make_result(
                    f"No observations found for {station_name} "
                    f"on {measurement_date}.",
                    [],
                    "station_daily_summary"
                )

            row = df.iloc[0]

            answer = (
                f"{row['location_name']} recorded an average "
                f"PM2.5 of {row['avg_pm25']:.2f} µg/m³ "
                f"on {measurement_date}, based on "
                f"{int(row['measurement_count'])} measurements. "
                f"The maximum recorded value was "
                f"{row['max_pm25']:.2f} µg/m³."
            )

            return make_result(
                answer,
                records,
                "station_daily_summary"
            )

    # 5. Unsupported question
    return {
        "answer": (
            "I can currently answer questions about station averages, "
            "the highest daily PM2.5 average, daily trends, and "
            "station observations for a specific date. "
            "Please try one of these question types."
        ),
        "sources": [],
        "confidence": 0.0,
    }


if __name__ == "__main__":
    questions = [
        "Which monitoring station recorded the highest average PM2.5?",
        "Which station recorded the highest daily average PM2.5?",
        "Show the daily PM2.5 trend.",
        "Summarize the PM2.5 observations for Anand Vihar on 2026-12-06.",
    ]

    for question in questions:
        print("\nQuestion:", question)
        try:
            result = generate_answer(question)
            print("Answer:", result["answer"])
        except Exception as error:
            print("Error:", error)
