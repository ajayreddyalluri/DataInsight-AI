
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

file_path = PROJECT_ROOT / "data" / "raw" / "openaq_locations.json"

with open(file_path, "r", encoding="utf-8") as file:
    data = json.load(file)

locations = data.get("results", [])

print("Total locations:", len(locations))

for location in locations[:5]:
    print("\nLocation:", location.get("name"))
    print("Location ID:", location.get("id"))

    for sensor in location.get("sensors", []):
        parameter = sensor.get("parameter", {})

        if parameter.get("name", "").lower() == "pm25":
            print("PM2.5 Sensor ID:", sensor.get("id"))
            print("Parameter:", parameter.get("name"))
            print("Unit:", parameter.get("units"))
