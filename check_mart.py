import duckdb

con = duckdb.connect("air_quality.duckdb", read_only=True)

print("=== MART DATA QUALITY CHECK ===")

# 1. Duplicate daily records
duplicates = con.execute("""
    SELECT observation_date, city, COUNT(*)
    FROM mart_daily_air_quality
    GROUP BY observation_date, city
    HAVING COUNT(*) > 1
""").fetchall()

print("PASS: No duplicate daily records" if not duplicates
      else f"FAIL: {len(duplicates)} duplicate groups")


# 2. Completeness
incomplete = con.execute("""
    SELECT observation_date, total_hours
    FROM mart_daily_air_quality
    WHERE total_hours != 24
""").fetchall()

print("PASS: All days have 24 hours" if not incomplete
      else f"FAIL: {len(incomplete)} incomplete days")


# 3. Negative pollutants
negative = con.execute("""
    SELECT COUNT(*)
    FROM stg_air_quality
    WHERE pm2_5 < 0 OR pm10 < 0
""").fetchone()[0]

print("PASS: No negative pollutants" if negative == 0
      else f"FAIL: {negative} negative pollutant records")


# 4. AQI range
invalid_aqi = con.execute("""
    SELECT COUNT(*)
    FROM stg_air_quality
    WHERE us_aqi < 0 OR us_aqi > 500
""").fetchone()[0]

print("PASS: AQI values within 0-500" if invalid_aqi == 0
      else f"FAIL: {invalid_aqi} invalid AQI records")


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

print("PASS: Mart matches staging" if mismatches == 0
      else f"FAIL: {mismatches} mart mismatches")

con.close()