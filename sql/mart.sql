CREATE OR REPLACE TABLE mart_daily_air_quality AS

SELECT
    observation_date,
    city,

    COUNT(*) AS total_hours,

    ROUND(AVG(pm2_5), 2) AS avg_pm25,
    ROUND(AVG(pm10), 2) AS avg_pm10,

    MAX(pm2_5) AS max_pm25,
    MAX(pm10) AS max_pm10,

    ROUND(AVG(us_aqi), 2) AS avg_aqi,
    MAX(us_aqi) AS max_aqi,

    COUNT(*) FILTER (
        WHERE us_aqi > 100
    ) AS unhealthy_hours

FROM stg_air_quality
GROUP BY observation_date, city
ORDER BY observation_date;