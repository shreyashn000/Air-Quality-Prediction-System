import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from utils.helpers import get_aqi_category, get_color
from utils.model_utils import (
    predict_aqi,
    get_feature_importance
)
from components.cards import metric_card

def render_prediction(
    model,
    samples,
    ai_pollution_analysis
):

    st.subheader("Load Sample AQI Scenario")
    col1,col2,col3,col4 = st.columns(4)
    with col1:
        if st.button("Good"):
            st.session_state.pm25,st.session_state.pm10,st.session_state.no2,\
            st.session_state.so2,st.session_state.co,st.session_state.o3,\
            st.session_state.temperature,st.session_state.humidity,st.session_state.windspeed = samples["Good"]
    with col2:
        if st.button("Moderate"):
            st.session_state.pm25,st.session_state.pm10,st.session_state.no2,\
            st.session_state.so2,st.session_state.co,st.session_state.o3,\
            st.session_state.temperature,st.session_state.humidity,st.session_state.windspeed = samples["Moderate"]
    with col3:
        if st.button("Unhealthy"):
            st.session_state.pm25,st.session_state.pm10,st.session_state.no2,\
            st.session_state.so2,st.session_state.co,st.session_state.o3,\
            st.session_state.temperature,st.session_state.humidity,st.session_state.windspeed = samples["Unhealthy"]
    with col4:
        if st.button("Hazardous"):
            st.session_state.pm25,st.session_state.pm10,st.session_state.no2,\
            st.session_state.so2,st.session_state.co,st.session_state.o3,\
            st.session_state.temperature,st.session_state.humidity,st.session_state.windspeed = samples["Hazardous"]

    st.subheader("🌫 Pollution Inputs")

    col1, col2 = st.columns(2)

    with col1:

        pm25 = st.number_input(
            "PM2.5",
            min_value=0.0,
            max_value=500.0,
            step=1.0,
            key="pm25",
            help="Fine particulate pollution"
        )

        pm10 = st.number_input(
            "PM10",
            min_value=0.0,
            max_value=500.0,
            step=1.0,
            key="pm10",
            help="Dust and coarse particles"
        )

        no2 = st.number_input(
            "NO2",
            min_value=0.0,
            max_value=500.0,
            step=1.0,
            key="no2",
            help="Traffic-related gas"
        )

    with col2:

        so2 = st.number_input(
            "SO2",
            min_value=0.0,
            max_value=500.0,
            step=1.0,
            key="so2",
            help="Industrial emissions"
        )

        co = st.number_input(
            "CO",
            min_value=0.0,
            max_value=100.0,
            step=0.1,
            key="co",
            help="Carbon monoxide"
        )

        o3 = st.number_input(
            "O3",
            min_value=0.0,
            max_value=500.0,
            step=1.0,
            key="o3",
            help="Ground-level ozone"
        )

    st.subheader("🌦 Weather Conditions")

    col3, col4, col5 = st.columns(3)

    with col3:
        temperature = st.number_input(
            "🌡 Temperature (°C)",
            min_value=-10.0,
            max_value=60.0,
            step=1.0,
            key="temperature"
        )

    with col4:
        humidity = st.number_input(
            "💧 Humidity (%)",
            min_value=0.0,
            max_value=100.0,
            step=1.0,
            key="humidity"
        )

    with col5:
        windspeed = st.number_input(
            "🌬 Wind Speed (km/h)",
            min_value=0.0,
            max_value=150.0,
            step=1.0,
            key="windspeed"
        )

    if st.button("🚀 Predict AQI", width='stretch'):
        features = np.array([[
            pm25,pm10,no2,so2,co,o3,
            temperature,humidity,windspeed
        ]])
        aqi_value = predict_aqi(model, features)
        st.session_state.aqi_value = aqi_value
        aqi=aqi_value
        category = get_aqi_category(aqi_value)
        st.session_state.category = category
        color = get_color(aqi_value)
        aqi = int(aqi_value)
        st.markdown(f"""
        <div style="
        background: linear-gradient(135deg,#00FFD1,#00A3FF);
        padding:25px;
        border-radius:20px;
        text-align:center;
        color:black;
        font-weight:bold;
        animation: fadeIn 1s ease-in-out;
        box-shadow:0px 8px 30px rgba(0,0,0,0.6);
        ">
        <h1 style="font-size:50px;">{int(aqi_value)}</h1>
        <h3>{category}</h3>
        </div>

        <style>
        @keyframes fadeIn {{
            from {{opacity:0; transform:translateY(20px);}}
            to {{opacity:1; transform:translateY(0);}}
        }}
        </style>
        """, unsafe_allow_html=True)
        st.subheader("🌦 Weather Impact")

        colA, colB, colC = st.columns(3)

        with colA:
            metric_card("🌡 Temperature", temperature)
        with colB:
            metric_card("💧 Humidity", humidity)
        with colC:
            metric_card("🌬 Wind Speed", windspeed)

        col1, col2 = st.columns([1,1])
        weights = {
            "PM2.5": pm25 * 1.5,
            "PM10": pm10,
            "NO2": no2 * 1.2,
            "SO2": so2,
            "CO": co * 0.8,
            "O3": o3
        }
        main_pollutants = max(weights, key=weights.get)     
        with col1:
            st.markdown(f"""
            <div class="card" style="height:180px;">
                <h3>🤖 AI Insight</h3>
                <p style="margin-top:10px;">🌫 Main pollutant: <b>{main_pollutants}</b></p>
                <p>📊 Impact level: <b>{category}</b></p>
            </div>
            """, unsafe_allow_html=True)  
        with col2:
            analysis = ai_pollution_analysis(
                pm25, pm10, no2, so2, co, o3,
                temperature, humidity, windspeed
            )
            st.markdown(f"""
            <div style="
            background:#020617;
            padding:20px;
            border-radius:15px;
            border-left:5px solid #00FFD1;
            margin-top:10px;
            ">
            <p style="color:#00FFD1;font-weight:bold;">🤖 AI Analysis</p>
            <p style="color:white;">{analysis}</p>
            </div>
            """, unsafe_allow_html=True)

        if aqi_value <= 50:
            st.success("🟢 Good Air Quality")
        elif aqi_value <= 100:
            st.warning("🟡 Moderate Air Quality")
        elif aqi_value <= 150:
            st.warning("🟠 Unhealthy for Sensitive Groups")
        elif aqi_value <= 200:
            st.error("🔴 Unhealthy")
        elif aqi_value <= 300:
            st.error("🟣 Very Unhealthy")
        else:
            st.error("⚫ Hazardous")
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 📊 Key Metrics")

        col1, col2, col3 = st.columns(3)
        with col1:
            metric_card("PM2.5", round(pm25,2))
        with col2:
            metric_card("PM10", round(pm10,2))
        with col3:
            metric_card("NO2", round(no2,2))
        col4, col5, col6 = st.columns(3)
        with col4:
            metric_card("SO2", round(so2,2))
        with col5:
            metric_card("CO", round(co,2))
        with col6:
            metric_card("O3", round(o3,2))
        st.subheader("🧪 Pollution Contribution")
        pollutants = {
            "PM2.5": pm25,
            "PM10": pm10,
            "NO2": no2,
            "SO2": so2,
            "CO": co,
            "O3": o3
        }
        fig_pie = go.Figure(data=[go.Pie(
            labels=list(pollutants.keys()),
            values=list(pollutants.values()),
            hole=0.4
        )])

        st.plotly_chart(fig_pie, width='stretch')

        factors = []
        if pm25 > 100: factors.append("PM2.5")
        if no2 > 80: factors.append("Traffic")
        if so2 > 50: factors.append("Industrial")
        if windspeed < 5: factors.append("Low Wind")
        st.write(", ".join(factors) if factors else "No major pollution factors")

        importance = get_feature_importance(model)
        if importance is not None:
            st.subheader("🔍 Feature Importance")
            feature_names = ["PM2.5","PM10","NO2","SO2","CO","O3","Temp","Humidity","Wind"]
            df_imp = pd.DataFrame({
                "Feature": feature_names,
                "Importance": importance    
            }).sort_values(by="Importance", ascending=False)
            st.bar_chart(df_imp.set_index("Feature"))