"""
Pydantic models for API requests/responses.
"""
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from datetime import datetime


class SignalResponse(BaseModel):
    """Signal response model."""
    signal: str
    confidence: float
    reason: str
    position_size: float
    timestamp: str


class ForecastResponse(BaseModel):
    """Forecast response model."""
    direction: str
    confidence: float
    horizon: int
    interval: str
    timestamp: str


class StatisticsResponse(BaseModel):
    """Statistics response model."""
    atr: float
    volatility: float
    zscore: float
    residuals: float
    mean_reversion_score: float


class PositionResponse(BaseModel):
    """Position response model."""
    id: str
    type: str
    size: float
    entry_price: float
    stop_loss: Optional[float]
    take_profit: Optional[float]
    status: str
    pnl: Optional[float] = None


class OrderRequest(BaseModel):
    """Order request model."""
    size: float
    entry_price: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None


class UpdateSLTPRequest(BaseModel):
    """Update SL/TP request model."""
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None


class ConfigUpdateRequest(BaseModel):
    """Configuration update request model."""
    section: str
    key: str
    value: Any


class BinanceConfigRequest(BaseModel):
    """Binance configuration request model."""
    api_key: str
    api_secret: str

