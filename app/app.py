"""Delhi Air Intelligence dashboard.

Data Analyst portfolio dashboard for Delhi AQI and weather.

Data options:
1. Set DATABASE_URL to read delhi_aqi_weather_latest from PostgreSQL/Supabase.
2. Or place a CSV export at data/latest_aqi_weather.csv.

The CSV should be exported from the delhi_aqi_weather_latest view.
"""

import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine

st.set_page_config(page_title="Delhi Air Intelligence", layout="wide")

st.title("Delhi Air Intelligence")
st.caption("Automated AQI and weather analytics for 59 Delhi monitoring stations")

CSV_PATH = Path(os.getenv("AQI_CSV_PATH", "data/latest_aqi_weather.csv"))


@st.cache_data(ttl=900)
def load_data() -> pd.DataFrame:
    # Streamlit Cloud secrets are read with st.secrets.
    # Local .env/environment variable also works.
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        try:
            database_url = st.secrets.get("DATABASE_URL")
        except Exception:
            database_url = None

    if database_url:
        # Use psycopg2 driver, which is listed in requirements.txt.
        if database_url.startswith("postgresql://"):
            database_url = database_url.replace(
                "postgresql://", "postgresql+psycopg2://", 1
            )
        engine = create_engine(database_url)
        query = "SELECT * FROM delhi_aqi_weather_latest"
        return pd.read_sql(query, engine)

    if CSV_PATH.exists():
        return pd.read_csv(CSV_PATH)

    return pd.DataFrame()


df = load_data()

# Convert database numeric values safely for charts and map.
for column in [
    "latitude", "longitude", "aqi", "temperature", "humidity",
    "wind_speed", "pm25_sub_index", "pm10_sub_index",
]:
    if column in df.columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

if df.empty:
    st.warning(
        "No dashboard data found. Set DATABASE_URL for PostgreSQL/Supabase "
        "or add data/latest_aqi_weather.csv exported from "
        "delhi_aqi_weather_latest."
    )
    st.stop()

# Keep only valid AQI rows for headline KPIs.
valid = df[df["aqi_status"] == "Valid AQI"].copy()
valid = valid.sort_values("aqi", ascending=False)

latest_aqi_time = pd.to_datetime(df["aqi_observed_at"]).max()
latest_weather_time = pd.to_datetime(df["weather_observed_at"]).max()

st.write(
    f"Latest AQI: {latest_aqi_time:%d %b %Y, %I:%M %p} IST | "
    f"Latest weather: {latest_weather_time:%d %b %Y, %I:%M %p} IST"
)

worst = valid.iloc[0]
cleanest = valid.iloc[-1]

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Delhi average AQI", int(valid["aqi"].mean()))
col2.metric("Delhi median AQI", int(valid["aqi"].median()))
col3.metric("Highest AQI", int(worst["aqi"]), worst["station"])
col4.metric("Lowest valid AQI", int(cleanest["aqi"]), cleanest["station"])
col5.metric("Valid stations", f"{len(valid)}/{len(df)}")

st.subheader("Key findings")
category_counts = valid["aqi_category"].value_counts()
dominant_counts = valid["dominant_pollutant"].value_counts()

st.write(
    f"- Most stations are in **{category_counts.index[0]}** category "
    f"({category_counts.iloc[0]} stations)."
)
st.write(
    f"- Dominant pollutant at most stations is "
    f"**{dominant_counts.index[0]}** ({dominant_counts.iloc[0]} stations)."
)
st.write(
    f"- Worst station is **{worst['station']}** with AQI "
    f"**{int(worst['aqi'])}**."
)
st.write(
    f"- Cleanest valid station is **{cleanest['station']}** with AQI "
    f"**{int(cleanest['aqi'])}**."
)

left, right = st.columns(2)

with left:
    st.subheader("Most polluted stations")
    top10 = valid.head(10).sort_values("aqi")
    fig = px.bar(
        top10,
        x="aqi",
        y="station",
        orientation="h",
        color="aqi_category",
        hover_data=["dominant_pollutant", "temperature", "humidity", "wind_speed"],
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("AQI category distribution")
    category_df = (
        valid["aqi_category"]
        .value_counts()
        .rename_axis("aqi_category")
        .reset_index(name="stations")
    )
    fig = px.bar(category_df, x="aqi_category", y="stations")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Station map")
map_df = valid.dropna(subset=["latitude", "longitude"]).copy()
if not map_df.empty:
    # Simple built-in Streamlit map. Reliable across Plotly versions.
    st.map(
        map_df.rename(columns={"latitude": "lat", "longitude": "lon"}),
        latitude="lat",
        longitude="lon",
        size="aqi",
        zoom=9,
        height=550,
    )

st.subheader("Weather relationship")
st.caption("Correlation shows relationship only. It does not prove cause.")
weather_col = st.selectbox(
    "Compare AQI with",
    ["wind_speed", "humidity", "temperature"],
)
fig = px.scatter(
    valid,
    x=weather_col,
    y="aqi",
    color="aqi_category",
    hover_name="station",
)
st.plotly_chart(fig, use_container_width=True)

corr = valid[["aqi", "wind_speed", "humidity", "temperature"]].corr()["aqi"]
st.write(
    "Correlation with AQI: "
    f"wind speed {corr['wind_speed']:.2f}, "
    f"humidity {corr['humidity']:.2f}, "
    f"temperature {corr['temperature']:.2f}."
)

st.subheader("Latest station data")
show_cols = [
    "station",
    "aqi",
    "aqi_category",
    "dominant_pollutant",
    "aqi_status",
    "temperature",
    "humidity",
    "wind_speed",
    "pm25_sub_index",
    "pm10_sub_index",
]
st.dataframe(valid[show_cols], use_container_width=True)

st.subheader("Data quality")
insufficient = df[df["aqi_status"] != "Valid AQI"]
st.write(f"Valid AQI stations: {len(valid)}")
st.write(f"Insufficient-data stations: {len(insufficient)}")
if not insufficient.empty:
    st.dataframe(
        insufficient[["station", "aqi", "dominant_pollutant", "aqi_status"]],
        use_container_width=True,
    )

st.caption(
    "Sources: CPCB via data.gov.in (Government Open Data License - India) "
    "and Open-Meteo (CC BY 4.0). AQI values are CPCB pollutant sub-indices; "
    "overall AQI is the maximum sub-index."
)
