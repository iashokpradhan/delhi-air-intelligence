# Changelog

## 2026-12-26

- Limited project scope to Delhi only: 59 stations.
- Fixed CPCB API collection with Delhi state filter.
- Weather collection chunked into 2 Open-Meteo calls for 59 stations.
- Added unique indexes and n8n upserts for duplicate protection.
- Added hourly n8n schedule for AQI and weather branches.
- Created clean SQL views: `delhi_aqi_clean` and `delhi_aqi_weather_latest`.
- Added analytics SQL queries for KPIs, rankings, category distribution, dominant pollutant, weather relationship, trend and data quality.
- Updated Streamlit dashboard for Data Analyst portfolio presentation.
- Reframed project as Data Analyst + Automation portfolio project.
- Added automation design, monitoring queries and job portfolio guide.
