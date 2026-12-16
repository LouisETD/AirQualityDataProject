import duckdb
from pathlib import Path

# Connect to database
con = duckdb.connect("air_quality.duckdb")

# Read mart SQL
sql = Path("sql/mart.sql").read_text(
    encoding="utf-8"
)

# Execute
con.execute(sql)

# Display result
result = con.execute("""
    SELECT *
    FROM mart_daily_air_quality
    ORDER BY observation_date
""").fetchdf()

print("=== DAILY AIR QUALITY MART ===")
print(result.to_string(index=False))

con.close()