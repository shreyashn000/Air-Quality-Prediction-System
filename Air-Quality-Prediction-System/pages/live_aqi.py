import streamlit as st
import pandas as pd
import os

from utils.api import (
    get_real_aqi,
    search_city
)
from utils.helpers import (
    get_aqi_category
)

def render_live_aqi(
    get_cached_weather,
    detect_city,
    location,
    get_alert_message,
    save_aqi_history,
    generate_forecast
):

    if st.checkbox("🔄 Auto Refresh"):
        st.rerun()

    st.subheader("Live Air Quality")
    col1, col2 = st.columns([1,2])

    with col1:
        detect_btn = st.button(
            "📍 Detect My AQI"
        )
    if detect_btn:
        city_name = detect_city()
        if city_name and city_name != "Unknown":
            results = search_city(city_name)
            if results:
                city = results[0]
                st.session_state.selected_city = city["name"]
                st.session_state.lat = city["lat"]
                st.session_state.lon = city["lon"]
                st.success(
                    f"📍 Detected: {city['name']}"
                )
            else:
                st.error(
                    "Could not find city AQI"
                )

    search_query = st.text_input(
        "🔍 Search City",
        placeholder="Type city like Mumbai, Delhi..."
    )

    if search_query:
        cities = search_city(search_query)
        if cities:
            city_options = list(dict.fromkeys([c["name"] for c in cities]))
            selected_option = st.selectbox(
                f"Found {len(city_options)} cities",
                city_options,
                index=0,
                key="city_select"
            )
            selected_city = next((c for c in cities if c["name"] == selected_option), None)
            if selected_city:

                st.session_state.selected_city = (
                    selected_city["name"]
                )

                st.session_state.lat = (
                    selected_city["lat"]
                )

                st.session_state.lon = (
                    selected_city["lon"]
                )

        else:
            st.warning("No cities found")

    if st.session_state.get("selected_city"):

        display_city = st.session_state.selected_city
        lat = st.session_state.lat
        lon = st.session_state.lon

        loading_box = st.empty()

        loading_box.markdown("""
        <div class="card" style="
        text-align:center;
        padding:30px;
        ">
        <h2>🌍 Fetching Live AQI...</h2>
        <p>Please wait</p>
        </div>
        """, unsafe_allow_html=True)

        data = get_real_aqi(lat, lon)
        weather = get_cached_weather(lat, lon)

        loading_box.empty()

        if data and "aqi" in data:
            aqi = int(data["aqi"])
            alert_title, alert_text = get_alert_message(aqi)
            save_aqi_history(
                display_city,
                aqi,
                weather.get("temp")
            )
            def get_aqi_bg(aqi):
                if aqi <= 50: return "#00e400"
                elif aqi <= 100: return "#ffff00"
                elif aqi <= 150: return "#ff7e00"
                elif aqi <= 200: return "#ff0000"
                elif aqi <= 300: return "#8f3f97"
                else: return "#7e0023"

            bg = get_aqi_bg(aqi)

            st.markdown(f"""
            <div style="
            background: linear-gradient(
            135deg,
            {bg},
            #0f172a
            );
            padding:35px;
            border-radius:30px;
            text-align:center;
            color:white;
            box-shadow:0px 10px 40px rgba(0,0,0,0.5);
            margin-top:20px;
            border:1px solid rgba(255,255,255,0.08);
            ">

            <h2 style="
            font-size:30px;
            margin-bottom:10px;
            ">
            📍 {display_city}
            </h2>

            <h1 style="
            font-size:90px;
            margin:10px 0;
            font-weight:700;
            ">
            {aqi}
            </h1>

            <h3 style="
            font-size:28px;
            opacity:0.9;
            ">
            {get_aqi_category(aqi)}
            </h3>

            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
            <div style="
            background: rgba(255,255,255,0.05);
            padding:20px;
            border-radius:20px;
            margin-top:20px;
            border-left:6px solid #00FFD1;
            ">

            <h3>
            🚨 AQI Alert
            </h3>

            <h4>
            {alert_title}
            </h4>

            <p style="font-size:18px;">
            {alert_text}
            </p>

            </div>
            """, unsafe_allow_html=True)

            st.progress(min(aqi / 500, 1.0))
            def metric(title, value):

                with st.container(border=False):
                    st.markdown("""
                    <div class="card">
                    """, unsafe_allow_html=True)

                    st.markdown(
                        f"""
                        <h4 style="
                            color:#00FFD1;
                            text-align:center;
                            margin-bottom:10px;
                        ">
                        {title}
                        </h4>
                        """,
                        unsafe_allow_html=True
                    )

                    st.markdown(
                        f"""
                        <h2 style="
                            text-align:center;
                            color:white;
                            margin:0;
                            font-size:40px;
                        ">
                        {value}
                        </h2>
                        """,
                        unsafe_allow_html=True
                    )

                    st.markdown("</div>", unsafe_allow_html=True)

            col1, col2, col3 = st.columns(3)

            with col1:
                metric("PM2.5", data["pm25"])
            with col2:
                metric("PM10", data["pm10"])
            with col3:
                metric("NO2", data["no2"])

            col4, col5, col6 = st.columns(3)

            with col4:
                metric("🌡 Temperature", weather["temp"])
            with col5:
                metric("💧 Humidity", weather["humidity"])
            with col6:
                metric("🌬 Wind", weather["wind"])

            st.markdown(f"""
            <div style="
            background:#020617;
            padding:20px;
            border-radius:15px;
            border-left:5px solid #00FFD1;
            margin-top:20px;
            ">
            <b>🤖 Insight:</b><br>
            Air quality is <b>{get_aqi_category(aqi)}</b>. 
            Sensitive people should take precautions.
            </div>
            """, unsafe_allow_html=True)

            st.markdown("## 📈 AQI Trend History")

            history_file = "aqi_history.csv"

            if os.path.exists(history_file):

                history_df = pd.read_csv(
                    history_file
                )

                city_history = history_df[
                    history_df["city"] == display_city
                ]

                city_history = city_history.tail(20)

                if not city_history.empty:

                    city_history["time"] = pd.to_datetime(
                        city_history["time"]
                    )

                    city_history = city_history.set_index(
                        "time"
                    )

                    st.line_chart(
                        city_history["aqi"]
                    )

                    st.caption(
                        "Recent AQI trend"
                    )
            st.markdown("## 🔮 AQI Forecast")

            forecast_df = generate_forecast(
                aqi,
                weather.get("temp", 30),
                weather.get("humidity", 50),
                weather.get("wind", 10)
            )


            st.line_chart(
                forecast_df.set_index("Hour")
            )

            for _, row in forecast_df.iterrows():
                with st.container():
                    st.markdown("""
                    <div class="card">
                    """, unsafe_allow_html=True)

                    st.subheader(row["Hour"])

                    st.markdown(
                            f"""
                            <h1 style="
                            color:#00FFD1;
                            text-align:center;
                            margin:0;
                            ">
                            {row['AQI']}
                            </h1>
                            """,
                            unsafe_allow_html=True
                        )

                    st.markdown(
                            "</div>",
                            unsafe_allow_html=True
                        )
        else:
            st.warning(f"⚠️ AQI not available for {display_city}")