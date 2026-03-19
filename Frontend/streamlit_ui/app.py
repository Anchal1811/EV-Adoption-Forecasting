import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import os
from dotenv import load_dotenv

# --- INITIAL CONFIG ---
load_dotenv()
st.set_page_config(page_title="EV Intelligence Hub", layout="wide", page_icon="⚡")
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

# --- CUSTOM THEME (Modern Dark Mode) ---
st.markdown("""
    <style>
    [data-testid="stSidebar"] { background-color: #111b21; }
    .stMetric { 
        background-color: #1e293b; 
        padding: 20px; 
        border-radius: 12px; 
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
    }
    </style>
    """, unsafe_allow_html=True) # FIXED: changed unsafe_ok to unsafe_allow_html

# --- SIDEBAR NAVIGATION ---
with st.sidebar:
    st.title("⚡ EV Control")
    st.markdown("---")
    menu = st.radio("Navigation", ["Analytics Dashboard", "AI Specialist", "System Status"], index=0)
    st.markdown("---")
    st.write(f"📡 Backend: {BACKEND_URL}")

# --- 1. ANALYTICS DASHBOARD ---
if menu == "Analytics Dashboard":
    st.title("📊 Energy Forecasting Dashboard")
    
    # Summary Metrics
    m1, m2, m3 = st.columns(3)
    
    try:
        response = requests.get(f"{BACKEND_URL}/api/v1/forecast", timeout=5)
        if response.status_code == 200:
            forecast_data = response.json().get("forecast", [])
            
            m1.metric("Current State", "Optimal", "Healthy")
            m2.metric("Next Step Forecast", f"{forecast_data[0]} kWh")
            m3.metric("System Load", "Normal")

            # Elegant Charting
            st.markdown("### 📈 Consumption Trend Prediction")
            df_chart = pd.DataFrame({
                "Timeline": [f"T+{i+1} hr" for i in range(len(forecast_data))],
                "Energy (kWh)": forecast_data
            })
            fig = px.area(df_chart, x="Timeline", y="Energy (kWh)", 
                          color_discrete_sequence=['#3b82f6'], template="plotly_dark")
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, use_container_width=True)
            
        else:
            st.warning("Backend is active but couldn't generate forecast data.")
    except Exception:
        st.error("🚨 Backend Offline: Please start your FastAPI server.")

# --- 2. AI SPECIALIST (The Chatbot) ---
elif menu == "AI Specialist":
    st.title("🤖 Gemini EV Consultant")
    st.caption("Advanced AI support for battery, range, and charging optimizations.")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Render History
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Ask a question (e.g., 'How to optimize charging for battery health?')"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.spinner("Consulting Gemini AI..."):
            try:
                res = requests.post(f"{BACKEND_URL}/api/v1/chatbot", json={"message": prompt})
                if res.status_code == 200:
                    answer = res.json().get("reply")
                    with st.chat_message("assistant"):
                        st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                elif res.status_code == 429:
                    st.error("Rate limit hit. Please wait 60 seconds.")
                else:
                    st.error(f"Error: {res.json().get('detail')}")
            except Exception:
                st.error("Connection failed. Is the backend running?")

# --- 3. SYSTEM STATUS ---
else:
    st.title("⚙️ System Configuration")
    st.json({
        "Backend URL": BACKEND_URL,
        "Streamlit Version": st.__version__,
        "AI Model": "Gemini 1.5 Flash (Free Tier)",
        "Database": "SQLAlchemy + SQLite"
    })
    if st.button("Reset Chat Session"):
        st.session_state.messages = []
        st.rerun()