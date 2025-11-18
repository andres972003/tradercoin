"""
Statistics service for market analysis.
"""
from typing import Dict, Any, List
from ..core.logger import get_logger
from ..services.market_data_service import MarketDataService
from ..core.utils import (
    calculate_atr,
    calculate_volatility,
    calculate_zscore
)
import numpy as np

logger = get_logger(__name__)


class StatsService:
    """Service for statistical analysis."""
    
    def __init__(self, market_data_service: MarketDataService):
        self.market_data = market_data_service
    
    async def calculate_atr(self, period: int = 14) -> float:
        """Calculate Average True Range."""
        klines = await self.market_data.get_klines("15m", limit=100)
        
        if len(klines) < period + 1:
            return 0.0
        
        high = [k["high"] for k in klines]
        low = [k["low"] for k in klines]
        close = [k["close"] for k in klines]
        
        return calculate_atr(high, low, close, period)
    
    async def calculate_volatility(self, period: int = 20) -> float:
        """Calculate volatility."""
        klines = await self.market_data.get_klines("15m", limit=period + 10)
        
        if len(klines) < period + 1:
            return 0.0
        
        prices = [k["close"] for k in klines]
        
        return calculate_volatility(prices, period)
    
    async def calculate_zscore(self, period: int = 20) -> float:
        """Calculate Z-score."""
        klines = await self.market_data.get_klines("15m", limit=period + 10)
        
        if len(klines) < period:
            return 0.0
        
        prices = [k["close"] for k in klines]
        
        return calculate_zscore(prices, period)
    
    async def calculate_residuals(self) -> float:
        """Calculate residuals (simplified as price deviation from moving average)."""
        klines = await self.market_data.get_klines("15m", limit=50)
        
        if len(klines) < 20:
            return 0.0
        
        prices = [k["close"] for k in klines]
        ma = np.mean(prices[-20:])
        current_price = prices[-1]
        
        residual = (current_price - ma) / ma if ma != 0 else 0.0
        
        return float(residual)
    
    async def calculate_mean_reversion_score(self) -> float:
        """Calculate mean reversion score (0-1, higher = more likely to revert)."""
        zscore = await self.calculate_zscore()
        
        # Normalize Z-score to 0-1 range (higher Z-score = higher reversion probability)
        score = min(abs(zscore) / 3.0, 1.0)  # Clamp at 3 standard deviations
        
        return float(score)
    
    async def get_all_statistics(self) -> Dict[str, Any]:
        """Get all statistics."""
        stats = {
            "atr": await self.calculate_atr(),
            "volatility": await self.calculate_volatility(),
            "zscore": await self.calculate_zscore(),
            "residuals": await self.calculate_residuals(),
            "mean_reversion_score": await self.calculate_mean_reversion_score()
        }
        
        return stats
    
    def validate_statistics(self, stats: Dict[str, Any]) -> Dict[str, Any]:
        """Validate statistics for coherence."""
        validation = {
            "coherent": True,
            "warnings": []
        }
        
        # Check if volatility is too high
        volatility = stats.get("volatility", 0)
        if volatility > 0.1:  # 10% volatility
            validation["warnings"].append("High volatility detected")
        
        # Check if Z-score is extreme
        zscore = stats.get("zscore", 0)
        if abs(zscore) > 3:
            validation["warnings"].append("Extreme Z-score detected")
        
        # Check if mean reversion score suggests danger
        mr_score = stats.get("mean_reversion_score", 0)
        if mr_score > 0.8:
            validation["warnings"].append("High mean reversion probability")
        
        if validation["warnings"]:
            validation["coherent"] = False
        
        return validation

