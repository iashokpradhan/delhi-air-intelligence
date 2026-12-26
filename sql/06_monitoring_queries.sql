-- Delhi Air Intelligence: automation monitoring queries
-- These queries show whether hourly automation is healthy.

-- Query 1: Latest AQI and weather data time
SELECT
    (SELECT MAX(TO_TIMESTAMP(last_update, 'DD-MM-YYYY HH24:MI:SS'))
     FROM aqi_raw
     WHERE state = 'Delhi') AS latest_aqi_time,
    (SELECT MAX(observed_at)
     FROM weather_raw
     WHERE state = 'Delhi') AS latest_weather_time,
    (SELECT MAX(loaded_at)
     FROM aqi_raw
     WHERE state = 'Delhi') AS latest_aqi_loaded_at,
    (SELECT MAX(loaded_at)
     FROM weather_raw
     WHERE state = 'Delhi') AS latest_weather_loaded_at;

-- Query 2: Records collected by AQI snapshot
SELECT
    last_update,
    COUNT(*) AS records_received,
    COUNT(DISTINCT station) AS stations_reporting,
    COUNT(DISTINCT pollutant_id) AS pollutant_types
FROM aqi_raw
WHERE state = 'Delhi'
GROUP BY last_update
ORDER BY TO_TIMESTAMP(last_update, 'DD-MM-YYYY HH24:MI:SS') DESC
LIMIT 24;

-- Query 3: Weather records by observed time
SELECT
    observed_at,
    COUNT(*) AS weather_records,
    COUNT(DISTINCT station) AS stations_reporting
FROM weather_raw
WHERE state = 'Delhi'
GROUP BY observed_at
ORDER BY observed_at DESC
LIMIT 24;

-- Query 4: Severe AQI alert candidates
SELECT
    station,
    aqi,
    aqi_category,
    dominant_pollutant,
    aqi_observed_at
FROM delhi_aqi_weather_latest
WHERE aqi_status = 'Valid AQI'
  AND aqi > 400
ORDER BY aqi DESC;

-- Query 5: Ingestion log summary
-- This will show data after n8n logging is connected.
SELECT
    source,
    state,
    status,
    COUNT(*) AS runs,
    MAX(execution_time) AS last_run_time,
    SUM(records_received) AS total_records_received,
    SUM(records_inserted) AS total_records_inserted
FROM ingestion_log
GROUP BY source, state, status
ORDER BY last_run_time DESC;
