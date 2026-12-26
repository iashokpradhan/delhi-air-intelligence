# Delhi Air Intelligence — Step-by-Step Completion Plan

## Project goal

Build a free, automated Delhi AQI and weather analytics project for a Data Analyst portfolio.

Final flow:

```text
CPCB AQI API + Open-Meteo Weather API
        ↓
n8n hourly automation
        ↓
PostgreSQL
        ↓
SQL cleaning + AQI calculation + analytics view
        ↓
Streamlit dashboard + severe AQI alert
```

## Current status

Done:
- CPCB AQI data is stored in PostgreSQL table `aqi_raw`.
- Open-Meteo weather integration works.
- One station, Alipur, Delhi - DPCC, was tested successfully.
- Workflow is limited to Delhi only.
- Weather collection is fast: stations are grouped in chunks of 50, so 59 Delhi stations need about 2 weather API calls.
- SQL and Code node comments are written in simple step-by-step language.

Not done yet:
- Delhi multi-station workflow has not been test-run.
- AQI branch and weather branch are not yet under one hourly schedule.
- Duplicate protection is not added.
- Overall AQI and dominant pollutant calculation is not built.
- Analytics view, dashboard, alert, README and demo are pending.

---

## Phase 1 — Test Delhi weather collection

Goal: Confirm the fast Delhi workflow works end to end.

Tasks:
1. Run the workflow once.
2. Check SQL node output: it should return 2 chunk rows for 59 stations.
3. Check HTTP Request1 output: it should return weather for both chunks.
4. Check Code node output: it should return one row per Delhi station.
5. Check Insert node output: rows should be inserted into `weather_raw`.
6. Note execution time.

Done when:
- Workflow succeeds.
- Inserted row count matches Delhi station count.
- No station has another station's weather data.

---

## Phase 2 — Make database structure clean

Goal: Stop depending on station names and prevent duplicate rows.

Create or confirm these tables:

### `stations`
One row per station.

Columns:
- `station_id`
- `station_name`
- `city`
- `state`
- `latitude`
- `longitude`

### `aqi_raw`
One row per station, pollutant and time.

Columns:
- `station_id`
- `pollutant`
- `pollutant_value`
- `observed_at`
- `loaded_at`

Unique rule:
- `station_id + pollutant + observed_at`

### `weather_raw`
One row per station and time.

Columns:
- `station_id`
- `temperature`
- `humidity`
- `wind_speed`
- `weather_code`
- `observed_at`
- `loaded_at`

Unique rule:
- `station_id + observed_at`

Important:
- Use upsert instead of plain insert.
- Keep all timestamps in Asia/Kolkata for display, but store consistently.
- Trim extra spaces from station names.

Done when:
- Running the workflow twice for the same hour does not create duplicates.
- Every AQI and weather row can join through `station_id`.

---

## Phase 3 — Connect AQI and weather automation

Goal: One schedule collects both AQI and weather.

Workflow design:

```text
Schedule Trigger (every hour)
        ↓
Fetch CPCB AQI data
        ↓
Clean and upsert AQI rows
        ↓
Get Delhi stations from PostgreSQL
        ↓
Fetch weather in chunks of 50
        ↓
Transform station + weather rows
        ↓
Upsert weather rows
```

Tasks:
1. Connect the top AQI branch to the same schedule.
2. Remove manual trigger dependence.
3. Add error handling: if one API fails, workflow should log the failure clearly.
4. Keep API keys in n8n credentials or environment variables, never in GitHub code or screenshots.
5. Activate the workflow.

Done when:
- Workflow runs every hour without manual clicks.
- AQI and weather rows have matching hourly timestamps.
- Failure of one API does not silently insert wrong data.

Note:
- Local n8n only runs when the laptop and n8n are on.
- For a public always-on version later, move the scheduled job to GitHub Actions or a free hosted database plus scheduled script.

---

## Phase 4 — Calculate correct AQI

Goal: Convert pollutant readings into overall AQI correctly.

Important rule:
- Do not average pollutants.
- Calculate sub-index for each pollutant using CPCB breakpoints.
- Overall AQI is the maximum sub-index.
- Dominant pollutant is the pollutant with the maximum sub-index.
- Check CPCB validity rules before showing AQI, including minimum pollutant availability and PM2.5/PM10 requirement.

Create analytics view:

### `aqi_weather_hourly`

One row per station and hour with:
- `station_id`
- `station_name`
- `city`
- `latitude`
- `longitude`
- `observed_at`
- `aqi`
- `aqi_category`
- `dominant_pollutant`
- `pm25`
- `pm10`
- `no2`
- `so2`
- `co`
- `ozone`
- `temperature`
- `humidity`
- `wind_speed`
- `weather_code`

AQI categories:
- 0–50: Good
- 51–100: Satisfactory
- 101–200: Moderate
- 201–300: Poor
- 301–400: Very Poor
- 401–500: Severe

Done when:
- AQI values match CPCB method for sample stations.
- Dominant pollutant is shown.
- Missing pollutant cases are handled honestly.

---

## Phase 5 — Data quality checks

Goal: Show analyst-level thinking, not only data collection.

Checks to add:
1. Missing AQI values.
2. Missing weather values.
3. Duplicate rows.
4. Stations not reporting for more than 3 hours.
5. Impossible values, such as negative pollutant values or humidity above 100.
6. Sudden spikes that may be sensor errors.
7. Last successful workflow run time.

