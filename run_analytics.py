import duckdb
from pathlib import Path

# Connect to database
con = duckdb.connect("air_quality.duckdb")

# Build the trends table
sql = Path("sql/analytics.sql").read_text(
    encoding="utf-8"
)

con.execute(sql)

# 1. Latest 14 days
latest = con.execute("""
    SELECT
        observation_date,
        avg_pm25,
        pm25_change,
        avg_pm25_7d,
        aqi_category
    FROM mart_air_quality_trends
    ORDER BY observation_date DESC
    LIMIT 14
""").fetchdf()

print ("=== LATEST 14 DAYS ===")
print(latest.to_string(index=False))

# 2. Five most polluted days
worst = con.execute("""
    SELECT
        pm25_rank,
        observation_date,
        avg_pm25,
        max_aqi,
        aqi_category
    FROM mart_air_quality_trends
    ORDER BY pm25_rank
    LIMIT 5
""").fetchdf()

print("\n=== 5 MOST POLLUTED DAYS ===")
print(worst.to_string(index=False))

# 3. Monthly summary
monthly = con.execute("""
    SELECT
        DATE_TRUNC('month', observation_date)::DATE AS month,
        COUNT(*) AS days,
        ROUND(AVG(avg_pm25), 2) AS avg_pm25,
        MAX(avg_pm25) AS worst_day_pm25,
        COUNT(*) FILTER (WHERE avg_aqi > 100) AS unhealthy_days
    FROM mart_air_quality_trends
    GROUP BY 1
    ORDER BY 1
""").fetchdf()

print("\n=== MONTHLY SUMMARY ===")
print(monthly.to_string(index=False))

con.close()