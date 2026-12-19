import sys
import requests
import json
from pathlib import Path
from datetime import datetime

# Days to fetch (backfill). The default is 3, so a missed run recover itself
days = int(sys.argv[1]) if len(sys.argv) > 1 else 3

# API Configuration
URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

params = {
    "latitude": -6.2088,
    "longitude": 106.8456,
    "hourly": "pm2_5,pm10,us_aqi",
    "timezone": "Asia/Jakarta",
    "past_days": days,
    "forecast_days": 0,
}

# Fetch data
response = requests.get(URL, params=params, timeout=30)
response.raise_for_status()

data = response.json()

# Save raw JSON
raw_dir = Path("data/raw")
raw_dir.mkdir(parents=True, exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = raw_dir / f"jakarta_air_quality_{timestamp}.json"

with open(filename, "w", encoding="utf-8") as f:
    json.dump(data,f, indent=2)

print(f"Saved: {filename}")
print(f"Records: {len(data['hourly']['time'])}")