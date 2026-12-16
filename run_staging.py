import duckdb
from pathlib import Path

# Connect database
con = duckdb.connect("air_quality.duckdb")

# Read SQL
sql = Path("sql/staging.sql").read_text(
    encoding="utf-8"
)

# Execute SQL
con.execute(sql)

# Verify
result = con.execute("""
    SELECT * FROM stg_air_quality
    ORDER BY observed_at
    LIMIT 5
""").fetchdf()

print(result)

count = con.execute ("""
    SELECT COUNT(*)
    FROM stg_air_quality
""").fetchone()[0]

print(f"\nStaging records: {count}")

con.close()