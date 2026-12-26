-- Run this full file once in Supabase SQL Editor.
-- It creates tables, duplicate protection and clean views.

CREATE TABLE IF NOT EXISTS aqi_raw (
    id BIGSERIAL PRIMARY KEY,
    country TEXT,
    state TEXT,
    city TEXT,
    station TEXT,
    last_update TEXT,
    latitude TEXT,
    longitude TEXT,
    pollutant_id TEXT,
    min_value TEXT,
    max_value TEXT,
    avg_value TEXT,
    loaded_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS weather_raw (
    id BIGSERIAL PRIMARY KEY,
    station TEXT,
    state TEXT,
    city TEXT,
    latitude NUMERIC,
    longitude NUMERIC,
    temperature NUMERIC,
    humidity NUMERIC,
    wind_speed NUMERIC,
    weather_code INTEGER,
    observed_at TIMESTAMPTZ,
    loaded_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ingestion_log (
    id BIGSERIAL PRIMARY KEY,
    source TEXT,
    state TEXT,
    execution_time TIMESTAMPTZ,
    records_received INTEGER,
    records_inserted INTEGER,
    status TEXT,
    error_message TEXT
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_aqi_raw_station_pollutant_time
ON aqi_raw (state, station, last_update, pollutant_id);

CREATE UNIQUE INDEX IF NOT EXISTS uq_weather_raw_station_time
ON weather_raw (station, observed_at);

CREATE OR REPLACE VIEW delhi_aqi_clean AS
WITH clean_readings AS (
    SELECT DISTINCT ON (station, pollutant_id, last_update)
        TRIM(station) AS station,
        city,
        state,
        latitude::numeric AS latitude,
        longitude::numeric AS longitude,
        TO_TIMESTAMP(last_update, 'DD-MM-YYYY HH24:MI:SS')::timestamp AT TIME ZONE 'Asia/Kolkata' AS observed_at,
        pollutant_id,
        NULLIF(TRIM(avg_value), 'NA')::numeric AS sub_index,
        loaded_at
    FROM aqi_raw
    WHERE state = 'Delhi'
      AND latitude ~ '^[0-9]+(\.[0-9]+)?$'
      AND longitude ~ '^[0-9]+(\.[0-9]+)?$'
    ORDER BY station, pollutant_id, last_update, loaded_at DESC
),
station_summary AS (
    SELECT
        station,
        city,
        state,
        latitude,
        longitude,
        observed_at,
        COUNT(sub_index) AS pollutant_count,
        BOOL_OR(pollutant_id IN ('PM2.5', 'PM10') AND sub_index IS NOT NULL) AS has_pm,
        MAX(sub_index) AS aqi,
        MAX(CASE WHEN pollutant_id = 'PM2.5' THEN sub_index END) AS pm25_sub_index,
        MAX(CASE WHEN pollutant_id = 'PM10' THEN sub_index END) AS pm10_sub_index,
        MAX(CASE WHEN pollutant_id = 'NO2' THEN sub_index END) AS no2_sub_index,
        MAX(CASE WHEN pollutant_id = 'SO2' THEN sub_index END) AS so2_sub_index,
        MAX(CASE WHEN pollutant_id = 'CO' THEN sub_index END) AS co_sub_index,
        MAX(CASE WHEN pollutant_id = 'OZONE' THEN sub_index END) AS ozone_sub_index,
        MAX(CASE WHEN pollutant_id = 'NH3' THEN sub_index END) AS nh3_sub_index
    FROM clean_readings
    GROUP BY station, city, state, latitude, longitude, observed_at
)
SELECT
    station,
    city,
    state,
    latitude,
    longitude,
    observed_at,
    pollutant_count,
    has_pm,
    aqi,
    CASE
        WHEN aqi = pm25_sub_index THEN 'PM2.5'
        WHEN aqi = pm10_sub_index THEN 'PM10'
        WHEN aqi = no2_sub_index THEN 'NO2'
        WHEN aqi = so2_sub_index THEN 'SO2'
        WHEN aqi = co_sub_index THEN 'CO'
        WHEN aqi = ozone_sub_index THEN 'OZONE'
        WHEN aqi = nh3_sub_index THEN 'NH3'
    END AS dominant_pollutant,
    CASE
        WHEN aqi <= 50 THEN 'Good'
        WHEN aqi <= 100 THEN 'Satisfactory'
        WHEN aqi <= 200 THEN 'Moderate'
        WHEN aqi <= 300 THEN 'Poor'
        WHEN aqi <= 400 THEN 'Very Poor'
        ELSE 'Severe'
    END AS aqi_category,
    CASE
        WHEN pollutant_count >= 3 AND has_pm THEN 'Valid AQI'
        ELSE 'Insufficient data'
    END AS aqi_status,
    pm25_sub_index,
    pm10_sub_index,
    no2_sub_index,
    so2_sub_index,
    co_sub_index,
    ozone_sub_index,
    nh3_sub_index
FROM station_summary;

CREATE OR REPLACE VIEW delhi_aqi_weather_latest AS
WITH latest_aqi AS (
    SELECT *
    FROM delhi_aqi_clean
    WHERE observed_at = (SELECT MAX(observed_at) FROM delhi_aqi_clean)
),
latest_weather AS (
    SELECT DISTINCT ON (TRIM(station))
        TRIM(station) AS station,
        temperature,
        humidity,
        wind_speed,
        weather_code,
        observed_at AS weather_observed_at
    FROM weather_raw
    WHERE state = 'Delhi'
    ORDER BY TRIM(station), observed_at DESC
)
SELECT
    a.station,
    a.city,
    a.state,
    a.latitude,
    a.longitude,
    a.observed_at AS aqi_observed_at,
    a.aqi,
    a.aqi_category,
    a.dominant_pollutant,
    a.aqi_status,
    a.pollutant_count,
    w.weather_observed_at,
    w.temperature,
    w.humidity,
    w.wind_speed,
    w.weather_code,
    a.pm25_sub_index,
    a.pm10_sub_index,
    a.no2_sub_index,
    a.so2_sub_index,
    a.co_sub_index,
    a.ozone_sub_index,
    a.nh3_sub_index
FROM latest_aqi a
LEFT JOIN latest_weather w
  ON w.station = a.station;
