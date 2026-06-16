import streamlit as st
import numpy as np
import pandas as pd
import requests
import time
import plotly.express as px
from datetime import datetime
import os
from utils.api import (get_real_aqi,get_weather,get_all_stations_in_india)
from utils.model_utils import load_model
from collections import defaultdict
from geopy.geocoders import Nominatim
from components.styles import load_styles
from pages.prediction import render_prediction
from pages.live_aqi import render_live_aqi
from pages.ranking import render_ranking
from pages.compare import render_compare
from pages.ai_assistant import render_ai_assistant

geolocator = Nominatim(user_agent="aqi_app")
model=load_model()

@st.cache_data(ttl=600, show_spinner=False)
def get_cached_stations():
    return get_all_stations_in_india()

@st.cache_data(ttl=1800, show_spinner=False)
def get_cached_weather(lat, lon):
    return get_weather(lat, lon)

from streamlit_geolocation import streamlit_geolocation

location = streamlit_geolocation()

if location:
    lat = location["latitude"]
    lon = location["longitude"]

from geopy.geocoders import Nominatim

def detect_city():

    try:

        if (
            location
            and location.get("latitude")
            and location.get("longitude")
        ):

            place = geolocator.reverse(
                (
                    location["latitude"],
                    location["longitude"]
                ),
                language="en"
            )

            if place:

                address = place.raw.get(
                    "address",
                    {}
                )

                return (
                    address.get("city")
                    or address.get("town")
                    or address.get("village")
                    or "Unknown"
                )

        # fallback
        res = requests.get(
            "https://ipinfo.io/json",
            timeout=5
        ).json()

        return res.get(
            "city",
            "Unknown"
        )

    except:
        return "Unknown"

if "selected_city" not in st.session_state:
    st.session_state.selected_city = None
    st.session_state.lat = None
    st.session_state.lon = None

def save_aqi_history(city, aqi, temp):

    filename = "aqi_history.csv"
    new_row = pd.DataFrame([{
        "time": datetime.now(),
        "city": city,
        "aqi": aqi,
        "temp": temp}])
    if os.path.exists(filename):
        old_df = pd.read_csv(filename)
        updated_df = pd.concat(
            [old_df, new_row],
            ignore_index=True)
    else:
        updated_df = new_row
    updated_df = updated_df.tail(5000)
    updated_df.to_csv(
        filename,
        index=False
    )

def get_live_location_aqi():

    if not location:
        return None

    lat = location.get("latitude")
    lon = location.get("longitude")

    if not lat or not lon:
        return None

    return get_real_aqi(lat, lon)
    
def get_recommendation(aqi):

    if aqi <= 50:
        return "🌿 Enjoy outdoor activities"
    elif aqi <= 100:
        return "🙂 Safe, but sensitive people take care"
    elif aqi <= 150:
        return "😷 Reduce outdoor activity"
    elif aqi <= 200:
        return "⚠️ Wear mask outside"
    else:
        return "🚫 Stay indoors"
    

def generate_forecast(aqi, temp, humidity, wind):

    forecast = []
    base = aqi
    for hour in range(1, 7):
        adjustment = 0
        if wind < 5:
            adjustment += 5
        if humidity > 70:
            adjustment += 3
        if temp > 35:
            adjustment += 4
        fluctuation = np.random.randint(-8, 8)
        predicted = max(
            0,
            min(
                500,
                int(base + adjustment + fluctuation)
            )
        )
        forecast.append({
            "Hour": f"+{hour}h",
            "AQI": predicted
        })
        base = predicted
    return pd.DataFrame(forecast)

def get_alert_message(aqi):

    if aqi <= 50:
        return (
            "🟢 Good",
            "Air quality is safe."
        )
    elif aqi <= 100:
        return (
            "🟡 Moderate",
            "Sensitive people should limit outdoor activity."
        )
    elif aqi <= 150:
        return (
            "🟠 Unhealthy for Sensitive Groups",
            "Wear a mask outdoors."
        )
    elif aqi <= 200:
        return (
            "🔴 Unhealthy",
            "Avoid prolonged outdoor exposure."
        )
    elif aqi <= 300:
        return (
            "🟣 Very Unhealthy",
            "Stay indoors if possible."
        )
    return (
        "☠ Hazardous",
        "Avoid going outside."
    )

def ai_pollution_analysis(pm25, pm10, no2, so2, co, o3, temp, humidity, wind):

    reasons = []
    if pm25 > 100:
        reasons.append("High PM2.5 indicates heavy particulate pollution")
    if pm10 > 150:
        reasons.append("PM10 levels suggest dust or construction activity")
    if no2 > 80:
        reasons.append("NO2 is high → likely traffic emissions")
    if wind < 5:
        reasons.append("Low wind speed → pollutants are not dispersing")
    if humidity > 70:
        reasons.append("High humidity can trap pollutants in air")
    if temp > 35:
        reasons.append("High temperature may worsen air quality")
    if not reasons:
        return "Air quality is stable with no major risk factors."
    return " | ".join(reasons)

