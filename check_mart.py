import sys
import duckdb

# Connect to DuckDB
con = duckdb.connect("air_quality.duckdb", read_only=True)

failures = 0

def report(ok, pass_msg, fail_msg):
    global failures
    if ok:
        print(f"PASS: {pass_msg}")
    else:
        print(f"FAIL: {fail_msg}")
        failures += 1

print("=== MART DATA QUALITY CHECK ===")

# 1. Duplicate daily records
duplicates = con.execute("""
    SELECT observation_date, city, COUNT(*)
    FROM mart_daily_air_quality
    GROUP BY observation_date, city
    HAVING COUNT(*) > 1
""").fetchall()

report(not duplicates,
       "No duplicate daily records",
       f"{len(duplicates)} duplicate groups")

# 2. Completeness
incomplete = con.execute("""
    SELECT observation_date, total_hours
    FROM mart_daily_air_quality
    WHERE total_hours != 24
""").fetchall()

report(not incomplete,
       "All days have 24 hours",
       f"{len(incomplete)} incomplete days")

# 3. Negative pollutants
negative = con.execute("""
    SELECT COUNT(*)
    FROM stg_air_quality
    WHERE pm2_5 < 0 OR pm10 < 0
""").fetchone()[0]

report(negative == 0,
       "No negative pollutants",
       f"{negative} negative pollutant records")

# 4. AQI range
invalid_aqi = con.execute("""
    SELECT COUNT(*)
    FROM stg_air_quality
    WHERE us_aqi < 0 OR us_aqi > 500
""").fetchone()[0]

report(invalid_aqi == 0,
       "AQI values within 0-500",
       f"{invalid_aqi} invalid AQI records")


# 5. Mart consistency
mismatches = con.execute("""
    SELECT COUNT(*)
    FROM mart_daily_air_quality m
    JOIN (
        SELECT
            observation_date,
            city,
            COUNT(*) AS expected_hours,
            ROUND(AVG(pm2_5), 2) AS expected_pm25,
            ROUND(AVG(pm10), 2) AS expected_pm10,
            MAX(us_aqi) AS expected_max_aqi
        FROM stg_air_quality
        GROUP BY observation_date, city
    ) s
    ON m.observation_date = s.observation_date
    AND m.city = s.city
    WHERE
        m.total_hours != s.expected_hours
        OR m.avg_pm25 != s.expected_pm25
        OR m.avg_pm10 != s.expected_pm10
        OR m.max_aqi != s.expected_max_aqi
""").fetchone()[0]

report(mismatches == 0,
       "Mart matches staging",
       f"{mismatches} mart mismatches")

# 6. No missing dates (trends and moving averages need consecutive days)
missing_days = con.execute("""
    SELECT DATE_DIFF('day', MIN(observation_date), MAX(observation_date)) + 1 - COUNT(*)
    FROM mart_daily_air_quality
""").fetchone()[0]

report(missing_days == 0,
       "No missing dates",
       f"{missing_days} missing dates")

con.close()

# Non-zero exit code tells the orchestrator that the checks failed
if failures > 0:
    sys.exit(1)