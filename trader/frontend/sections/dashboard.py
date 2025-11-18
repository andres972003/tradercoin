"""
Dashboard section for main metrics and overview.
"""
import streamlit as st
from typing import Dict, Any
import requests
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


def render_dashboard_section(base_url: str):
    """Render dashboard section with main metrics."""
    st.header("📊 Dashboard")
    
    # Fetch state
    try:
        response = requests.get(f"{base_url}/system/state", timeout=5)
        if response.status_code == 200:
            state = response.json()
        else:
            st.error("Failed to fetch system state")
            return
    except Exception as e:
        st.error(f"Error connecting to backend: {e}")
        st.info("Make sure the FastAPI backend is running on port 8000")
        return
    
    # Main metrics
    st.subheader("🔹 Main Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        from frontend.components.metrics import status_indicator
        system_status = state.get("system", {}).get("status", "OFF")
        status_indicator(system_status, "System")
    
    with col2:
        from frontend.components.metrics import signal_indicator
        signal = state.get("signal", {}).get("current", "neutral")
        confidence = state.get("signal", {}).get("confidence", 0.0)
        signal_indicator(signal, confidence)
    
    with col3:
        from frontend.components.metrics import metric_card
        pnl_total = state.get("trading", {}).get("pnl_total", 0.0)
        metric_card("Total PnL", f"{pnl_total:.2f} USDT")
    
    with col4:
        capital = state.get("trading", {}).get("capital_available", 0.0)
        metric_card("Capital", f"{capital:.2f} USDT")
    
    # Forecasts
    st.subheader("🔹 Forecasts")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Fast Forecasts")
        forecast = state.get("forecast", {})
        
        fast_15m = forecast.get("fast_15m", {})
        fast_1h = forecast.get("fast_1h", {})
        
        from frontend.components.metrics import forecast_display
        if fast_15m:
            forecast_display(fast_15m, "15m Forecast")
        if fast_1h:
            forecast_display(fast_1h, "1h Forecast")
    
    with col2:
        st.markdown("#### Slow Forecasts")
        
        slow_4h = forecast.get("slow_4h", {})
        slow_1d = forecast.get("slow_1d", {})
        
        if slow_4h:
            forecast_display(slow_4h, "4h Forecast")
        if slow_1d:
            forecast_display(slow_1d, "1D Forecast")
    
    # Statistics
    st.subheader("🔹 Market Statistics")
    
    stats = state.get("statistics", {})
    from frontend.components.metrics import statistics_card
    statistics_card(stats)
    
    # Real-time price chart
    st.subheader("🔹 Real-Time Price Chart")
    
    try:
        # Fetch klines for chart
        klines_response = requests.get(f"{base_url}/market-data/klines/15m", params={"limit": 200}, timeout=10)
        if klines_response.status_code == 200:
            klines = klines_response.json()
            
            # Fetch positions for overlay
            positions_response = requests.get(f"{base_url}/trading/positions", timeout=5)
            positions = []
            if positions_response.status_code == 200:
                positions_data = positions_response.json()
                positions = positions_data.get("active", [])
            
            # Fetch forecasts
            forecasts = state.get("forecast", {})
            
            # Display chart
            from frontend.components.charts import price_chart
            price_chart(klines, positions, forecasts)
        else:
            st.warning("Unable to load chart data")
    except Exception as e:
        st.error(f"Error loading chart: {e}")
    
    # Current price
    st.subheader("🔹 Current Price")
    
    try:
        price_response = requests.get(f"{base_url}/market-data/price", timeout=5)
        if price_response.status_code == 200:
            price_data = price_response.json()
            current_price = price_data.get("price", 0)
            st.metric("LTC/USDT", f"{current_price:.4f} USDT")
    except Exception as e:
        st.error(f"Error fetching price: {e}")

