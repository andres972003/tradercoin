"""
Forecast models section.
"""
import streamlit as st
import requests
from pathlib import Path


def render_forecast_section(base_url: str):
    """Render forecast models section."""
    st.header("🔮 Forecast Models")
    
    # Model status
    st.subheader("🔹 Model Status")
    
    intervals = ["15m", "1h", "4h", "1d"]
    
    cols = st.columns(4)
    
    model_statuses = {}
    for i, interval in enumerate(intervals):
        with cols[i]:
            try:
                response = requests.get(
                    f"{base_url}/forecast/models/{interval}/status",
                    timeout=5
                )
                if response.status_code == 200:
                    status = response.json()
                    model_statuses[interval] = status
                    
                    loaded = status.get("loaded", False)
                    model_type = status.get("model_type", "none")
                    
                    status_color = "🟢" if loaded else "🔴"
                    st.markdown(f"##### {interval}")
                    st.markdown(f"{status_color} {model_type}")
                    st.markdown(f"Accuracy: {status.get('accuracy', 0):.2%}")
                    st.markdown(f"Horizon: {status.get('horizon', 0)}")
            except Exception as e:
                st.error(f"Error fetching {interval} status: {e}")
    
    # Upload models
    st.subheader("🔹 Upload Model")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        interval = st.selectbox("Interval", intervals)
        uploaded_file = st.file_uploader("Choose model file (.pkl)", type=['pkl', 'onnx'])
    
    with col2:
        st.write("")  # Spacing
        if st.button("Upload Model", type="primary"):
            if uploaded_file:
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    response = requests.post(
                        f"{base_url}/forecast/models/upload/{interval}",
                        files=files,
                        timeout=30
                    )
                    if response.status_code == 200:
                        result = response.json()
                        if result.get("success"):
                            st.success("✅ Model uploaded successfully")
                            st.rerun()
                        else:
                            st.error("❌ Failed to load model")
                    else:
                        st.error("Failed to upload model")
                except Exception as e:
                    st.error(f"Error: {e}")
            else:
                st.warning("Please select a file")
    
    # List available models
    st.subheader("🔹 Available Models")
    
    try:
        response = requests.get(f"{base_url}/forecast/models/list", timeout=5)
        if response.status_code == 200:
            models = response.json()
            if models:
                for model_path in models:
                    st.code(model_path)
            else:
                st.info("No models available in models directory")
        else:
            st.error("Failed to list models")
    except Exception as e:
        st.error(f"Error: {e}")
    
    # Forecast details
    st.subheader("🔹 Current Forecasts")
    
    try:
        response = requests.get(f"{base_url}/forecast/all", timeout=10)
        if response.status_code == 200:
            forecasts = response.json()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("##### Fast Forecasts")
                
                fast_15m = forecasts.get("fast_15m", {})
                if fast_15m:
                    st.json(fast_15m)
                
                fast_1h = forecasts.get("fast_1h", {})
                if fast_1h:
                    st.json(fast_1h)
            
            with col2:
                st.markdown("##### Slow Forecasts")
                
                slow_4h = forecasts.get("slow_4h", {})
                if slow_4h:
                    st.json(slow_4h)
                
                slow_1d = forecasts.get("slow_1d", {})
                if slow_1d:
                    st.json(slow_1d)
        else:
            st.error("Failed to fetch forecasts")
    except Exception as e:
        st.error(f"Error: {e}")

