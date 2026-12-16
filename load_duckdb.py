import json
import duckdb
from pathlib import Path

# Find latest raw JSON
files = list(Path("data/raw").glob("*.json"))
latest_file = max(files, key=lambda f: f.name)

# Read JSON
with open(latest_file, "r", encoding="utf-8") as f:
    data = json.load(f)

hourly = data["hourly"]

# Convert arrays into rows
rows = list(zip(
    hourly["time"],
    hourly["pm2_5"],
    hourly["pm10"],
    hourly["us_aqi"]
))

# Connect to DuckDB
con = duckdb.connect("air_quality.duckdb")

# Create raw table
con.execute("""
    CREATE OR REPLACE TABLE raw_air_quality (
        timestamp TIMESTAMP,
        pm2_5 DOUBLE,
        pm10 DOUBLE,
        us_aqi INTEGER
    )
""")

# Insert data
con.executemany("""
    INSERT INTO raw_air_quality
    VALUES (?, ?, ?, ?)
""", rows)

# Verify
result = con.execute ("""
    SELECT * FROM raw_air_quality
    ORDER BY timestamp
    LIMIT 5
""").fetchdf()

print(result)
print(f"\nLoaded {len(rows)} records from {latest_file.name}")

con.close()