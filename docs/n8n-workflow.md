# n8n Workflow: Local Prototype

## Why n8n was used

The first version of Delhi Air Intelligence was built in local n8n to design and test the automation visually before moving the live collector to the cloud.

Local n8n workflow name: **Air Quality – Hourly Data Collection**

## What the n8n workflow does

```text
Schedule Trigger (hourly)
├── CPCB AQI branch
│   ├── HTTP Request: data.gov.in CPCB API filtered to Delhi
│   ├── Code: convert API records into database rows
│   ├── PostgreSQL upsert: aqi_raw
│   └── Ingestion log: CPCB records received/inserted
└── Weather branch
    ├── PostgreSQL query: Delhi stations in chunks of 50
    ├── HTTP Request: Open-Meteo multi-coordinate weather API
    ├── Merge + Code: pair station[i] with weather[i]
    ├── PostgreSQL upsert: weather_raw
    └── Ingestion log: weather records received/inserted
```

## Key automation decisions

- Delhi-only scope: 59 stations.
- AQI branch collects 413 readings per complete snapshot: 59 stations × 7 pollutants.
- Weather branch uses Open-Meteo multi-coordinate calls, so 59 stations need only 2 API calls instead of 59 separate calls.
- Duplicate protection uses unique indexes and PostgreSQL upserts.
- Ingestion logs record source, execution time, records received, records inserted and status.
- Raw AQI `avg_value` is treated correctly as a CPCB pollutant sub-index, not concentration.
- Overall station AQI is the maximum pollutant sub-index, with CPCB validity checks.

## Local vs cloud

Local n8n runs only while the laptop, n8n and local PostgreSQL are running. If the laptop is off, the local n8n workflow pauses.

For the live portfolio version, the same automation design was moved to free cloud services:

```text
GitHub Actions hourly Python collector
-> Supabase PostgreSQL
-> Streamlit dashboard
```

This keeps the dashboard updated even when the laptop is off. If data.gov.in times out from the GitHub cloud runner, the collector uses a CPCB mirror fallback and records that source in the ingestion log.

## Screenshots

Add screenshots here after exporting them from local n8n:

- `docs/images/n8n-workflow-overview.png` — full workflow canvas
- `docs/images/n8n-aqi-branch.png` — CPCB AQI branch and upsert
- `docs/images/n8n-weather-branch.png` — station chunking, Open-Meteo call, merge/code and upsert
- `docs/images/n8n-ingestion-log.png` — ingestion log rows in PostgreSQL/pgAdmin

Before committing screenshots, check that no API key, database password or credential value is visible.
