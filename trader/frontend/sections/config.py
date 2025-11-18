"""
Configuration section.
"""
import streamlit as st
import requests


def render_config_section(base_url: str):
    """Render configuration section."""
    st.header("⚙️ Configurations")
    
    # System controls
    st.subheader("🔹 System Controls")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### System Status")
        status = st.selectbox("Status", ["ON", "OFF", "PANIC"], index=0)
        if st.button("Update Status"):
            try:
                response = requests.post(
                    f"{base_url}/system/status",
                    params={"status": status},
                    timeout=5
                )
                if response.status_code == 200:
                    st.success(f"Status updated to {status}")
                else:
                    st.error("Failed to update status")
            except Exception as e:
                st.error(f"Error: {e}")
    
    with col2:
        st.markdown("##### Trading Mode")
        mode = st.selectbox("Mode", ["MANUAL", "AUTO"], index=0)
        if st.button("Update Mode"):
            try:
                response = requests.post(
                    f"{base_url}/system/mode",
                    params={"mode": mode},
                    timeout=5
                )
                if response.status_code == 200:
                    st.success(f"Mode updated to {mode}")
                else:
                    st.error("Failed to update mode")
            except Exception as e:
                st.error(f"Error: {e}")
    
    # Trading parameters
    st.subheader("🔹 Trading Parameters")
    
    try:
        response = requests.get(f"{base_url}/system/config", timeout=5)
        if response.status_code == 200:
            config = response.json()
            trading_config = config.get("trading", {})
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                base_size = st.number_input(
                    "Base Size",
                    min_value=0.01,
                    value=trading_config.get("base_size", 1.0),
                    step=0.01
                )
                if st.button("Update Base Size"):
                    requests.post(
                        f"{base_url}/system/config",
                        json={"section": "trading", "key": "base_size", "value": base_size},
                        timeout=5
                    )
                    st.success("Base size updated")
            
            with col2:
                max_risk = st.number_input(
                    "Max Risk",
                    min_value=0.0,
                    max_value=1.0,
                    value=trading_config.get("max_risk", 0.02),
                    step=0.001,
                    format="%.3f"
                )
                if st.button("Update Max Risk"):
                    requests.post(
                        f"{base_url}/system/config",
                        json={"section": "trading", "key": "max_risk", "value": max_risk},
                        timeout=5
                    )
                    st.success("Max risk updated")
            
            with col3:
                daily_loss_limit = st.number_input(
                    "Daily Loss Limit",
                    min_value=0.0,
                    max_value=1.0,
                    value=trading_config.get("daily_loss_limit", 0.05),
                    step=0.001,
                    format="%.3f"
                )
                if st.button("Update Daily Loss Limit"):
                    requests.post(
                        f"{base_url}/system/config",
                        json={"section": "trading", "key": "daily_loss_limit", "value": daily_loss_limit},
                        timeout=5
                    )
                    st.success("Daily loss limit updated")
        else:
            st.error("Failed to load configuration")
    except Exception as e:
        st.error(f"Error: {e}")
    
    # Binance configuration
    st.subheader("🔹 Binance Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        api_key = st.text_input("API Key", type="password")
    
    with col2:
        api_secret = st.text_input("API Secret", type="password")
    
    if st.button("Validate & Save Credentials"):
        if api_key and api_secret:
            try:
                response = requests.post(
                    f"{base_url}/system/binance/validate",
                    json={"api_key": api_key, "api_secret": api_secret},
                    timeout=10
                )
                if response.status_code == 200:
                    result = response.json()
                    if result.get("valid"):
                        st.success("✅ Credentials validated and saved")
                    else:
                        st.error("❌ Invalid credentials")
                else:
                    st.error("Failed to validate credentials")
            except Exception as e:
                st.error(f"Error: {e}")
        else:
            st.warning("Please enter both API Key and API Secret")
    
    # Panic button
    st.subheader("🔹 Emergency Controls")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🛑 KILL SWITCH", type="primary", use_container_width=True):
            try:
                response = requests.post(f"{base_url}/trading/kill-switch", timeout=10)
                if response.status_code == 200:
                    st.error("⚠️ KILL SWITCH ACTIVATED - All positions closed")
                else:
                    st.error("Failed to activate kill switch")
            except Exception as e:
                st.error(f"Error: {e}")
    
    with col2:
        if st.button("🚨 PANIC MODE", type="primary", use_container_width=True):
            try:
                response = requests.post(f"{base_url}/system/panic", timeout=10)
                if response.status_code == 200:
                    st.error("⚠️ PANIC MODE ACTIVATED")
                else:
                    st.error("Failed to activate panic mode")
            except Exception as e:
                st.error(f"Error: {e}")

