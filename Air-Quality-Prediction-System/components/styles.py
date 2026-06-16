import streamlit as st

def load_styles():
    st.markdown("""
    <style>
    .card {
        background: rgba(255,255,255,0.05);
        backdrop-filter: blur(12px);
        padding: 20px;
        border-radius: 18px;
        border: 1px solid rgba(255,255,255,0.1);
        box-shadow: 0px 6px 25px rgba(0,0,0,0.5);
    }
    /* selectbox normal */

    div[data-baseweb="select"] > div{
        background:#111827 !important;
        border:1px solid rgba(255,255,255,0.12) !important;
        border-radius:16px !important;
        box-shadow:none !important;
    }

    /* selectbox focus */

    div[data-baseweb="select"] > div:focus-within{
        border:1px solid #00FFD1 !important;
        box-shadow:
            0 0 12px rgba(0,255,209,0.25) !important;
    }

    /* remove red error outline */

    [data-baseweb="select"]{
        outline:none !important;
        border:none !important;
    }

    /* select text */

    div[data-baseweb="select"] span{
        color:white !important;
    }
    </style>
    """, unsafe_allow_html=True)
