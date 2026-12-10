
import json
from pathlib import Path
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parents[2]

file_path = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "openaq_pm25_measurements.json"
)

with open(file_path, "r", encoding="utf-8") as file:
    records = json.load(file)

print("TOTAL RECORDS:", len(records))

if not records:
    raise ValueError("No measurement records found!")

# 1. Inspect columns
print("\nAVAILABLE COLUMNS:")
print(list(records[0].keys()))

# 2. Display sample records
print("\nFIRST 3 RECORDS:")

for record in records[:3]:
    print(record)

# 3. Count records by monitoring station
print("\nRECORDS BY CITY / STATION:")

station_counts = Counter(
    record.get("location_name")
    for record in records
)

for station, count in station_counts.items():
    print(station, ":", count)

# 4. Check missing values
print("\nMISSING VALUES:")

columns = records[0].keys()

for column in columns:
    missing = sum(
        record.get(column) is None
        for record in records
    )

    print(column, ":", missing)

# 5. Inspect PM2.5 value range
values = [
    record["value"]
    for record in records
    if isinstance(record.get("value"), (int, float))
]

print("\nPM2.5 STATISTICS:")

if values:
    print("Minimum:", min(values))
    print("Maximum:", max(values))
    print("Average:", sum(values) / len(values))

print("\nDATA INSPECTION COMPLETED!")
