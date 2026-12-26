# Delhi Air Intelligence — Job Portfolio Guide

## How to position this project

Present this as a modern Data Analyst project where automation is part of analysis, not a separate extra.

> An end-to-end automated analytics pipeline that collects hourly AQI and weather data, cleans it in PostgreSQL, calculates station-level AQI, joins weather data, checks data quality and presents insights in a dashboard.

Recruiters should see these skills:

- SQL cleaning and aggregation
- PostgreSQL database design
- API data collection
- Workflow automation with n8n
- Scheduled API pipelines
- Monitoring, freshness and failure handling
- Duplicate handling with unique indexes and upserts
- KPI and dashboard design
- Data-quality thinking
- Clear business findings

## Resume bullets

Use 3 bullets only:

- Built an automated Delhi AQI and weather analytics pipeline using n8n scheduled workflows, REST APIs and PostgreSQL to collect hourly CPCB data for 59 stations and Open-Meteo weather data without manual effort.
- Designed SQL clean views to convert text pollutant sub-indices into station-level AQI, dominant pollutant, AQI category and validity status; added unique indexes and upserts to prevent duplicate hourly records.
- Created a Streamlit dashboard showing Delhi average/median AQI, worst and cleanest stations, category distribution, station map, weather relationships and data-quality checks.

## 2-minute interview explanation

"I built Delhi Air Intelligence because raw CPCB AQI data is not analysis-ready. It comes as one row per station and pollutant, values are stored as text, missing values come as NA, and weather data is in a separate API.

I used n8n to collect Delhi AQI data from data.gov.in and weather data from Open-Meteo every hour. One important issue I found was that the CPCB API limit is 1,000 records. When I fetched all India data, Delhi stations were incomplete and only 11 stations had valid AQI. I fixed it by filtering the API request to Delhi only. After that, I received 413 readings, which is 59 stations multiplied by 7 pollutants, and 57 stations had valid AQI.

I stored raw data in PostgreSQL and created clean SQL views. Overall AQI is the maximum pollutant sub-index, not the average. I also added a validity rule: at least 3 pollutants and PM2.5 or PM10 must be present. To prevent duplicates, I created unique indexes and changed n8n inserts to upserts.

Finally, I joined AQI with temperature, humidity and wind speed and built a Streamlit dashboard with KPIs, rankings, map, category distribution, weather relationships and data-quality checks."

## Interview questions and simple answers

### Why did you filter Delhi in the API?

Because the API limit is 1,000 records. All-India data filled the limit before all Delhi pollutants arrived. Delhi-only filtering returned complete Delhi data in one request.

### Why is overall AQI the maximum sub-index?

CPCB AQI is designed to show the worst pollutant impact. Averaging pollutants would hide the most harmful pollutant.

### How did you handle missing values?

Missing values arrive as `NA` text. In SQL I converted `NA` to NULL and numeric text to numeric values. Stations with insufficient pollutants are marked as insufficient data instead of showing a misleading AQI.

### How did you prevent duplicates?

I created unique indexes on station, pollutant and time for AQI, and station and time for weather. In n8n I changed insert nodes to insert-or-update upserts.

### Why chunk weather API calls?

Calling weather API separately for 59 stations was slow. Open-Meteo accepts multiple coordinates, so I grouped stations into chunks of 50. Delhi now needs only 2 weather API calls per hour.

### What insight did you find?

In the first complete snapshot, average valid AQI was 313, highest was 386 at Sirifort, and PM2.5 was dominant at most high-AQI stations. This shows fine particulate matter was the main driver in that snapshot.

### Does wind speed reduce AQI?

I would not claim causation from this project alone. I check correlation and describe it as a relationship. Stronger causal analysis would need longer history and control for time, season and emissions.

### What will you improve next?

Move database to Supabase, run collection from cloud, collect 2 to 4 weeks of history, add station trend analysis, severe AQI alerts and weekday/weekend patterns.

## What to show in portfolio

1. Live Streamlit dashboard link
2. GitHub README with architecture and findings
3. Dashboard screenshot
4. n8n workflow screenshot with API key hidden
5. SQL files with simple comments
6. Data-quality section showing valid and insufficient stations

## What not to claim

- Do not claim pollutant values are concentrations. They are CPCB sub-index values.
- Do not claim weather causes AQI change from correlation alone.
- Do not claim the local laptop pipeline is always online.
- Do not show API keys, database passwords or `.env` files.
