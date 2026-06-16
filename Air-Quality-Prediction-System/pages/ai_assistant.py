import streamlit as st
from utils.groq_ai import ask_ai

def render_ai_assistant():

    st.subheader("🤖 Smart AQI Assistant")

    user_input = st.text_input("Ask about air quality, health, pollution...")

    if user_input:

        city_data = {
            "PM2.5": st.session_state.pm25,
            "PM10": st.session_state.pm10,
            "NO2": st.session_state.no2,
            "SO2": st.session_state.so2,
            "CO": st.session_state.co,
            "O3": st.session_state.o3,
            "Temperature": st.session_state.temperature,
            "Humidity": st.session_state.humidity,
            "Wind Speed": st.session_state.windspeed
        }

        try:
            with st.spinner("Thinking..."):
                response = ask_ai(user_input, city_data)

            st.markdown(f"""
            <div style="
            background:#0f172a;
            padding:15px;
            border-radius:12px;
            color:#00FFD1;
            font-family:monospace;
            ">
            🤖 {response}
            </div>
            """, unsafe_allow_html=True)

        except Exception:
            st.error("⚠️ AI service not working. Check API key.")