def get_final_city_aqi():

    stations = get_cached_stations()
    city_data = defaultdict(list)
    for s in stations:
        try:
            aqi = int(s["aqi"])
        except:
            continue
        if aqi < 0 or aqi > 500:
            continue
        lat = s.get("lat")
        lon = s.get("lon")
        if lat is None or lon is None:
            continue
        if not (6 <= lat <= 37 and 68 <= lon <= 97):
            continue
        station_name = s["station"].get("name", "")
        if not station_name:
            continue
        city = station_name.split(",")[0].strip()
        if len(city) < 2:
            continue
        city_data[city].append({
            "aqi": aqi,
            "lat": lat,
            "lon": lon
        })
    final_data = []
    for city, values in city_data.items():
        aqis = [v["aqi"] for v in values]
        lat = values[0]["lat"]
        lon = values[0]["lon"]
        final_data.append({
            "City": city,
            "AQI": int(np.median(aqis)),
            "Temperature": None,
            "Stations": len(values),
            "lat": lat,
            "lon": lon
        })
    df = pd.DataFrame(final_data)
    if "Temperature" not in df.columns:
        df["Temperature"] = None

    df["Temperature"] = pd.to_numeric(
        df["Temperature"],
        errors="coerce"
    )
    if df.empty:
        return df
    return df.sort_values(by="AQI", ascending=False)

@st.cache_data(ttl=1800, show_spinner=False)
def get_cached_city_aqi():
    return get_final_city_aqi()

samples = {
"Good":[10,40,20,10,0.5,30,25,50,10],
"Moderate":[40,90,50,30,1.0,60,30,60,8],
"Unhealthy":[120,220,120,80,2.0,110,35,70,5],
"Hazardous":[300,420,250,150,3.5,200,38,80,2]}

if "pm25" not in st.session_state:
    st.session_state.pm25 = 20
    st.session_state.pm10 = 50
    st.session_state.no2 = 20
    st.session_state.so2 = 10
    st.session_state.co = 1
    st.session_state.o3 = 30
    st.session_state.temperature = 30
    st.session_state.humidity = 60
    st.session_state.windspeed = 10

st.set_page_config(layout="wide", page_title="Air Quality Prediction System", page_icon="🌍")

load_styles()

st.markdown("""
<div style="
background: linear-gradient(90deg,#00FFD1,#00A3FF);
padding:20px;
border-radius:15px;
text-align:center;
color:black;
font-weight:bold;
font-size:20px;
box-shadow:0px 4px 20px rgba(0,0,0,0.4);
">
🌍 Real-Time AI Powered Air Quality Intelligence System  
Track • Predict • Analyze • Act
</div>
""", unsafe_allow_html=True)

st.markdown("""
<style>

/* ===== APP BACKGROUND ===== */

[data-testid="stAppViewContainer"]{
    background:
    linear-gradient(
        135deg,
        #020617,
        #0f172a,
        #111827
    );
    color:white;
}

/* ===== TITLE ===== */

h1,h2,h3,h4,h5{
    color:white;
    font-weight:700;
}

/* ===== GLASS CARD ===== */

.card{
    background: rgba(255,255,255,0.06);
    backdrop-filter: blur(18px);

    border-radius:22px;

    padding:20px;

    border:1px solid rgba(255,255,255,0.12);

    box-shadow:
        0px 8px 30px rgba(0,0,0,0.45);

    transition: all 0.3s ease;

    margin-bottom:18px;
}

/* hover effect */

.card:hover{
    transform: translateY(-4px);

    box-shadow:
        0px 10px 40px rgba(0,255,209,0.15);
}

/* ===== BUTTONS ===== */

.stButton>button{

    width:100%;

    border-radius:18px;

    border:none;

    background:
    linear-gradient(
        135deg,
        #00FFD1,
        #00A3FF
    );

    color:black;

    font-weight:bold;

    height:50px;

    transition:0.25s ease;
}

.stButton>button:hover{

    transform:scale(1.03);

    box-shadow:
        0px 0px 22px rgba(0,255,209,0.4);
}

/* ===== INPUTS ===== */

.stTextInput input{

    border-radius:16px !important;

    background:#111827 !important;

    border:1px solid rgba(255,255,255,0.1) !important;

    color:white !important;
}

/* ===== METRIC CONTAINERS ===== */

[data-testid="metric-container"]{

    background: rgba(255,255,255,0.05);

    border-radius:18px;

    padding:18px;

    border:1px solid rgba(255,255,255,0.08);

    box-shadow:
        0px 6px 20px rgba(0,0,0,0.4);
}

/* ===== SIDEBAR ===== */

[data-testid="stSidebar"]{
    background:#020617;
}

/* ===== TABLES ===== */

[data-testid="stDataFrame"]{
    border-radius:20px;
}

/* ===== RADIO BUTTONS ===== */

div[role="radiogroup"]{
    background: rgba(255,255,255,0.04);
    padding:10px;
    border-radius:20px;
}

/* ===== SCROLLBAR ===== */

::-webkit-scrollbar{
    width:8px;
}

::-webkit-scrollbar-thumb{
    background:#00FFD1;
    border-radius:10px;
}

</style>
""", unsafe_allow_html=True)

