# Simple Air Quality Data Pipeline in Jakarta

How clean was Jakarta's air yesterday? This project pulls hourly PM2.5, PM10 and US AQI values for Jakarta from the [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api), loads them into DuckDB and builds a daily summary and day-over-day trends with SQL. It is a small local ELT pipeline: API → raw JSON → DuckDB → staging → mart → analytics. A runner script chains all steps and Windows Task Scheduler triggers it daily.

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
| Incremental loading | Done: `load_duckdb.py` (upsert on hourly timestamp) |
| Orchestration | Done: `run_pipeline.py` + Windows Task Scheduler (daily 06:00) |
| Historical analytics | Done: `sql/analytics.sql` + `run_analytics.py` |

## Quick start

You need Python 3. No database server or API key is required.

```bash
git clone https://github.com/LouisETD/AirQualityDataProject.git
cd AirQualityDataProject
pip install -r requirements.txt

python run_pipeline.py  # run every step below in order, log to logs/pipeline.log
```

Or run the steps one by one from the project root:

```bash
python main.py          # fetch the last 3 days into data/raw/ (python main.py 90 for 90 days)
python load_duckdb.py   # upsert the latest JSON into raw_air_quality
python run_staging.py   # build stg_air_quality
python run_mart.py      # build mart_daily_air_quality
python check_mart.py    # run data quality checks
python run_analytics.py # build mart_air_quality_trends and print the reports
```

The first run needs a larger backfill (for example `python main.py 90`) if you want a long history. Trends and moving averages need consecutive days.

## Repo layout

```
.
├── main.py            # API → raw JSON
├── load_duckdb.py     # raw JSON → DuckDB (incremental upsert)
├── run_staging.py     # runs sql/staging.sql
├── run_mart.py        # runs sql/mart.sql
├── check_mart.py      # data quality checks
├── run_analytics.py   # runs sql/analytics.sql and prints reports
├── run_pipeline.py    # runs all steps in order, writes logs/pipeline.log
├── sql/
│   ├── staging.sql
│   ├── mart.sql
│   └── analytics.sql
├── assets/            # architecture diagram
├── logs/              # pipeline.log
└── requirements.txt
```

`data/raw/` and `air_quality.duckdb` are created when you run the pipeline and are ignored by git.

## How it works

**Source.** `main.py` requests hourly `pm2_5`, `pm10` and `us_aqi` for latitude -6.2088, longitude 106.8456, timezone `Asia/Jakarta`, covering the last N days (default 3, or pass N as an argument). The overlap means a missed run recovers itself on the next one. Each response is saved as `data/raw/jakarta_air_quality_<YYYYMMDD_HHMMSS>.json`.

**Raw.** `load_duckdb.py` picks the newest JSON file and writes it to `raw_air_quality`. The table has a primary key on the hourly timestamp. A new hour is inserted and an existing hour is overwritten with the newest values, so older data is kept across runs.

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
- no missing dates between the first and last day

**Analytics.** `run_analytics.py` builds `mart_air_quality_trends` from the daily mart (`sql/analytics.sql`):

| Column | Meaning |
|---|---|
| `prev_day_avg_pm25`, `pm25_change` | Previous day's average PM2.5 and the day-over-day change |
| `avg_pm25_7d` | 7-day moving average, only when 7 days are available |
| `pm25_rank` | 1 = most polluted day in the history |
| `aqi_category` | US AQI category from the daily average (Good to Hazardous) |

It then prints the latest 14 days, the 5 most polluted days and a monthly summary.

## Orchestration

`run_pipeline.py` runs `main.py`, `load_duckdb.py`, `run_staging.py`, `run_mart.py`, `check_mart.py` and `run_analytics.py` in order. Output goes to `logs/pipeline.log`. It stops at the first step that fails, so a failed data quality check blocks the analytics step. Windows Task Scheduler runs it daily at 06:00.
