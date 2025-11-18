"""
Utility functions for the trading system.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import numpy as np
import pandas as pd


def normalize_price(price: float, precision: int = 8) -> float:
    """Normalize price to specified precision."""
    return round(price, precision)


def calculate_atr(high: List[float], low: List[float], close: List[float], period: int = 14) -> float:
    """Calculate Average True Range."""
    if len(high) < period + 1:
        return 0.0
    
    tr_list = []
    for i in range(1, len(high)):
        tr = max(
            high[i] - low[i],
            abs(high[i] - close[i-1]),
            abs(low[i] - close[i-1])
        )
        tr_list.append(tr)
    
    return sum(tr_list[-period:]) / period if tr_list else 0.0


def calculate_volatility(prices: List[float], period: int = 20) -> float:
    """Calculate volatility as standard deviation of returns."""
    if len(prices) < period + 1:
        return 0.0
    
    returns = [np.log(prices[i] / prices[i-1]) for i in range(1, len(prices))]
    recent_returns = returns[-period:]
    
    if not recent_returns:
        return 0.0
    
    return np.std(recent_returns) * np.sqrt(365 * 24 * 4) if recent_returns else 0.0  # Annualized


def calculate_zscore(prices: List[float], period: int = 20) -> float:
    """Calculate Z-score of current price relative to moving average."""
    if len(prices) < period:
        return 0.0
    
    recent_prices = prices[-period:]
    mean_price = np.mean(recent_prices)
    std_price = np.std(recent_prices)
    
    if std_price == 0:
        return 0.0
    
    return (prices[-1] - mean_price) / std_price


def merge_signals(fast_signals: Dict[str, Any], slow_signals: Dict[str, Any]) -> Dict[str, Any]:
    """Merge fast and slow forecast signals."""
    fast_direction = fast_signals.get("direction", "neutral")
    fast_confidence = fast_signals.get("confidence", 0.0)
    
    slow_direction = slow_signals.get("direction", "neutral")
    slow_confidence = slow_signals.get("confidence", 0.0)
    
    # Determine merged direction
    if fast_direction == slow_direction and fast_direction != "neutral":
        merged_direction = fast_direction
        merged_confidence = (fast_confidence + slow_confidence) / 2
    elif fast_direction != "neutral" and slow_direction == "neutral":
        merged_direction = fast_direction
        merged_confidence = fast_confidence * 0.5
    elif fast_direction == "neutral" and slow_direction != "neutral":
        merged_direction = slow_direction
        merged_confidence = slow_confidence * 0.5
    else:
        merged_direction = "neutral"
        merged_confidence = 0.0
    
    return {
        "direction": merged_direction,
        "confidence": merged_confidence,
        "fast": fast_signals,
        "slow": slow_signals
    }


def validate_data_quality(df: pd.DataFrame) -> Dict[str, Any]:
    """Validate data quality and detect gaps/outliers."""
    validation = {
        "valid": True,
        "gaps": [],
        "outliers": [],
        "missing_data": False
    }
    
    if df.empty:
        validation["valid"] = False
        validation["missing_data"] = True
        return validation
    
    # Check for gaps in timestamp
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        time_diff = df["timestamp"].diff()
        expected_interval = time_diff.mode()[0] if len(time_diff) > 0 else None
        
        if expected_interval:
            gaps = time_diff[time_diff > expected_interval * 2]
            if not gaps.empty:
                validation["gaps"] = gaps.index.tolist()
    
    # Check for outliers in price
    if "close" in df.columns:
        prices = df["close"].values
        q1, q3 = np.percentile(prices, [25, 75])
        iqr = q3 - q1
        lower_bound = q1 - 3 * iqr
        upper_bound = q3 + 3 * iqr
        
        outliers = np.where((prices < lower_bound) | (prices > upper_bound))[0]
        if len(outliers) > 0:
            validation["outliers"] = outliers.tolist()
    
    if validation["gaps"] or validation["outliers"]:
        validation["valid"] = False
    
    return validation


def calculate_position_size(
    base_size: float,
    fast_aligned: bool,
    slow_aligned: bool,
    risk_multiplier: float = 1.0
) -> float:
    """Calculate position size based on signal alignment."""
    if fast_aligned and slow_aligned:
        multiplier = 1.0
    elif fast_aligned and not slow_aligned:
        multiplier = 0.5
    elif not fast_aligned and slow_aligned:
        multiplier = 0.5
    else:
        multiplier = 0.25
    
    return base_size * multiplier * risk_multiplier


def format_currency(value: float, symbol: str = "USDT") -> str:
    """Format currency value."""
    if abs(value) >= 1000:
        return f"{value:,.2f} {symbol}"
    else:
        return f"{value:.8f} {symbol}"

