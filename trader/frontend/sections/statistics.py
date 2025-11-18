"""
Statistics section.
"""
import streamlit as st
import requests
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


def render_statistics_section(base_url: str):
    """Render statistics section."""
    st.header("📈 Statistics")
    
    # Get all statistics
    try:
        response = requests.get(f"{base_url}/statistics/all", timeout=5)
        if response.status_code == 200:
            stats = response.json()
            
            # Remove validation from main stats
            validation = stats.pop("validation", {})
            
            # Display statistics
            from frontend.components.charts import statistics_table
            statistics_table(stats)
            
            # Validation warnings
            if validation and validation.get("warnings"):
                st.warning("⚠️ Statistical Warnings:")
                for warning in validation.get("warnings", []):
                    st.warning(f"- {warning}")
            
            # Individual statistics
            st.subheader("🔹 Individual Statistics")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("##### ATR (Average True Range)")
                st.metric("ATR", f"{stats.get('atr', 0):.4f}")
                
                st.markdown("##### Volatility")
                volatility = stats.get('volatility', 0)
                st.metric("Volatility", f"{volatility:.2%}")
                
                if volatility > 0.1:
                    st.error("⚠️ High volatility detected!")
            
            with col2:
                st.markdown("##### Z-Score")
                zscore = stats.get('zscore', 0)
                st.metric("Z-Score", f"{zscore:.2f}")
                
                if abs(zscore) > 2:
                    st.warning(f"⚠️ Extreme Z-score: {zscore:.2f}")
                
                st.markdown("##### Mean Reversion Score")
                mr_score = stats.get('mean_reversion_score', 0)
                st.metric("Mean Reversion", f"{mr_score:.2%}")
                
                if mr_score > 0.8:
                    st.warning("⚠️ High mean reversion probability")
        else:
            st.error("Failed to fetch statistics")
    except Exception as e:
        st.error(f"Error connecting to backend: {e}")

