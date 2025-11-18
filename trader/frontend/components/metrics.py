"""
Streamlit components for metrics display.
"""
import streamlit as st
from typing import Dict, Any


def metric_card(label: str, value: Any, delta: str = None, help_text: str = None):
    """Display a metric card."""
    st.metric(label=label, value=value, delta=delta, help=help_text)


def status_indicator(status: str, label: str = "Status"):
    """Display status indicator with color."""
    colors = {
        "ON": "🟢",
        "OFF": "🔴",
        "PANIC": "🟡"
    }
    
    emoji = colors.get(status, "⚪")
    st.markdown(f"### {label}: {emoji} {status}")


def signal_indicator(signal: str, confidence: float):
    """Display signal indicator with color."""
    colors = {
        "bull": "🟢",
        "bear": "🔴",
        "neutral": "⚪"
    }
    
    emoji = colors.get(signal, "⚪")
    color_map = {
        "bull": "#00ff00",
        "bear": "#ff0000",
        "neutral": "#888888"
    }
    
    color = color_map.get(signal, "#888888")
    
    st.markdown(
        f"""
        <div style='text-align: center; padding: 10px; background-color: #f0f0f0; border-radius: 5px;'>
            <h3 style='color: {color}; margin: 0;'>{emoji} {signal.upper()}</h3>
            <p style='color: black; margin: 5px 0 0 0;'>Confidence: {confidence:.2%}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def forecast_display(forecast: Dict[str, Any], title: str):
    """Display forecast information."""
    direction = forecast.get("direction", "neutral")
    confidence = forecast.get("confidence", 0.0)
    
    color_map = {
        "bull": "#00ff00",
        "bear": "#ff0000",
        "neutral": "#888888"
    }
    
    color = color_map.get(direction, "#888888")
    
    st.markdown(f"**{title}**")
    st.markdown(
        f"""
        <div style='padding: 8px; background-color: #f0f0f0; border-radius: 5px; border-left: 4px solid {color};'>
            <span style='color: {color}; font-weight: bold;'>{direction.upper()}</span>
            <span style='color: black; margin-left: 10px;'>Confidence: {confidence:.2%}</span>
        </div>
        """,
        unsafe_allow_html=True
    )


def statistics_card(stats: Dict[str, Any]):
    """Display statistics card."""
    st.markdown("### 📊 Market Statistics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        metric_card("ATR", f"{stats.get('atr', 0):.4f}")
        metric_card("Volatility", f"{stats.get('volatility', 0):.2%}")
    
    with col2:
        metric_card("Z-Score", f"{stats.get('zscore', 0):.2f}")
        metric_card("Mean Reversion", f"{stats.get('mean_reversion_score', 0):.2%}")

