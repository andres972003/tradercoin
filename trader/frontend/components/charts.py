"""
Streamlit components for charts.
"""
import streamlit as st
import plotly.graph_objects as go
from typing import List, Dict, Any
import pandas as pd


def price_chart(
    klines: List[Dict[str, Any]],
    positions: List[Dict[str, Any]] = None,
    forecasts: Dict[str, Any] = None
):
    """Display price chart with positions and forecasts."""
    if not klines:
        st.warning("No data available for chart")
        return
    
    # Prepare data
    df = pd.DataFrame(klines)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Create candlestick chart
    fig = go.Figure(data=[go.Candlestick(
        x=df['timestamp'],
        open=df['open'],
        high=df['high'],
        low=df['low'],
        close=df['close'],
        name='Price'
    )])
    
    # Add positions
    if positions:
        for pos in positions:
            entry_price = pos.get('entry_price', 0)
            position_type = pos.get('type', 'long')
            color = 'green' if position_type == 'long' else 'red'
            
            # Entry line
            fig.add_trace(go.Scatter(
                x=[df['timestamp'].min(), df['timestamp'].max()],
                y=[entry_price, entry_price],
                mode='lines',
                name=f'Entry {pos.get("id", "")}',
                line=dict(color=color, width=2, dash='dash')
            ))
            
            # Stop loss
            if pos.get('stop_loss'):
                fig.add_trace(go.Scatter(
                    x=[df['timestamp'].min(), df['timestamp'].max()],
                    y=[pos['stop_loss'], pos['stop_loss']],
                    mode='lines',
                    name=f'SL {pos.get("id", "")}',
                    line=dict(color='red', width=1, dash='dot')
                ))
            
            # Take profit
            if pos.get('take_profit'):
                fig.add_trace(go.Scatter(
                    x=[df['timestamp'].min(), df['timestamp'].max()],
                    y=[pos['take_profit'], pos['take_profit']],
                    mode='lines',
                    name=f'TP {pos.get("id", "")}',
                    line=dict(color='green', width=1, dash='dot')
                ))
    
    # Add forecast indicators
    if forecasts:
        current_price = df['close'].iloc[-1] if len(df) > 0 else 0
        
        # Fast forecast
        fast_forecast = forecasts.get('fast_15m') or forecasts.get('fast_1h')
        if fast_forecast:
            direction = fast_forecast.get('direction', 'neutral')
            if direction == 'bull':
                forecast_price = current_price * 1.02
                fig.add_annotation(
                    x=df['timestamp'].iloc[-1],
                    y=forecast_price,
                    text="↑ Fast",
                    showarrow=True,
                    arrowhead=2,
                    arrowcolor='blue',
                    bgcolor='lightblue'
                )
            elif direction == 'bear':
                forecast_price = current_price * 0.98
                fig.add_annotation(
                    x=df['timestamp'].iloc[-1],
                    y=forecast_price,
                    text="↓ Fast",
                    showarrow=True,
                    arrowhead=2,
                    arrowcolor='blue',
                    bgcolor='lightblue'
                )
    
    # Update layout
    fig.update_layout(
        title='LTC/USDT Price Chart',
        xaxis_title='Time',
        yaxis_title='Price (USDT)',
        xaxis_rangeslider_visible=False,
        height=600,
        template='plotly_dark' if st.get_option('theme.base') == 'dark' else 'plotly_white'
    )
    
    st.plotly_chart(fig, use_container_width=True)


def position_table(positions: List[Dict[str, Any]], title: str = "Positions"):
    """Display positions table."""
    if not positions:
        st.info(f"No {title.lower()} available")
        return
    
    df = pd.DataFrame(positions)
    
    # Select relevant columns
    display_columns = ['id', 'type', 'size', 'entry_price', 'stop_loss', 'take_profit', 'status']
    available_columns = [col for col in display_columns if col in df.columns]
    
    if available_columns:
        st.dataframe(df[available_columns], use_container_width=True)
    else:
        st.dataframe(df, use_container_width=True)


def statistics_table(stats: Dict[str, Any]):
    """Display statistics table."""
    st.markdown("### 📈 Real-Time Indicators")
    
    stats_df = pd.DataFrame([{
        "ATR": f"{stats.get('atr', 0):.4f}",
        "Volatility": f"{stats.get('volatility', 0):.2%}",
        "Z-Score": f"{stats.get('zscore', 0):.2f}",
        "Residuals": f"{stats.get('residuals', 0):.4f}",
        "Mean Reversion": f"{stats.get('mean_reversion_score', 0):.2%}"
    }])
    
    st.dataframe(stats_df, use_container_width=True)

