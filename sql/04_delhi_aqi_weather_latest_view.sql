-- Create latest Delhi AQI + weather view for dashboard.
-- Step 1: Take latest AQI snapshot from delhi_aqi_clean.
-- Step 2: Take latest weather row for each station.
-- Step 3: Join AQI and weather by station name.

CREATE OR REPLACE VIEW delhi_aqi_weather_latest AS
WITH latest_aqi AS (
    SELECT *
    FROM delhi_aqi_clean
    WHERE observed_at = (
        SELECT MAX(observed_at)
        FROM delhi_aqi_clean
    )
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
