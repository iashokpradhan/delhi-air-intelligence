-- Data quality checks for Ash's existing tables
-- Existing tables: aqi_raw, ingestion_log, weather_raw

-- Check 1: Unique Delhi stations in aqi_raw.
SELECT COUNT(*) AS delhi_station_count
FROM (
    SELECT DISTINCT state, city, station, latitude, longitude
    FROM aqi_raw
    WHERE state = 'Delhi'
      AND latitude IS NOT NULL
      AND longitude IS NOT NULL
) AS delhi_stations;

-- Check 2: Weather rows by observed time.
-- This helps us see if 59 Delhi rows were inserted for the latest run.
SELECT
    observed_at,
    COUNT(*) AS weather_rows
FROM weather_raw
GROUP BY observed_at
ORDER BY observed_at DESC
LIMIT 10;

-- Check 3: Possible duplicate weather rows.
-- Same station and same observed_at should come only once.
SELECT
    station,
    observed_at,
    COUNT(*) AS duplicate_count
FROM weather_raw
GROUP BY station, observed_at
HAVING COUNT(*) > 1
ORDER BY duplicate_count DESC;

-- Check 4: Missing weather values.
SELECT
    COUNT(*) FILTER (WHERE temperature IS NULL) AS missing_temperature,
    COUNT(*) FILTER (WHERE humidity IS NULL) AS missing_humidity,
    COUNT(*) FILTER (WHERE wind_speed IS NULL) AS missing_wind_speed
FROM weather_raw;