Create a simple data quality summary:
- Total Delhi stations
- Stations reporting in latest hour
- Missing station count
- Latest AQI time
- Latest weather time
- Duplicate count, ideally 0

Done when:
- Dashboard shows data freshness.
- Bad or missing data is visible, not hidden.

---

## Phase 6 — Analytics questions

Goal: Answer useful questions, not only show charts.

Build SQL/Python analysis for:
1. Most polluted station right now.
2. Cleanest station right now.
3. Delhi average and median AQI by hour.
4. AQI change in last 6 hours.
5. Dominant pollutant by station.
6. Stations repeatedly in Very Poor or Severe category.
7. Relationship between wind speed and AQI.
8. Relationship between humidity and PM2.5.
9. Morning vs evening AQI pattern.
10. Weekday vs weekend pattern after enough history is collected.

Important:
- Do not claim weather causes AQI change from correlation alone.
- Use simple language: "higher wind speed was linked with lower AQI" instead of "wind reduced AQI" unless stronger analysis is done.

Done when:
- At least 5 clear findings are written with numbers.
- Every finding can be explained in an interview.

---

## Phase 7 — Dashboard

Goal: Build a fast portfolio dashboard first.

Recommended first version:
- Streamlit
- Plotly charts
- Leaflet/OpenStreetMap style map or Streamlit map
- PostgreSQL/Supabase connection

Dashboard sections:
1. Header: Delhi Air Intelligence, last updated time.
2. KPI cards: Delhi AQI, worst station, cleanest station, dominant pollutant.
3. Map: stations coloured by AQI category.
4. Station selector: AQI and weather trend for one station.
5. Ranking table: most polluted stations.
6. Weather section: temperature, humidity, wind speed.
7. Insights section: top findings in simple language.
8. Data quality section: reporting stations and missing data.

Done when:
- A recruiter can understand the project in 30 seconds.
- Dashboard works on mobile and laptop.
- Source attribution is visible for CPCB/data.gov.in and Open-Meteo.

React/Vercel version is optional Phase 2 after Streamlit version is complete.

---

## Phase 8 — Alert system

Goal: Add a decision/action feature.

Alert rules:
- Send alert when any station crosses AQI 400.
- Send daily summary at a fixed time.
- Alert should include station, AQI, category, dominant pollutant and time.
- Avoid repeated alerts for the same station and hour.

Free options:
- Telegram bot
- Email through n8n

Done when:
- Test alert is received.
- Duplicate alert is not sent for the same event.

---

## Phase 9 — GitHub and portfolio presentation

Goal: Make the project easy to review.

GitHub repo should contain:
- `README.md`
- Architecture diagram
- n8n workflow export JSON, with secrets removed
- SQL files in simple commented language
- Python/Streamlit dashboard code
- Screenshots
- Sample findings
- Data sources and attribution
- Setup instructions
- Limitations section

README structure:
1. Problem
2. What I built
3. Data sources
4. Automation flow
5. Database design
6. AQI calculation method
7. Dashboard screenshots
8. Key findings
9. How to run
10. Limitations and future work

Done when:
- No API keys or passwords are in GitHub.
- All links and images work.
- Project can be explained in 2 minutes without reading code.

---

## Suggested timeline

### Day 1
- Test Delhi workflow.
- Confirm row count and speed.
- Add duplicate protection plan.

### Day 2
- Clean station table.
- Add unique rules and upsert logic.

### Day 3
- Connect AQI and weather branches.
- Add hourly schedule.

### Day 4
- Build AQI calculation view.
- Test sample AQI values.

### Day 5
- Add data quality checks.
- Write first analytics queries.

### Day 6–7
- Build Streamlit dashboard.
- Add map, KPI cards, rankings and trends.

### Day 8
- Add Telegram/email alert.
- Test failure and duplicate cases.

### Day 9
- GitHub README, screenshots and architecture diagram.

### Day 10
- Final testing, demo recording and interview explanation practice.

After launch:
- Collect 2–4 weeks of hourly history.
- Then add stronger trend and weather relationship analysis.

---

## Interview explanation

Simple 2-minute explanation:

"I built Delhi Air Intelligence, an automated AQI and weather analytics project. Every hour, n8n collects CPCB pollutant data for Delhi stations and weather data from Open-Meteo. I store the data in PostgreSQL, prevent duplicates with unique rules, calculate AQI using CPCB sub-index method, and join AQI with temperature, humidity and wind speed. The dashboard shows the most polluted and cleanest stations, station-wise trends, dominant pollutant and data freshness. I also added alerts for severe AQI. The main learning was building a complete data pipeline: API collection, automation, database design, SQL analytics and dashboard presentation."

---

## Final checklist

- [ ] Delhi workflow test run successful
- [ ] 59 station rows verified
- [ ] Duplicate protection added
- [ ] AQI and weather schedule connected
- [ ] Hourly automation active
- [ ] Correct AQI calculation built
- [ ] Dominant pollutant shown
- [ ] Data quality checks added
- [ ] Dashboard live
- [ ] Severe AQI alert working
- [ ] GitHub README complete
- [ ] No secrets in GitHub
- [ ] Demo recording ready
- [ ] 2-minute interview explanation practiced
