
import os
import json
import requests

from pathlib import Path
from dotenv import load_dotenv

# Load API key from the project .env file
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("OPENAQ_API_KEY")

if not API_KEY:
    raise ValueError("OpenAQ API key is missing. Check your .env file.")

# OpenAQ API v3
url = "https://api.openaq.org/v3/locations"

headers = {
    "X-API-Key": API_KEY
}

params = {
    "iso": "IN",
    "parameters_id": 2,
    "limit": 100,
    "page": 1
}

print("Fetching OpenAQ locations...")

response = requests.get(
    url,
    headers=headers,
    params=params,
    timeout=30
)

response.raise_for_status()

data = response.json()

# Save original API response
output_dir = PROJECT_ROOT / "data" / "raw"
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "openaq_locations.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4)

locations = data.get("results", [])

print("Ingestion completed!")
print("Locations retrieved:", len(locations))
print("Saved to:", output_file)

for location in locations[:5]:
    print(location.get("id"), location.get("name"))