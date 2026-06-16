import streamlit as st

from utils.api import (
    search_city,
    get_real_aqi
)
from utils.helpers import (
    get_aqi_category
)

def render_compare(
    get_cached_weather
):
    
    st.subheader("⚖️ Compare Cities")

    city_input1 = st.text_input(
        "Search First City",
        placeholder="Mumbai"
    )

    city_input2 = st.text_input(
        "Search Second City",
        placeholder="Delhi"
    )

    city1 = None
    city2 = None

    col1, col2 = st.columns(2)

    with col1:
        if city_input1:
            results1 = search_city(city_input1)
            if results1:
                options1 = list(
                    dict.fromkeys(
                        [c["name"] for c in results1]
                    )
                )
                city1 = st.selectbox(
                    "Select First City",
                    options1,
                    key="city1"
                )

    with col2:
        if city_input2:
            results2 = search_city(city_input2)
            if results2:
                options2 = list(
                    dict.fromkeys(
                        [c["name"] for c in results2]
                    )
                )

                city2 = st.selectbox(
                    "Select Second City",
                    options2,
                    key="city2"
                )

    if city1 and city2:

        city1_obj = next(
            c for c in results1
            if c["name"] == city1
        )

        city2_obj = next(
            c for c in results2
            if c["name"] == city2
        )

        aqi1 = get_real_aqi(
            city1_obj["lat"],
            city1_obj["lon"]
        )

        aqi2 = get_real_aqi(
            city2_obj["lat"],
            city2_obj["lon"]
        )

        weather1 = get_cached_weather(
            city1_obj["lat"],
            city1_obj["lon"]
        )

        weather2 = get_cached_weather(
            city2_obj["lat"],
            city2_obj["lon"]
        )

        st.markdown("## ⚖️ City Comparison")

        aqi1_value = int(aqi1["aqi"])
        aqi2_value = int(aqi2["aqi"])

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"""
            <div class="card">

            <h2 style="text-align:center;color:#00FFD1;">
            {city1}
            </h2>

            <hr>

            <h3>🌫 AQI: {aqi1_value}</h3>
            <h3>🌡 Temperature: {weather1.get("temp")}°C</h3>
            <h3>💧 Humidity: {weather1.get("humidity")}%</h3>
            <h3>🌬 Wind: {weather1.get("wind")}</h3>

            <h3>
            🩺 Status:
            {get_aqi_category(aqi1_value)}
            </h3>

            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="card">

            <h2 style="text-align:center;color:#00FFD1;">
            {city2}
            </h2>

            <hr>

            <h3>🌫 AQI: {aqi2_value}</h3>
            <h3>🌡 Temperature: {weather2.get("temp")}°C</h3>
            <h3>💧 Humidity: {weather2.get("humidity")}%</h3>
            <h3>🌬 Wind: {weather2.get("wind")}</h3>

            <h3>
            🩺 Status:
            {get_aqi_category(aqi2_value)}
            </h3>

            </div>
            """, unsafe_allow_html=True)

        st.markdown("## 🏆 Comparison Result")

        better_city = city1 if aqi1_value < aqi2_value else city2
        worse_city = city2 if aqi1_value < aqi2_value else city1

        hotter_city = (
            city1
            if weather1.get("temp") > weather2.get("temp")
            else city2
        )

        colA, colB, colC = st.columns(3)

        with colA:
            st.success(
                f"🟢 Better Air: {better_city}"
            )

        with colB:
            st.error(
                f"🔴 Worse Air: {worse_city}"
            )

        with colC:
            st.warning(
                f"🔥 Hotter City: {hotter_city}"
            )