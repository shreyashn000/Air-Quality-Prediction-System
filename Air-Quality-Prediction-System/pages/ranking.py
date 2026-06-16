import streamlit as st
import pandas as pd


def render_ranking(
    get_cached_city_aqi,
    get_cached_weather
):

    st.subheader("🏆 Real-Time AQI Ranking (India)")
    st.markdown("""
    <h3 style="color:#00FFD1;text-align:center;">
    🏆 National AQI Leaderboard
    </h3>
    """, unsafe_allow_html=True)
    with st.spinner("Fetching accurate AQI..."):
        df = get_cached_city_aqi()
    needed_rows = pd.concat([
        df.head(10),
        df.tail(10),
    ]).drop_duplicates(subset=["City"])

    for idx in needed_rows.index:
        lat = df.loc[idx, "lat"]
        lon = df.loc[idx, "lon"]

        weather = get_cached_weather(lat, lon)
        df.loc[idx, "Temperature"] = weather.get("temp")
    if df.empty:
        st.error("⚠️ No AQI data available right now. Try again later.")
        st.stop()
    worst = df.iloc[0]
    best = df.iloc[-1]
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
            <div class="card">
            <h2 style="color:red;">🔴 Most Polluted</h2>
            <h3>{worst['City']} - AQI {worst['AQI']}</h3>
            </div>
            """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
            <div class="card">
            <h2 style="color:green;">🟢 Cleanest</h2>
            <h3>{best['City']} - AQI {best['AQI']}</h3>
            </div>
            """, unsafe_allow_html=True)
        
    col1, col2 = st.columns(2)
    temp_df = df.dropna(subset=["Temperature"])

    if not temp_df.empty:
        hottest = temp_df.sort_values(
            by="Temperature",
            ascending=False
        ).iloc[0]

    with col1:
        st.markdown(f"""
        <div class="card">
        <h2 style="color:orange;">🔥 Hottest</h2>
        <h3>{hottest['City']} - {hottest['Temperature']}°C</h3>
        </div>
        """, unsafe_allow_html=True)

    coolest = temp_df.sort_values(
        by="Temperature",
        ascending=True
    ).iloc[0]

    with col2:
        st.markdown(f"""
        <div class="card">
        <h2 style="color:#00A3FF;">❄️ Coolest</h2>
        <h3>{coolest['City']} - {coolest['Temperature']}°C</h3>
        </div>
        """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Top 10 Most Polluted")
        st.dataframe(df.head(10), width='stretch')

    with col2:
        st.subheader("Top 10 Cleanest")
        st.dataframe(df.tail(10).sort_values(by="AQI"), width='stretch')

    st.subheader("🌡 Temperature Extremes")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🔥 Hottest Cities")
        st.dataframe(df.sort_values(by="Temperature", ascending=False).head(10),
                    width='stretch')

    with col2:
        st.markdown("### ❄️ Coolest Cities")
        st.dataframe(df.sort_values(by="Temperature", ascending=True).head(10),
                    width='stretch')