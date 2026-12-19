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

# Create raw table only once, the primary key is one row per hour
con.execute("""
    CREATE TABLE IF NOT EXISTS raw_air_quality (
        timestamp TIMESTAMP PRIMARY KEY,
        pm2_5 DOUBLE,
        pm10 DOUBLE,
        us_aqi INTEGER
    )
""")

# Count rows before, so we can see what changed
before = con.execute("SELECT COUNT(*) FROM raw_air_quality").fetchone()[0]

# Upsert: new hour -> insert, existing hour -> overwrite with newest values
con.executemany("""
    INSERT OR REPLACE INTO raw_air_quality
    VALUES (?, ?, ?, ?)
""", rows)

# Count rows after, so we can see what changed
after = con.execute("SELECT COUNT(*) FROM raw_air_quality").fetchone()[0]

print(f"File: {latest_file.name}")
print(f"Rows in file: {len(rows)}")
print(f"Table before: {before}")
print(f"Table after: {after}")
print(f"New rows added: {after - before}")

con.close()