# Delhi Air Intelligence

Automated AQI and weather analytics pipeline for 59 Delhi monitoring stations, built as a Data Analyst + Automation portfolio project.

**Live dashboard:** https://dehli-air-intelligence.streamlit.app/  
**GitHub repository:** https://github.com/iashokpradhan/delhi-air-intelligence

## Automation proof

This project was first prototyped in **n8n** to design the hourly automation visually, then deployed to free cloud services for live updates.

![n8n workflow overview](docs/images/n8n-workflow-overview.png)

Automation skills demonstrated:

- Hourly schedule trigger
- REST API collection from CPCB/data.gov.in and Open-Meteo
- Multi-coordinate API calls: 59 weather stations in 2 calls
- SQL station chunking and merge logic
- PostgreSQL upserts with duplicate protection
- Ingestion logging for monitoring records received/inserted
- Cloud deployment with GitHub Actions, Supabase and Streamlit
- Fallback handling when the official API times out

Detailed n8n explanation and branch screenshots: [docs/n8n-workflow.md](docs/n8n-workflow.md)

## Problem

Delhi air quality changes every hour, but raw CPCB data is difficult to use directly:

- One row comes for every station and pollutant.
- Values arrive as text, including `NA` for missing readings.
- Overall AQI is not directly provided as one clean station-level table.
- Weather data comes from a separate API.
- Repeated API calls can create duplicate rows.

This project converts that raw data into a clean, hourly analytics dataset and dashboard. The focus is modern data analysis: automated collection, reliable SQL cleaning, data-quality checks, KPI analysis and dashboard presentation.

## What I built

Every hour, the automation collects:

- CPCB pollutant sub-index data for Delhi from data.gov.in
- Temperature, humidity, wind speed and weather code from Open-Meteo

Local collection was prototyped in n8n. The live cloud version runs hourly on GitHub Actions, stores data in Supabase PostgreSQL, prevents duplicates with unique indexes and upserts, builds clean SQL views, calculates station AQI, joins weather data, and presents KPIs, rankings, map, weather relationships and data-quality checks in Streamlit. If data.gov.in times out from the cloud runner, the collector uses a CPCB mirror fallback and records that source in the ingestion log.

## Architecture

```text
CPCB AQI API (data.gov.in)      Open-Meteo Weather API
          |                               |
          +---------------+---------------+
                          |
        GitHub Actions hourly Python collector
                          |
              Supabase PostgreSQL raw tables
              aqi_raw + weather_raw + ingestion_log
                          |
              SQL clean views + AQI logic
      delhi_aqi_clean + delhi_aqi_weather_latest
                          |
              Streamlit analytics dashboard

Local prototype: n8n workflow with the same schedule, API, upsert and logging design.
```

## Key engineering decisions

### Delhi-only filter

The CPCB API returns records for all India and one request is limited to 1,000 records. Without a state filter, Delhi stations were incomplete. Adding `filters[state]=Delhi` fixed the issue and returned 413 readings: 59 stations × 7 pollutants.

### Fast weather collection

Weather is fetched in chunks of 50 station coordinates. Delhi therefore needs only 2 Open-Meteo calls per hour instead of 59 separate calls.

### Duplicate protection

Unique indexes and n8n upserts prevent duplicate rows:

- AQI: `state + station + last_update + pollutant_id`
- Weather: `station + observed_at`

### Correct AQI logic

The CPCB feed provides pollutant sub-index values. Overall station AQI is the **maximum** pollutant sub-index, not the average. The pollutant with the maximum sub-index is the dominant pollutant.

A station is marked `Valid AQI` only when:

- At least 3 pollutants are available, and
- PM2.5 or PM10 is available.

## Analytics questions

The SQL analysis answers:

1. What is Delhi's average and median AQI right now?
2. Which stations are most polluted and cleanest?
3. How many stations are Poor, Very Poor or Severe?
4. Which pollutant is driving AQI?
5. Is wind speed, humidity or temperature linked with AQI?
6. Which stations improved or worsened from the previous snapshot?
7. How complete and trustworthy is the latest data?

See `sql/05_analytics_queries.sql`.

## Example findings

From the 26 December 2026 6:00 PM snapshot:

- 57 of 59 stations had valid AQI.
- Average valid station AQI was 313, which is Very Poor.
- Highest AQI was 386 at Sirifort.
- Lowest valid AQI was 176 at Shadipur.
- PM2.5 was the dominant pollutant at most high-AQI stations.
- Average weather was 20.7°C, 80% humidity and 9.2 km/h wind speed.

These findings will be updated as hourly history grows.

## Dashboard

The Streamlit dashboard shows:

- Delhi average and median AQI
- Worst and cleanest valid stations
- Valid station count
- Key findings
- Top 10 polluted stations
- AQI category distribution
- Station map
- AQI vs weather relationship
- Latest station table
- Data-quality section

Run locally:

```bash
pip install -r requirements.txt
streamlit run app/app.py
```

Set `DATABASE_URL` to read from PostgreSQL/Supabase, or export `delhi_aqi_weather_latest` to `data/latest_aqi_weather.csv`.

## Project structure

```text
app/
  app.py                         Streamlit dashboard
sql/
  03_delhi_aqi_clean_view.sql    Clean AQI view
  04_delhi_aqi_weather_latest_view.sql
  05_analytics_queries.sql       Portfolio analytics queries
docs/
  n8n-workflow.md                Local n8n prototype and screenshots guide
  cloud-setup-checklist.md
  setup-guide.md
  job-portfolio-guide.md
```

## Data sources and attribution

- Air quality data: Central Pollution Control Board (CPCB) through data.gov.in, Government Open Data License - India.
- Weather data: Open-Meteo, CC BY 4.0.

## Limitations

- Local n8n and local PostgreSQL run only while the laptop is on; live cloud collection runs on GitHub Actions and Supabase.
- AQI and weather timestamps can differ by up to one hour.
- Correlation between weather and AQI does not prove causation.
- Longer history is needed for weekday, weekend and seasonal patterns.
- If data.gov.in times out from the cloud runner, the collector uses a CPCB mirror fallback and logs that source.

## Skills demonstrated

SQL, PostgreSQL, Python, Pandas, Streamlit, Plotly, REST APIs, n8n workflow automation, scheduled data pipelines, API pagination/filter handling, upserts, duplicate handling, data cleaning, KPI design, dashboarding, monitoring and data-quality checks.
