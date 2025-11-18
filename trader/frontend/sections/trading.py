"""
Trading engine section.
"""
import streamlit as st
from typing import Dict, Any
import requests
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


def render_trading_section(base_url: str):
    """Render trading engine section."""
    st.header("⚙️ Trading Engine")
    
    # Generate signal
    st.subheader("🔹 Signal Generation")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        if st.button("Generate Signal", type="primary"):
            try:
                response = requests.post(f"{base_url}/trading/signal", timeout=10)
                if response.status_code == 200:
                    signal_data = response.json()
                    st.success(f"Signal: {signal_data.get('signal', 'neutral').upper()}")
                    st.json(signal_data)
                else:
                    st.error("Failed to generate signal")
            except Exception as e:
                st.error(f"Error: {e}")
    
    # Manual order placement
    st.subheader("🔹 Manual Order")
    
    order_type = st.radio("Order Type", ["Long", "Short"], horizontal=True)
    size = st.number_input("Size", min_value=0.01, value=1.0, step=0.01)
    
    col1, col2 = st.columns(2)
    with col1:
        stop_loss = st.number_input("Stop Loss", min_value=0.0, value=0.0, step=0.01)
    with col2:
        take_profit = st.number_input("Take Profit", min_value=0.0, value=0.0, step=0.01)
    
    if st.button("Place Order", type="primary"):
        try:
            order_data = {
                "size": size,
                "entry_price": None,
                "stop_loss": stop_loss if stop_loss > 0 else None,
                "take_profit": take_profit if take_profit > 0 else None
            }
            
            endpoint = f"{base_url}/trading/open/{order_type.lower()}"
            response = requests.post(endpoint, json=order_data, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    st.success(f"Order placed successfully: {result.get('position_id')}")
                else:
                    st.error(f"Order failed: {result.get('error')}")
            else:
                st.error("Failed to place order")
        except Exception as e:
            st.error(f"Error: {e}")
    
    # Active positions
    st.subheader("🔹 Active Positions")
    
    try:
        response = requests.get(f"{base_url}/trading/positions", timeout=5)
        if response.status_code == 200:
            positions_data = response.json()
            active_positions = positions_data.get("active", [])
            
            if active_positions:
                from frontend.components.charts import position_table
                position_table(active_positions, "Active Positions")
                
                # Position actions
                st.markdown("#### Position Actions")
                
                for pos in active_positions:
                    pos_id = pos.get("id")
                    with st.expander(f"Position {pos_id}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            if st.button(f"Close {pos_id}", key=f"close_{pos_id}"):
                                try:
                                    close_response = requests.post(
                                        f"{base_url}/trading/close/{pos_id}",
                                        params={"reason": "manual"},
                                        timeout=10
                                    )
                                    if close_response.status_code == 200:
                                        st.success("Position closed")
                                        st.rerun()
                                except Exception as e:
                                    st.error(f"Error: {e}")
                        
                        with col2:
                            # Get recommendation
                            if st.button(f"Get Recommendation {pos_id}", key=f"rec_{pos_id}"):
                                try:
                                    rec_response = requests.get(
                                        f"{base_url}/trading/recommendation/{pos_id}",
                                        timeout=5
                                    )
                                    if rec_response.status_code == 200:
                                        rec_data = rec_response.json()
                                        st.info(f"Recommendation: {rec_data.get('recommendation')}")
                                except Exception as e:
                                    st.error(f"Error: {e}")
            else:
                st.info("No active positions")
    except Exception as e:
        st.error(f"Error fetching positions: {e}")
    
    # Closed positions
    st.subheader("🔹 Closed Positions")
    
    try:
        response = requests.get(f"{base_url}/trading/positions", timeout=5)
        if response.status_code == 200:
            positions_data = response.json()
            closed_positions = positions_data.get("closed", [])[-20:]  # Last 20
            
            if closed_positions:
                from frontend.components.charts import position_table
                position_table(closed_positions, "Closed Positions")
            else:
                st.info("No closed positions")
    except Exception as e:
        st.error(f"Error fetching closed positions: {e}")

