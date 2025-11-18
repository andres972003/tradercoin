"""
Streamlit main application.
"""
import streamlit as st
import requests
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Page configuration
st.set_page_config(
    page_title="Trader Coin - Trading Terminal",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        padding-top: 2rem;
    }
    .stButton>button {
        background-color: white;
        color: black;
        border: 1px solid #ccc;
        border-radius: 5px;
    }
    .stButton>button:hover {
        background-color: #f0f0f0;
        border-color: #666;
    }
    h1, h2, h3, h4, h5, h6 {
        color: black;
    }
    .metric {
        color: black;
    }
</style>
""", unsafe_allow_html=True)

# Configuration
BASE_URL = "http://localhost:8000"

# Sidebar navigation
st.sidebar.title("📈 Trader Coin")
st.sidebar.markdown("### Trading Terminal")

# Navigation menu
page = st.sidebar.selectbox(
    "Navigate to",
    [
        "Dashboard",
        "Trading Engine",
        "Statistics",
        "Configurations",
        "Forecast Models",
        "System (Power / Panic)"
    ]
)

# Connection status
st.sidebar.markdown("---")
st.sidebar.markdown("### Connection Status")

try:
    response = requests.get(f"{BASE_URL}/health", timeout=2)
    if response.status_code == 200:
        st.sidebar.success("✅ Backend Connected")
    else:
        st.sidebar.error("❌ Backend Error")
except:
    st.sidebar.error("❌ Backend Disconnected")
    st.sidebar.info("Make sure FastAPI is running on port 8000")

# Main content area
if page == "Dashboard":
    from frontend.sections.dashboard import render_dashboard_section
    render_dashboard_section(BASE_URL)

elif page == "Trading Engine":
    from frontend.sections.trading import render_trading_section
    render_trading_section(BASE_URL)

elif page == "Statistics":
    from frontend.sections.statistics import render_statistics_section
    render_statistics_section(BASE_URL)

elif page == "Configurations":
    from frontend.sections.config import render_config_section
    render_config_section(BASE_URL)

elif page == "Forecast Models":
    from frontend.sections.forecast import render_forecast_section
    render_forecast_section(BASE_URL)

elif page == "System (Power / Panic)":
    from frontend.sections.system import render_system_section
    render_system_section(BASE_URL)

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("**Trader Coin v1.0.0**")
st.sidebar.markdown("Multi-forecast trading algorithm")

