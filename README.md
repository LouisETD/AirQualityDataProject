# Simple Air Quality Data Pipeline in Jakarta

How clean was Jakarta's air yesterday? This project pulls hourly PM2.5, PM10 and US AQI values for Jakarta from the [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api), loads them into DuckDB and builds a daily summary with SQL. It is a small local ELT pipeline: API → raw JSON → DuckDB → staging → mart.

![Architecture](assets/architecture.png)

## Status

| Layer | Status |
|---|---|
| 1. Source | Done: Open-Meteo Air Quality API |
| 2. Raw JSON | Done: `main.py` |
| 3. DuckDB raw table | Done: `load_duckdb.py` |
| 4. Staging | Done: `sql/staging.sql` + `run_staging.py` |
| 5. Mart | Done: `sql/mart.sql` + `run_mart.py` |
| Data quality checks | Done: `check_mart.py` |
| Incremental loading | Not started |
| Orchestration | Not started |
| Historical analytics | Not started |

## Quick start

You need Python 3. No database server or API key is required.

```bash
git clone https://github.com/LouisETD/AirQualityDataProject.git
cd AirQualityDataProject
pip install -r requirements.txt

python main.py          # fetch yesterday's data into data/raw/
python load_duckdb.py   # load the latest JSON into raw_air_quality
python run_staging.py   # build stg_air_quality
python run_mart.py      # build mart_daily_air_quality
python check_mart.py    # run data quality checks
```

Run the scripts from the project root, in this order.

## Repo layout

```
.
├── main.py            # API → raw JSON
├── load_duckdb.py     # raw JSON → DuckDB
├── run_staging.py     # runs sql/staging.sql
├── run_mart.py        # runs sql/mart.sql
├── check_mart.py      # data quality checks
├── sql/
│   ├── staging.sql
│   └── mart.sql
├── assets/            # architecture diagram
└── requirements.txt
```

`data/raw/` and `air_quality.duckdb` are created when you run the pipeline and are ignored by git.

## How it works

**Source.** `main.py` requests hourly `pm2_5`, `pm10` and `us_aqi` for latitude -6.2088, longitude 106.8456, timezone `Asia/Jakarta`, covering the previous day. Each response is saved as `data/raw/jakarta_air_quality_<YYYYMMDD_HHMMSS>.json`.

**Raw.** `load_duckdb.py` picks the newest JSON file and writes it to `raw_air_quality`. The table is replaced on every load.

**Staging.** `stg_air_quality` renames `timestamp` to `observed_at`, adds `observation_date` and `city`, drops rows without a timestamp and keeps one row per hour.

**Mart.** `mart_daily_air_quality` has one row per date and city:

| Column | Meaning |
|---|---|
| `total_hours` | Number of hourly records |
| `avg_pm25`, `avg_pm10` | Daily average (µg/m³) |
| `max_pm25`, `max_pm10` | Highest hourly value (µg/m³) |
| `avg_aqi`, `max_aqi` | Average and highest US AQI |
| `unhealthy_hours` | Hours with US AQI above 100 |

**Data quality.** `check_mart.py` prints PASS or FAIL for:

- no duplicate date and city rows
- 24 hours in every day
- no negative PM values
- US AQI between 0 and 500
- mart figures matching staging

## What's next

| Priority | Improvement | Why it matters |
|---|---|---|
| P1 | Incremental loading | Older data is kept when the next ingestion runs |
| P2 | Pipeline orchestration | All scripts run automatically, in order |
| P3 | Historical analytics | Day-over-day air quality trends for Jakarta |
