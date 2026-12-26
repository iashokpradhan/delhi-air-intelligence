# Automation Design — Delhi Air Intelligence

## Why automation matters for a Data Analyst

Modern data analysis is not only making charts from a downloaded CSV. Companies need fresh, reliable data every hour or every day. This project shows that the analyst can build the full flow:

```text
API collection -> scheduled automation -> database -> SQL cleaning
-> KPI analysis -> dashboard -> alert/monitoring
```

## Current automation

Tool: n8n Community Edition, self-hosted locally.

Schedule: every hour at minute 0.

Workflow branches:

### AQI branch

```text
Schedule Trigger
-> HTTP Request to data.gov.in CPCB API
-> filters[state]=Delhi, limit=1000
-> Code node maps records
-> PostgreSQL upsert into aqi_raw
```

Important fix: without Delhi filter, the API returned only the first 1,000 all-India records and Delhi data was incomplete. With Delhi filter, one run returns 413 readings: 59 stations × 7 pollutants.

### Weather branch

```text
Schedule Trigger
-> SQL gets Delhi stations in chunks of 50
-> HTTP Request to Open-Meteo with multiple coordinates
-> Merge station chunk with weather response
-> Code node creates one row per station
-> PostgreSQL upsert into weather_raw
```

Important optimisation: 59 stations need only 2 weather API calls instead of 59 separate calls.

## Reliability features

- Unique indexes prevent duplicate AQI and weather rows.
- n8n insert nodes use insert-or-update upserts.
- Clean SQL views convert text values and `NA` into proper numeric/null values.
- AQI validity rule prevents misleading AQI when pollutants are insufficient.
- Dashboard shows latest AQI time, latest weather time and valid station count.

## Monitoring to add next

Use `ingestion_log` table to record every run:

- source: CPCB or Open-Meteo
- state: Delhi
- execution_time
- records_received
- records_inserted
- status: success or failed
- error_message

Monitoring checks:

1. Last successful AQI run time
2. Last successful weather run time
3. Records received in latest run
4. Valid AQI station count
5. Stations missing for more than 3 hours
6. Alert if any station crosses AQI 400

## Cloud automation plan

Local n8n works only while the laptop is on. For an always-presentable portfolio version:

Option A: Oracle Cloud Always Free VM
- Run n8n Community Edition with Docker
- Keep PostgreSQL on the same VM or move database to Supabase
- Best if the goal is to show real n8n automation in cloud

Option B: GitHub Actions + Supabase
- Python script collects AQI and weather hourly
- GitHub Actions schedule runs the script
- Supabase stores PostgreSQL data
- Streamlit dashboard reads Supabase
- Best if the goal is simple free deployment and public dashboard

Recommended portfolio presentation:

- Show n8n workflow screenshot/export as automation proof
- Use Supabase + Streamlit for live dashboard
- Keep SQL analytics and findings as the main Data Analyst evidence

## Interview line

"For me, automation is part of modern data analysis. I did not only analyse a static CSV. I built an hourly pipeline that collects API data, handles pagination and duplicates, cleans data in SQL, checks quality and updates the dashboard automatically."
