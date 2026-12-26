-- Delhi Air Intelligence database notes
-- Important: Ash already has these tables in PostgreSQL:
-- 1. aqi_raw
-- 2. ingestion_log
-- 3. weather_raw
--
-- Do not create new tables blindly.
-- First check the exact columns of the existing tables.
-- Then we will add only the missing indexes, unique rules and views.

-- Step 1: See all columns of Ash's existing tables.
SELECT
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN ('aqi_raw', 'ingestion_log', 'weather_raw')
ORDER BY table_name, ordinal_position;

-- Step 2: Count unique Delhi stations from existing aqi_raw table.
SELECT COUNT(*) AS delhi_station_count
FROM (
    SELECT DISTINCT
        state,
        city,
        station,
        latitude,
        longitude
    FROM aqi_raw
    WHERE state = 'Delhi'
      AND latitude IS NOT NULL
      AND longitude IS NOT NULL
) AS delhi_stations;

-- Step 3: Check latest weather rows inserted by n8n.
SELECT *
FROM weather_raw
ORDER BY id DESC
LIMIT 10;