st.title("Air Quality Prediction System")
st.markdown("<br>", unsafe_allow_html=True)
page = st.radio(
    "Navigation",
    [
        "🌍 Live AQI",
        "🧠 Prediction",
        "🗺️ Map",
        "🏆 Ranking",
        "⚖️ Compare Cities",
        "🤖 AI Assistant"
    ],
    horizontal=True
)

user_city = detect_city()
st.info(f"📍 Detected Location: {user_city}")

live_aqi = get_live_location_aqi()

if page == "🧠 Prediction":

    render_prediction(
        model,
        samples,
        ai_pollution_analysis
    )

elif page == "🌍 Live AQI":

    render_live_aqi(
        get_cached_weather,
        detect_city,
        location,
        get_alert_message,
        save_aqi_history,
        generate_forecast
    )
    # Auto-select current location

    if (
        location
        and location.get("latitude")
        and location.get("longitude")
    ):

        st.session_state.selected_city = detect_city()

        st.session_state.lat = location["latitude"]

        st.session_state.lon = location["longitude"]

elif page == "🏆 Ranking":

    render_ranking(
        get_cached_city_aqi,
        get_cached_weather
    )

elif page == "⚖️ Compare Cities":

    render_compare(
        get_cached_weather
    )

elif page == "🗺️ Map":

    st.subheader("🌍 India AQI Map")

    with st.spinner("Loading AQI map..."):
        stations = get_cached_stations()

    rows = []
    for s in stations:
        aqi_raw = s.get("aqi", "-")
        if aqi_raw == "-" or aqi_raw is None:
            aqi = 50
        else:
            try:
                aqi = int(float(aqi_raw))
            except:
                aqi = 50
        lat = s.get("lat")
        lon = s.get("lon")
        if lat is None or lon is None:
            continue
        try:
            lat = float(lat)
            lon = float(lon)
        except:
            continue

        if not (6 <= lat <= 38):
            continue

        if not (67 <= lon <= 98):
            continue

        station = s.get("station", {})
        name = station.get("name", "Unknown")
        weather = get_cached_weather(lat, lon)
        rows.append({
            "City": str(name).split(",")[0],
            "AQI": aqi,
            "Temperature": weather.get("temp"),
            "lat": lat,
            "lon": lon
        })

    df = pd.DataFrame(rows)

    # keep valid AQI rows
    df = df[df["AQI"].notna()]

    # clean temperature
    df["Temperature"] = pd.to_numeric(
        df["Temperature"],
        errors="coerce"
    )

    # fill missing temps so slider works
    df["Temperature"] = df["Temperature"].fillna(0)

    # remove duplicate stations
    df = df.drop_duplicates(
        subset=["lat", "lon"]
    )

    st.markdown("### 🎛 Map Filters")

    col1, col2 = st.columns(2)

    with col1:
        aqi_range = st.slider(
            "AQI Range",
            0,
            500,
            (0, 500)
        )

    with col2:
        temp_range = st.slider(
            "Temperature Range (°C)",
            0,
            50,
            (0, 50)
        )

    filtered_df = df[
        (df["AQI"].between(
            aqi_range[0],
            aqi_range[1]
        )) &
        (df["Temperature"].between(
            temp_range[0],
            temp_range[1]
        ))
    ]

    df = filtered_df.copy()

    if df.empty:
        st.error("No map data available")
        st.stop()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Stations Visible",
            len(df)
        )

    with col2:
        st.metric(
            "Average AQI",
            round(df["AQI"].mean(), 1)
        )

    with col3:
        st.metric(
            "Highest AQI",
            int(df["AQI"].max())
        )

    fig = px.scatter_mapbox(
        df,
        lat="lat",
        lon="lon",
        hover_name="City",
        hover_data={"AQI": True, "Temperature": True, "lat": False, "lon": False},
        color="AQI",
        size="AQI",
        color_continuous_scale=[
            [0.0, "#00FFD1"],
            [0.2, "#00A3FF"],
            [0.4, "#ff7e00"],
            [0.6, "#ff0000"],
            [0.8, "#8f3f97"],   
            [1.0, "#7e0023"]    
        ],

        zoom=4.3,
        height=750 
    )

    fig.update_layout(
        mapbox_style="carto-darkmatter",
        mapbox_center={"lat": 22.5, "lon": 79},
        margin={"r":0,"t":0,"l":0,"b":0}
    )

    fig.update_traces(
        hovertemplate=
        "<b>%{hovertext}</b><br>" +
        "AQI: %{customdata[0]}<br>" +
        "🌡 Temp: %{customdata[1]}°C" +
        "<extra></extra>"
    )

    st.plotly_chart(fig, width='stretch')

elif page == "🤖 AI Assistant":

    render_ai_assistant()

st.markdown("""
<hr>
<div style="text-align:center;color:gray;font-size:14px;">
Built with ❤️ | AI Powered AQI System
</div>
""", unsafe_allow_html=True)