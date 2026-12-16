CREATE OR REPLACE TABLE stg_air_quality AS

WITH source AS (
    SELECT
        timestamp AS observed_at,
        CAST(timestamp AS DATE) AS observation_date,
        pm2_5,
        pm10,
        us_aqi,
        'Jakarta' AS city
    FROM raw_air_quality
    WHERE timestamp IS NOT NULL
),

deduplicated AS (
    SELECT *,
    ROW_NUMBER() OVER (
        PARTITION BY observed_at
        ORDER BY observed_at
    ) AS row_num
    FROM source
)

SELECT
    observed_at,
    observation_date,
    city,
    pm2_5,
    pm10,
    us_aqi
FROM deduplicated
WHERE row_num = 1;