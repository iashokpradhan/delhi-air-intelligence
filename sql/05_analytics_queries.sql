-- Delhi Air Intelligence: Data Analyst portfolio queries
-- Run these queries one by one in pgAdmin.
-- Main views used:
-- 1. delhi_aqi_clean
-- 2. delhi_aqi_weather_latest

-- ============================================================
-- Query 1: Latest Delhi KPI summary
-- Business question: What is Delhi's overall air quality right now?
-- ============================================================
SELECT
    COUNT(*) AS total_stations,
    COUNT(*) FILTER (WHERE aqi_status = 'Valid AQI') AS valid_stations,
    ROUND(AVG(aqi) FILTER (WHERE aqi_status = 'Valid AQI')) AS average_aqi,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY aqi)
        FILTER (WHERE aqi_status = 'Valid AQI') AS median_aqi,
    MAX(aqi) AS highest_aqi,
    MIN(aqi) FILTER (WHERE aqi_status = 'Valid AQI') AS lowest_valid_aqi,
    ROUND(AVG(temperature), 1) AS avg_temperature,
    ROUND(AVG(humidity)) AS avg_humidity,
    ROUND(AVG(wind_speed), 1) AS avg_wind_speed
FROM delhi_aqi_weather_latest;

-- ============================================================
-- Query 2: Most polluted stations
-- Business question: Which stations need attention first?
-- ============================================================
SELECT
    station,
    aqi,
    aqi_category,
    dominant_pollutant,
    temperature,
    humidity,
    wind_speed,
    aqi_observed_at
FROM delhi_aqi_weather_latest
WHERE aqi_status = 'Valid AQI'
ORDER BY aqi DESC
LIMIT 10;

-- ============================================================
-- Query 3: Cleanest valid stations
-- Business question: Which areas have comparatively better air?
-- ============================================================
SELECT
    station,
    aqi,
    aqi_category,
    dominant_pollutant,
    temperature,
    humidity,
    wind_speed,
    aqi_observed_at
FROM delhi_aqi_weather_latest
WHERE aqi_status = 'Valid AQI'
ORDER BY aqi ASC
LIMIT 10;

-- ============================================================
-- Query 4: AQI category distribution
-- Business question: How many stations are Poor, Very Poor or Severe?
-- ============================================================
SELECT
    aqi_category,
    COUNT(*) AS station_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS station_percentage
FROM delhi_aqi_weather_latest
WHERE aqi_status = 'Valid AQI'
GROUP BY aqi_category
ORDER BY
    CASE aqi_category
        WHEN 'Good' THEN 1
        WHEN 'Satisfactory' THEN 2
        WHEN 'Moderate' THEN 3
        WHEN 'Poor' THEN 4
        WHEN 'Very Poor' THEN 5
        WHEN 'Severe' THEN 6
    END;

-- ============================================================
-- Query 5: Dominant pollutant summary
-- Business question: Which pollutant is driving AQI in Delhi?
-- ============================================================
SELECT
    dominant_pollutant,
    COUNT(*) AS station_count,
    ROUND(AVG(aqi)) AS average_aqi
FROM delhi_aqi_weather_latest
WHERE aqi_status = 'Valid AQI'
GROUP BY dominant_pollutant
ORDER BY station_count DESC;

-- ============================================================
-- Query 6: Average pollutant sub-index
-- Business question: Which pollutant sub-index is highest on average?
-- Note: These are CPCB sub-index values, not concentrations.
-- ============================================================
SELECT
    ROUND(AVG(pm25_sub_index)) AS avg_pm25_sub_index,
    ROUND(AVG(pm10_sub_index)) AS avg_pm10_sub_index,
    ROUND(AVG(no2_sub_index)) AS avg_no2_sub_index,
    ROUND(AVG(so2_sub_index)) AS avg_so2_sub_index,
    ROUND(AVG(co_sub_index)) AS avg_co_sub_index,
    ROUND(AVG(ozone_sub_index)) AS avg_ozone_sub_index,
    ROUND(AVG(nh3_sub_index)) AS avg_nh3_sub_index
FROM delhi_aqi_weather_latest
WHERE aqi_status = 'Valid AQI';

-- ============================================================
-- Query 7: Weather and AQI relationship
-- Business question: Is higher wind speed linked with lower AQI?
-- Correlation shows relationship only. It does not prove cause.
-- ============================================================
SELECT
    ROUND(CORR(aqi, wind_speed)::numeric, 3) AS aqi_wind_correlation,
    ROUND(CORR(aqi, humidity)::numeric, 3) AS aqi_humidity_correlation,
    ROUND(CORR(aqi, temperature)::numeric, 3) AS aqi_temperature_correlation,
    ROUND(CORR(pm25_sub_index, humidity)::numeric, 3) AS pm25_humidity_correlation
FROM delhi_aqi_weather_latest
WHERE aqi_status = 'Valid AQI';

-- ============================================================
-- Query 8: Hourly Delhi AQI trend
-- Business question: How is Delhi AQI changing over time?
-- ============================================================
SELECT
    observed_at,
    COUNT(*) FILTER (WHERE aqi_status = 'Valid AQI') AS valid_stations,
    ROUND(AVG(aqi) FILTER (WHERE aqi_status = 'Valid AQI')) AS average_aqi,
    MAX(aqi) AS highest_aqi
FROM delhi_aqi_clean
GROUP BY observed_at
ORDER BY observed_at;

-- ============================================================
-- Query 9: Station AQI change from previous snapshot
-- Business question: Which stations became worse or better?
-- ============================================================
WITH ranked AS (
    SELECT
        station,
        observed_at,
        aqi,
        aqi_category,
        dominant_pollutant,
        LAG(aqi) OVER (
            PARTITION BY station
            ORDER BY observed_at
        ) AS previous_aqi
    FROM delhi_aqi_clean
    WHERE aqi_status = 'Valid AQI'
)
SELECT
    station,
    observed_at,
    previous_aqi,
    aqi AS current_aqi,
    aqi - previous_aqi AS aqi_change,
    aqi_category,
    dominant_pollutant
FROM ranked
WHERE observed_at = (SELECT MAX(observed_at) FROM delhi_aqi_clean)
  AND previous_aqi IS NOT NULL
ORDER BY aqi_change DESC;

-- ============================================================
-- Query 10: Data quality summary
-- Business question: Can we trust the latest dashboard data?
-- ============================================================
SELECT
    COUNT(*) AS total_stations,
    COUNT(*) FILTER (WHERE aqi_status = 'Valid AQI') AS valid_aqi_stations,
    COUNT(*) FILTER (WHERE aqi_status <> 'Valid AQI') AS insufficient_data_stations,
    COUNT(*) FILTER (WHERE temperature IS NULL) AS missing_temperature,
    COUNT(*) FILTER (WHERE humidity IS NULL) AS missing_humidity,
    COUNT(*) FILTER (WHERE wind_speed IS NULL) AS missing_wind_speed,
    MAX(aqi_observed_at) AS latest_aqi_time,
    MAX(weather_observed_at) AS latest_weather_time
FROM delhi_aqi_weather_latest;
