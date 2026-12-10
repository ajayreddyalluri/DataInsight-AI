
import json
from pathlib import Path

import duckdb


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parents[1]

GOLD_PATH = ROOT / "data" / "processed" / "gold_air_quality_clean"

OUTPUT_PATH = ROOT / "data" / "processed" / "rag_documents.jsonl"


# ==========================================
# 2. LOAD GOLD DATA
# ==========================================

def load_gold_data():

    parquet_pattern = (
        str(GOLD_PATH / "**" / "*.parquet")
        .replace("\\", "/")
    )

    connection = duckdb.connect()

    try:
        query = f"""
            SELECT
                location_id,
                location_name,
                measurement_date,
                avg_pm25,
                max_pm25,
                min_pm25,
                measurement_count
            FROM read_parquet(
                '{parquet_pattern}',
                hive_partitioning = true
            )
            ORDER BY measurement_date, location_name
        """

        return connection.execute(query).fetchdf()

    finally:
        connection.close()


# ==========================================
# 3. GENERATE DOCUMENTS
# ==========================================

def generate_documents(data):

    documents = []

    for _, row in data.iterrows():

        station = str(row["location_name"])
        location_id = int(row["location_id"])

        date = row["measurement_date"]

        if hasattr(date, "strftime"):
            date = date.strftime("%Y-%m-%d")
        else:
            date = str(date)

        average = float(row["avg_pm25"])
        maximum = float(row["max_pm25"])
        minimum = float(row["min_pm25"])
        count = int(row["measurement_count"])

        document_text = f"""
Air Quality Monitoring Report

Monitoring Station: {station}
Location ID: {location_id}
Measurement Date: {date}

Pollutant: PM2.5

Average PM2.5: {average:.2f}
Maximum PM2.5: {maximum:.2f}
Minimum PM2.5: {minimum:.2f}

Total Measurements: {count}

Analysis:
The monitoring station {station} recorded
an average PM2.5 concentration of {average:.2f}
on {date}.

The maximum recorded PM2.5 concentration
was {maximum:.2f}, while the minimum was
{minimum:.2f}.

These statistics summarize the measurements
collected for this station and date.
""".strip()

        document = {
            "id": f"station_{location_id}_{date}",

            "text": document_text,

            "metadata": {
                "location_id": location_id,
                "location_name": station,
                "measurement_date": date,
                "pollutant": "PM2.5",
                "avg_pm25": average,
                "max_pm25": maximum,
                "min_pm25": minimum,
                "measurement_count": count,
                "source": "OpenAQ Gold Parquet"
            }
        }

        documents.append(document)

    return documents


# ==========================================
# 4. VALIDATE DOCUMENTS
# ==========================================

def validate_documents(documents):

    print("\n========== DOCUMENT VALIDATION ==========")

    assert len(documents) > 0, "No documents generated!"

    document_ids = [
        document["id"] for document in documents
    ]

    assert len(document_ids) == len(set(document_ids)), (
        "Duplicate document IDs detected!"
    )

    for document in documents:

        assert document["id"], "Missing document ID"

        assert document["text"].strip(), (
            "Empty document text detected"
        )

        metadata = document["metadata"]

        required_fields = [
            "location_id",
            "location_name",
            "measurement_date",
            "pollutant",
            "avg_pm25",
            "max_pm25",
            "min_pm25",
            "measurement_count"
        ]

        for field in required_fields:
            assert field in metadata, (
                f"Missing metadata field: {field}"
            )

        assert metadata["avg_pm25"] >= 0
        assert metadata["max_pm25"] >= 0
        assert metadata["min_pm25"] >= 0

        assert metadata["measurement_count"] > 0

    print("PASS: Documents are not empty")
    print("PASS: Document IDs are unique")
    print("PASS: Required metadata exists")
    print("PASS: PM2.5 values are non-negative")
    print("PASS: Measurement counts are positive")

    print(f"\nTotal validated documents: {len(documents)}")


# ==========================================
# 5. SAVE JSONL DOCUMENTS
# ==========================================

def save_documents(documents):

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        for document in documents:

            file.write(
                json.dumps(
                    document,
                    ensure_ascii=False
                ) + "\n"
            )

    print("\n========== SAVE RESULTS ==========")

    print(f"Saved documents: {len(documents)}")
    print(f"Saved file: {OUTPUT_PATH}")


# ==========================================
# 6. MAIN
# ==========================================

def main():

    print("\n========== DATAINSIGHT AI ==========")
    print("RAG Document Preparation Started")

    if not GOLD_PATH.exists():
        raise FileNotFoundError(
            f"Gold data not found: {GOLD_PATH}"
        )

    data = load_gold_data()

    print(f"\nGold records loaded: {len(data)}")

    documents = generate_documents(data)

    validate_documents(documents)

    save_documents(documents)

    print("\n========== DOCUMENT PREVIEW ==========")

    print(documents[0]["text"])

    print("\nDOCUMENT PREPARATION SUCCESSFUL")


if __name__ == "__main__":
    main()
