"""Hourly cloud collector for Delhi Air Intelligence.

This script replaces local n8n for cloud deployment.
It collects CPCB AQI data and Open-Meteo weather data,
then upserts both into Supabase/PostgreSQL.

Required environment variables:
- DATABASE_URL
- DATA_GOV_IN_API_KEY
"""

import os
import time
from datetime import datetime, timedelta, timezone

import psycopg2
import requests
from psycopg2.extras import execute_values

CPCB_URL = (
    "https://api.data.gov.in/resource/"
    "3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69"
)
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
# Free CPCB mirror used only if data.gov.in times out from cloud.
CPCB_MIRROR_URL = "https://india-air-quality-api.vercel.app/v1/aqi/latest"


def get_with_retry(url, params, attempts=3, timeout=60):
    """Try an API call a few times before failing."""
    last_error = None
    for attempt in range(1, attempts + 1):
        try:
            response = requests.get(url, params=params, timeout=timeout)
            response.raise_for_status()
            return response
        except requests.RequestException as error:
            last_error = error
            print(f"API attempt {attempt} failed: {error}")
            if attempt < attempts:
                time.sleep(10)
    raise last_error


def chunks(items, size):
    """Split a list into small groups."""
    for i in range(0, len(items), size):
        yield items[i : i + size]


def log_run(cur, source, received, inserted, status="success", error=None):
    """Save one automation log row."""
    cur.execute(
        """
        INSERT INTO ingestion_log
            (source, state, execution_time, records_received,
             records_inserted, status, error_message)
        VALUES (%s, 'Delhi', NOW(), %s, %s, %s, %s)
        """,
        (source, received, inserted, status, error),
    )


def fetch_aqi_records():
    """Fetch CPCB records, with a free mirror fallback for cloud timeouts."""
    try:
        response = get_with_retry(
            CPCB_URL,
            {
                "api-key": os.environ["DATA_GOV_IN_API_KEY"],
                "format": "json",
                "limit": 1000,
                "filters[state]": "Delhi",
            },
            attempts=1,
            timeout=25,
        )
        return response.json().get("records", []), "CPCB data.gov.in"
    except requests.RequestException as error:
        print(f"data.gov.in failed, using CPCB mirror: {error}")

    response = get_with_retry(
        CPCB_MIRROR_URL,
        {"city": "Delhi", "limit": 100},
        attempts=3,
        timeout=30,
    )
    stations = response.json().get("data", [])
    pollutant_names = {
        "pm25": "PM2.5",
        "pm10": "PM10",
        "no2": "NO2",
        "so2": "SO2",
        "co": "CO",
        "o3": "OZONE",
        "nh3": "NH3",
    }
    records = []
    for station in stations:
        hour_utc = datetime.fromisoformat(station["hour"].replace("Z", "+00:00"))
        hour_ist = hour_utc.astimezone(timezone(timedelta(hours=5, minutes=30)))
        last_update = hour_ist.strftime("%d-%m-%Y %H:%M:%S")
        for key, pollutant_id in pollutant_names.items():
            value = station.get("pollutants", {}).get(key)
            records.append(
                {
                    "country": "India",
                    "state": station.get("state", "Delhi"),
                    "city": station.get("city", "Delhi"),
                    "station": station.get("name"),
                    "last_update": last_update,
                    "latitude": str(station.get("lat")),
                    "longitude": str(station.get("lon")),
                    "pollutant_id": pollutant_id,
                    "pollutant_min": None,
                    "pollutant_max": None,
                    "pollutant_avg": "NA" if value is None else str(value),
                }
            )
    return records, "CPCB mirror fallback"


def collect_aqi(cur):
    """Fetch Delhi AQI records and upsert into aqi_raw."""
    records, source = fetch_aqi_records()

    rows = [
        (
            r.get("country"),
            r.get("state"),
            r.get("city"),
            r.get("station"),
            r.get("last_update"),
            r.get("latitude"),
            r.get("longitude"),
            r.get("pollutant_id"),
            r.get("pollutant_min"),
            r.get("pollutant_max"),
            r.get("pollutant_avg"),
        )
        for r in records
    ]

    execute_values(
        cur,
        """
        INSERT INTO aqi_raw
            (country, state, city, station, last_update, latitude,
             longitude, pollutant_id, min_value, max_value, avg_value)
        VALUES %s
        ON CONFLICT (state, station, last_update, pollutant_id)
        DO UPDATE SET
            country = EXCLUDED.country,
            city = EXCLUDED.city,
            latitude = EXCLUDED.latitude,
            longitude = EXCLUDED.longitude,
            min_value = EXCLUDED.min_value,
            max_value = EXCLUDED.max_value,
            avg_value = EXCLUDED.avg_value,
            loaded_at = NOW()
        """,
        rows,
    )
    log_run(cur, source, len(rows), len(rows))
    return records


def collect_weather(cur, aqi_records):
    """Fetch weather for unique Delhi stations and upsert into weather_raw."""
    stations = {}
    for r in aqi_records:
        station = (r.get("station") or "").strip()
        if station and r.get("latitude") and r.get("longitude"):
            stations[station] = {
                "station": station,
                "city": r.get("city"),
                "latitude": float(r["latitude"]),
                "longitude": float(r["longitude"]),
            }

    station_list = list(stations.values())
    rows = []

    # Open-Meteo accepts multiple coordinates.
    # 59 stations need only 2 calls when chunk size is 50.
    for group in chunks(station_list, 50):
        response = get_with_retry(
            OPEN_METEO_URL,
            {
                "latitude": ",".join(str(s["latitude"]) for s in group),
                "longitude": ",".join(str(s["longitude"]) for s in group),
                "current": (
                    "temperature_2m,relative_humidity_2m,"
                    "wind_speed_10m,weather_code"
                ),
                "timezone": "Asia/Kolkata",
            },
        )
        data = response.json()
        weather_list = data if isinstance(data, list) else [data]

        for station, weather in zip(group, weather_list):
            current = weather["current"]
            rows.append(
                (
                    station["station"],
                    "Delhi",
                    station["city"],
                    station["latitude"],
                    station["longitude"],
                    current["temperature_2m"],
                    current["relative_humidity_2m"],
                    current["wind_speed_10m"],
                    current["weather_code"],
                    current["time"] + "+05:30",
                )
            )

    execute_values(
        cur,
        """
        INSERT INTO weather_raw
            (station, state, city, latitude, longitude, temperature,
             humidity, wind_speed, weather_code, observed_at)
        VALUES %s
        ON CONFLICT (station, observed_at)
        DO UPDATE SET
            temperature = EXCLUDED.temperature,
            humidity = EXCLUDED.humidity,
            wind_speed = EXCLUDED.wind_speed,
            weather_code = EXCLUDED.weather_code,
            loaded_at = NOW()
        """,
        rows,
    )
    log_run(cur, "Open-Meteo", len(rows), len(rows))
    return len(rows)


def main():
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    try:
        try:
            with conn:
                with conn.cursor() as cur:
                    aqi_records = collect_aqi(cur)
                    weather_count = collect_weather(cur, aqi_records)
        except Exception as error:
            # Log failure in a separate transaction so monitoring shows errors too.
            conn.rollback()
            with conn:
                with conn.cursor() as cur:
                    log_run(cur, "Hourly collector", 0, 0, "failed", str(error)[:1000])
            raise
        print(f"Done. AQI records: {len(aqi_records)}")
        print(f"Done. Weather records: {weather_count}")
        print(f"Finished at: {datetime.now(timezone.utc).isoformat()}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
