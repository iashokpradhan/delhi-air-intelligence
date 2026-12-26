-- Create a clean Delhi AQI view.
-- Raw data stays in aqi_raw.
-- This view converts text values to numbers and calculates AQI.

CREATE OR REPLACE VIEW delhi_aqi_clean AS
WITH clean_readings AS (
    -- Step 1: Take Delhi readings only.
    -- Step 2: Convert time and sub-index values to proper types.
    -- Step 3: If the same reading was inserted more than once,
    --         keep only the latest loaded copy.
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
    -- Step 4: For each station and time, find overall AQI.
    -- Overall AQI is the maximum pollutant sub-index.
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
