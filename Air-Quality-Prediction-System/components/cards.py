import streamlit as st

def metric_card(title, value):
            st.markdown(f"""
            <div class="card">
                <h4 style="color:#00FFD1">{title}</h4>
                <h2>{value}</h2>
            </div>
            """, unsafe_allow_html=True)