"""
System section for power and panic controls.
"""
import streamlit as st
import requests


def render_system_section(base_url: str):
    """Render system section."""
    st.header("💻 System (Power / Panic)")
    
    # System status
    st.subheader("🔹 System Status")
    
    try:
        response = requests.get(f"{base_url}/system/state", timeout=5)
        if response.status_code == 200:
            state = response.json()
            
            system_info = state.get("system", {})
            connections = state.get("connections", {})
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                status = system_info.get("status", "OFF")
                status_emoji = "🟢" if status == "ON" else "🔴"
                st.metric("System Status", f"{status_emoji} {status}")
            
            with col2:
                mode = system_info.get("mode", "MANUAL")
                st.metric("Trading Mode", mode)
            
            with col3:
                binance_status = "🟢 Connected" if connections.get("binance") else "🔴 Disconnected"
                st.metric("Binance", binance_status)
        else:
            st.error("Failed to fetch system state")
    except Exception as e:
        st.error(f"Error connecting to backend: {e}")
    
    # Power controls
    st.subheader("🔹 Power Controls")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🟢 POWER ON", type="primary", use_container_width=True):
            try:
                response = requests.post(
                    f"{base_url}/system/status",
                    params={"status": "ON"},
                    timeout=5
                )
                if response.status_code == 200:
                    st.success("✅ System powered ON")
                    st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
    
    with col2:
        if st.button("🔴 POWER OFF", type="primary", use_container_width=True):
            try:
                response = requests.post(
                    f"{base_url}/system/status",
                    params={"status": "OFF"},
                    timeout=5
                )
                if response.status_code == 200:
                    st.warning("⚠️ System powered OFF")
                    st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
    
    with col3:
        if st.button("🚨 PANIC MODE", type="primary", use_container_width=True):
            try:
                response = requests.post(f"{base_url}/system/panic", timeout=10)
                if response.status_code == 200:
                    st.error("🚨 PANIC MODE ACTIVATED")
                    st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
    
    # Emergency actions
    st.subheader("🔹 Emergency Actions")
    
    st.warning("⚠️ These actions will immediately close all positions!")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🛑 KILL SWITCH", type="primary", use_container_width=True):
            try:
                response = requests.post(f"{base_url}/trading/kill-switch", timeout=10)
                if response.status_code == 200:
                    result = response.json()
                    closed_count = result.get("closed_count", 0)
                    st.error(f"⚠️ KILL SWITCH ACTIVATED - {closed_count} positions closed")
                    st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
    
    with col2:
        if st.button("🔴 EMERGENCY STOP", type="primary", use_container_width=True):
            try:
                # Turn off system
                requests.post(
                    f"{base_url}/system/status",
                    params={"status": "OFF"},
                    timeout=5
                )
                # Activate kill switch
                requests.post(f"{base_url}/trading/kill-switch", timeout=10)
                st.error("🚨 EMERGENCY STOP ACTIVATED")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
    
    # System logs
    st.subheader("🔹 System Information")
    
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            health = response.json()
            st.json(health)
    except Exception as e:
        st.error(f"Error: {e}")

