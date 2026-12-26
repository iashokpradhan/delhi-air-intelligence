"""Delhi Air Intelligence interactive dashboard."""

import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine

st.set_page_config(page_title="Delhi Air Intelligence", layout="wide")

CSV_PATH = Path(os.getenv("AQI_CSV_PATH", "data/latest_aqi_weather.csv"))
# ---------------- Theme: Navy + Cream + Coral ----------------
NAVY = "#14213D"
NAVY_LIGHT = "#1B2A4A"
CREAM = "#F4EDE0"
CORAL = "#E86A5E"
HOT_PINK = "#C94F6D"

st.markdown(
    f"""
    <style>
    .stApp {{
        background:
            radial-gradient(circle at 85% 0%, rgba(232,106,94,0.20), transparent 34rem),
            radial-gradient(circle at 10% 10%, rgba(244,237,224,0.10), transparent 28rem),
            linear-gradient(135deg, {NAVY} 0%, #0F1B3D 55%, #101A33 100%);
        color: {CREAM};
    }}
    [data-testid="stSidebar"] {{
        background: rgba(15,27,61,0.96);
        border-right: 1px solid rgba(244,237,224,0.14);
    }}
    [data-testid="stSidebar"] * {{ color: {CREAM} !important; }}
    h1, h2, h3, p, label, span {{ color: {CREAM}; }}
    h1 {{ font-family: Georgia, "Times New Roman", serif !important; font-size: 3.6rem !important; font-weight: 500 !important; letter-spacing: -0.035em; }} h2, h3 {{ font-family: Georgia, "Times New Roman", serif !important; font-weight: 500 !important; letter-spacing: -0.02em; }}
    [data-testid="stMetric"] {{
        background: rgba(244,237,224,0.08);
        border: 1px solid rgba(244,237,224,0.16);
        border-radius: 16px;
        padding: 18px;
        box-shadow: 0 14px 36px rgba(0,0,0,0.18);
        backdrop-filter: blur(14px);
    }}
    [data-testid="stMetricLabel"] {{ color: rgba(244,237,224,0.72) !important; text-transform: uppercase; letter-spacing: 0.08em; font-size: 0.72rem !important; }}
    [data-testid="stMetricValue"] {{ color: {CREAM} !important; font-size: 2rem !important; }}
    [data-testid="stMetricDelta"] {{ color: {CORAL} !important; }}
    .stButton button, .stDownloadButton button {{
        background: {CORAL};
        color: white;
        border: none;
        border-radius: 999px;
        padding: 0.65rem 1.2rem;
        font-weight: 700;
    }}
    .stButton button:hover, .stDownloadButton button:hover {{
        background: {HOT_PINK};
        color: white;
    }}
    [data-testid="stDataFrame"] {{
        border: 1px solid rgba(244,237,224,0.16);
        border-radius: 18px;
        overflow: hidden;
    }}

    @media (max-width: 768px) {{
        h1 {{ font-size: 2.15rem !important; line-height: 1.05 !important; }}
        h2 {{ font-size: 1.45rem !important; }}
        h3 {{ font-size: 1.2rem !important; }}
        .block-container {{ padding: 1rem 0.85rem 2rem !important; }}
        [data-testid="stMetric"] {{ padding: 14px !important; border-radius: 18px !important; }}
        [data-testid="stMetricValue"] {{ font-size: 1.55rem !important; }}
        [data-testid="column"] {{ min-width: 100% !important; flex: 1 1 100% !important; }}
        .stButton button, .stDownloadButton button {{ width: 100% !important; }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def style_chart(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=CREAM),
        legend=dict(font=dict(color=CREAM)),
        margin=dict(l=10, r=10, t=45, b=10),
    )
    fig.update_xaxes(gridcolor="rgba(244,237,224,0.12)", zerolinecolor="rgba(244,237,224,0.18)")
    fig.update_yaxes(gridcolor="rgba(244,237,224,0.12)", zerolinecolor="rgba(244,237,224,0.18)")
    return fig



@st.cache_data(ttl=900)
def load_data() -> pd.DataFrame:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        try:
            database_url = st.secrets.get("DATABASE_URL")
        except Exception:
            database_url = None

    if database_url:
        if database_url.startswith("postgresql://"):
            database_url = database_url.replace(
                "postgresql://", "postgresql+psycopg2://", 1
            )
        engine = create_engine(database_url)
        return pd.read_sql("SELECT * FROM delhi_aqi_weather_latest", engine)

    if CSV_PATH.exists():
        return pd.read_csv(CSV_PATH)

    return pd.DataFrame()


df = load_data()

if df.empty:
    st.title("Delhi Air Intelligence")
    st.warning("No dashboard data found. Set DATABASE_URL in Streamlit secrets.")
    st.stop()

for column in [
    "latitude",
    "longitude",
    "aqi",
    "temperature",
    "humidity",
    "wind_speed",
    "pm25_sub_index",
    "pm10_sub_index",
    "no2_sub_index",
    "so2_sub_index",
    "co_sub_index",
    "ozone_sub_index",
    "nh3_sub_index",
]:
    if column in df.columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

valid = df[df["aqi_status"] == "Valid AQI"].copy()
valid = valid.sort_values("aqi", ascending=False)

latest_aqi_time = pd.to_datetime(df["aqi_observed_at"], utc=True).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None).max()
latest_weather_time = pd.to_datetime(df["weather_observed_at"], utc=True).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None).max()

st.title("Delhi Air Intelligence")
st.caption(
    "Interactive AQI and weather analytics for 59 Delhi monitoring stations | "
    f"Latest AQI: {latest_aqi_time:%d %b %Y, %I:%M %p} IST | "
    f"Latest weather: {latest_weather_time:%d %b %Y, %I:%M %p} IST"
)

# ---------------- Sidebar filters ----------------
st.sidebar.header("Explore Delhi AQI")

search_text = st.sidebar.text_input("Search station", placeholder="Example: Anand Vihar")

category_options = sorted(valid["aqi_category"].dropna().unique())
selected_categories = st.sidebar.multiselect(
    "AQI category",
    category_options,
    default=category_options,
)

pollutant_options = sorted(valid["dominant_pollutant"].dropna().unique())
selected_pollutants = st.sidebar.multiselect(
    "Dominant pollutant",
    pollutant_options,
    default=pollutant_options,
)

min_aqi = int(valid["aqi"].min())
max_aqi = int(valid["aqi"].max())
aqi_range = st.sidebar.slider(
    "AQI range",
    min_value=min_aqi,
    max_value=max_aqi,
    value=(min_aqi, max_aqi),
)

filtered = valid[
    valid["aqi_category"].isin(selected_categories)
    & valid["dominant_pollutant"].isin(selected_pollutants)
    & valid["aqi"].between(aqi_range[0], aqi_range[1])
].copy()

if search_text:
    filtered = filtered[
        filtered["station"].str.contains(search_text, case=False, na=False)
    ]

if filtered.empty:
    st.warning("No stations match these filters. Try clearing search or widening AQI range.")
    st.stop()

filtered = filtered.sort_values("aqi", ascending=False)
worst = filtered.iloc[0]
cleanest = filtered.iloc[-1]

# ---------------- KPI cards ----------------
col1, col2, col3 = st.columns(3)
col1.metric("Average AQI", int(filtered["aqi"].mean()))
col2.metric("Median AQI", int(filtered["aqi"].median()))
col3.metric("Stations shown", f"{len(filtered)}/{len(valid)}")

col4, col5 = st.columns(2)
col4.metric("Highest AQI", int(worst["aqi"]), worst["station"].split(",")[0])
col5.metric("Lowest AQI", int(cleanest["aqi"]), cleanest["station"].split(",")[0])

w1, w2, w3 = st.columns(3)
w1.metric("Average temperature", f"{filtered['temperature'].mean():.1f} °C")
w2.metric("Average humidity", f"{filtered['humidity'].mean():.0f}%")
w3.metric("Average wind speed", f"{filtered['wind_speed'].mean():.1f} km/h")

# ---------------- Key findings ----------------
category_counts = filtered["aqi_category"].value_counts()
dominant_counts = filtered["dominant_pollutant"].value_counts()

st.subheader("Key findings")
st.write(
    f"- Most shown stations are in **{category_counts.index[0]}** category "
    f"({category_counts.iloc[0]} stations)."
)
st.write(
    f"- Dominant pollutant at most shown stations is "
    f"**{dominant_counts.index[0]}** ({dominant_counts.iloc[0]} stations)."
)
st.write(f"- Worst shown station is **{worst['station']}** with AQI **{int(worst['aqi'])}**.")
st.write(
    f"- Cleanest shown station is **{cleanest['station']}** "
    f"with AQI **{int(cleanest['aqi'])}**."
)

# ---------------- Charts ----------------
left, right = st.columns([1.35, 1])

with left:
    st.subheader("Most polluted stations")
    top10 = filtered.head(10).sort_values("aqi")
    fig = px.bar(
        top10,
        x="aqi",
        y="station",
        orientation="h",
        color="aqi_category",
        color_discrete_map={"Moderate": "#F4EDE0", "Poor": "#E86A5E", "Very Poor": "#C94F6D", "Severe": "#B5179E"},
        hover_data=["dominant_pollutant", "temperature", "humidity", "wind_speed"],
    )
    st.plotly_chart(style_chart(fig), use_container_width=True)

with right:
    st.subheader("AQI category distribution")
    category_df = (
        filtered["aqi_category"]
        .value_counts()
        .rename_axis("aqi_category")
        .reset_index(name="stations")
    )
    fig = px.pie(category_df, names="aqi_category", values="stations", hole=0.45, color="aqi_category", color_discrete_map={"Moderate": "#F4EDE0", "Poor": "#E86A5E", "Very Poor": "#C94F6D", "Severe": "#B5179E"})
    st.plotly_chart(style_chart(fig), use_container_width=True)

# ---------------- Interactive map ----------------
st.subheader("Station map")
st.caption("Hover on a station point to see AQI, category, pollutant and weather.")
map_df = filtered.dropna(subset=["latitude", "longitude"]).copy()

try:
    fig = px.scatter_map(
        map_df,
        lat="latitude",
        lon="longitude",
        color="aqi",
        color_continuous_scale=["#F4EDE0", "#E86A5E", "#C94F6D"],
        size="aqi",
        hover_name="station",
        hover_data=["aqi_category", "dominant_pollutant", "temperature", "humidity"],
        zoom=9,
        center={"lat": 28.61, "lon": 77.20},
        height=560,
    )
    fig.update_layout(map_style="open-street-map", margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(style_chart(fig), use_container_width=True)
except Exception:
    st.map(
        map_df.rename(columns={"latitude": "lat", "longitude": "lon"}),
        latitude="lat",
        longitude="lon",
        size="aqi",
        zoom=10,
        height=560,
    )

# ---------------- Station detail ----------------
st.subheader("Station detail")
selected_station = st.selectbox("Select a station", filtered["station"].tolist())
station_row = filtered[filtered["station"] == selected_station].iloc[0]

c1, c2, c3, c4 = st.columns(4)
c1.metric("AQI", int(station_row["aqi"]), station_row["aqi_category"])
c2.metric("Dominant pollutant", station_row["dominant_pollutant"])
c3.metric("Temperature", f"{station_row['temperature']:.1f} °C")
c4.metric("Humidity", f"{station_row['humidity']:.0f}%")

pollutant_df = pd.DataFrame(
    {
        "pollutant": ["PM2.5", "PM10", "NO2", "SO2", "CO", "OZONE", "NH3"],
        "sub_index": [
            station_row.get("pm25_sub_index"),
            station_row.get("pm10_sub_index"),
            station_row.get("no2_sub_index"),
            station_row.get("so2_sub_index"),
            station_row.get("co_sub_index"),
            station_row.get("ozone_sub_index"),
            station_row.get("nh3_sub_index"),
        ],
    }
).dropna()

fig = px.bar(
    pollutant_df,
    x="pollutant",
    y="sub_index",
    title=f"Pollutant sub-indices at {selected_station}",
)
st.plotly_chart(style_chart(fig), use_container_width=True)

# ---------------- Weather relationship ----------------
st.subheader("Weather relationship")
st.caption("Correlation shows relationship only. It does not prove cause.")
weather_col = st.selectbox(
    "Compare AQI with",
    ["wind_speed", "humidity", "temperature"],
)
fig = px.scatter(
    filtered,
    x=weather_col,
    y="aqi",
    color="aqi_category",
    color_discrete_map={"Moderate": "#F4EDE0", "Poor": "#E86A5E", "Very Poor": "#C94F6D", "Severe": "#B5179E"},
    hover_name="station",
)
st.plotly_chart(style_chart(fig), use_container_width=True)

if len(filtered) >= 3:
    corr = filtered[["aqi", "wind_speed", "humidity", "temperature"]].corr()["aqi"]
    st.write(
        "Correlation with AQI: "
        f"wind speed {corr['wind_speed']:.2f}, "
        f"humidity {corr['humidity']:.2f}, "
        f"temperature {corr['temperature']:.2f}."
    )
else:
    st.write("Select at least 3 stations to calculate correlation.")

# ---------------- Table + download ----------------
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
st.dataframe(filtered[show_cols], use_container_width=True)

st.download_button(
    "Download filtered station data as CSV",
    data=filtered[show_cols].to_csv(index=False),
    file_name="delhi_aqi_filtered.csv",
    mime="text/csv",
)

# ---------------- Data quality ----------------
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
