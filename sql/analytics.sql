CREATE OR REPLACE TABLE mart_air_quality_trends AS

SELECT
    observation_date,
    city,
    avg_pm25,
    avg_aqi,
    max_aqi,

    -- Yesterday's value, and today minus yesterday
    LAG(avg_pm25) OVER w_day AS prev_day_avg_pm25,
    ROUND(avg_pm25 - LAG(avg_pm25) OVER w_day, 2) AS pm25_change,

    -- 7-day moving average, only shown when 7 days are available
    CASE
        WHEN COUNT(*) OVER w_7d = 7 THEN ROUND(AVG(avg_pm25) OVER w_7d,2)
    END AS avg_pm25_7d,

    -- 1 = most polluted day in the whole history
    RANK() OVER (PARTITION BY city ORDER BY avg_pm25 DESC) AS pm25_rank,

    -- US AQI category based on the daily average
    CASE
        WHEN avg_aqi <= 50 THEN 'Good'
        WHEN avg_aqi <= 100 THEN 'Moderate'
        WHEN avg_aqi <= 150 THEN 'Unhealthy for Sensitive Groups'
        WHEN avg_aqi <= 200 THEN 'Unhealthy'
        WHEN avg_aqi <= 300 THEN 'Very Unhealthy'
        WHEN avg_aqi > 300 THEN 'Hazardous'
    END AS aqi_category

FROM mart_daily_air_quality

WINDOW
    w_day AS (
        PARTITION BY city
        ORDER BY observation_date
    ),
    w_7d AS (
        PARTITION BY city
        ORDER BY observation_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    )

ORDER BY observation_date;
