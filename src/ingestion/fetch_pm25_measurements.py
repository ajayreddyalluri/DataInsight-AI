
import os
import json
import requests

from pathlib import Path
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

# 1. Project configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("OPENAQ_API_KEY")

if not API_KEY:
    raise ValueError("OpenAQ API key is missing!")

HEADERS = {
    "X-API-Key": API_KEY
}

BASE_URL = "https://api.openaq.org/v3"

# Start with 10 sensors to test the pipeline.
MAX_SENSORS = 10
DAYS_BACK = 7

# 2. Load previously downloaded locations
locations_file = (
    PROJECT_ROOT / "data" / "raw" / "openaq_locations.json"
)

with open(locations_file, "r", encoding="utf-8") as file:
    location_data = json.load(file)

# 3. Extract unique PM2.5 sensors
sensors = []
seen_sensor_ids = set()

for location in location_data.get("results", []):

    for sensor in location.get("sensors", []):

        parameter = sensor.get("parameter", {})

        if parameter.get("id") == 2:

            sensor_id = sensor.get("id")

            if sensor_id not in seen_sensor_ids:
                seen_sensor_ids.add(sensor_id)

                sensors.append({
                    "sensor_id": sensor_id,
                    "location_id": location.get("id"),
                    "location_name": location.get("name"),
                    "parameter": parameter.get("name"),
                    "unit": parameter.get("units")
                })

print("Unique PM2.5 sensors found:", len(sensors))

# 4. Select a small batch for the first test
selected_sensors = sensors[:MAX_SENSORS]

# 5. Define the date range in UTC
datetime_to = datetime.now(timezone.utc)
datetime_from = datetime_to - timedelta(days=DAYS_BACK)

params = {
    "datetime_from": datetime_from.isoformat(),
    "datetime_to": datetime_to.isoformat(),
    "limit": 1000,
    "page": 1
}

all_measurements = []

# 6. Fetch hourly measurements
for sensor in selected_sensors:

    sensor_id = sensor["sensor_id"]

    url = f"{BASE_URL}/sensors/{sensor_id}/hours"

    print(
        f"\nFetching sensor {sensor_id}: "
        f"{sensor['location_name']}"
    )

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        result = response.json()

        measurements = result.get("results", [])

        print("Measurements received:", len(measurements))

        # Attach sensor and location information
        for measurement in measurements:

            record = {
                **sensor,
                "value": measurement.get("value"),
                "datetime_from": measurement.get(
                    "period", {}
                ).get("datetimeFrom", {}).get("utc"),
                "datetime_to": measurement.get(
                    "period", {}
                ).get("datetimeTo", {}).get("utc")
            }

            all_measurements.append(record)

    except requests.exceptions.RequestException as error:
        print(f"Error fetching sensor {sensor_id}: {error}")

# 7. Save the collected data
output_dir = PROJECT_ROOT / "data" / "raw"
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "openaq_pm25_measurements.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(all_measurements, file, indent=4)

print("\n========== INGESTION SUMMARY ==========")
print("Sensors processed:", len(selected_sensors))
print("Total measurements:", len(all_measurements))
print("Output file:", output_file)
print("=======================================")
