"""
Market data service.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from ..core.ingest import DataIngester
from ..core.logger import get_logger
from ..core.utils import validate_data_quality
import pandas as pd

logger = get_logger(__name__)


class MarketDataService:
    """Service for managing market data."""
    
    def __init__(self, symbol: str = "LTCUSDT"):
        self.symbol = symbol
        self.ingester = DataIngester(symbol)
        self._cache = {}
        self._cache_ttl = {
            "15m": timedelta(minutes=14),
            "1h": timedelta(minutes=59),
            "4h": timedelta(hours=3, minutes=50),
            "1d": timedelta(hours=23, minutes=50)
        }
    
    async def get_klines(
        self,
        interval: str,
        limit: int = 500,
        use_cache: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Get candlestick data for a specific interval.
        
        Args:
            interval: Time interval (15m, 1h, 4h, 1d)
            limit: Number of candles to fetch
            use_cache: Whether to use cached data
        """
        cache_key = f"{interval}_{limit}"
        
        # Check cache
        if use_cache and cache_key in self._cache:
            cached_data, cached_time = self._cache[cache_key]
            ttl = self._cache_ttl.get(interval, timedelta(minutes=14))
            
            if datetime.now() - cached_time < ttl:
                logger.debug(f"Returning cached data for {interval}")
                return cached_data
        
        # Fetch new data
        logger.info(f"Fetching {interval} klines for {self.symbol}")
        klines = await self.ingester.fetch_klines(interval, limit)
        
        # Validate data quality
        df = pd.DataFrame(klines)
        validation = validate_data_quality(df)
        
        if not validation["valid"]:
            logger.warning(f"Data quality issues detected for {interval}: {validation}")
        
        # Update cache
        if use_cache:
            self._cache[cache_key] = (klines, datetime.now())
        
        return klines
    
    async def get_all_klines(self, limit: int = 500) -> Dict[str, List[Dict[str, Any]]]:
        """Get klines for all intervals."""
        intervals = ["15m", "1h", "4h", "1d"]
        results = {}
        
        for interval in intervals:
            results[interval] = await self.get_klines(interval, limit)
        
        return results
    
    async def get_current_price(self) -> float:
        """Get current price."""
        klines = await self.get_klines("15m", limit=1)
        if klines:
            return klines[-1]["close"]
        return 0.0
    
    async def get_orderbook(self, limit: int = 20) -> Dict[str, Any]:
        """Get order book."""
        return await self.ingester.fetch_orderbook(limit)
    
    async def get_trades(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent trades."""
        return await self.ingester.fetch_trades(limit)
    
    def clear_cache(self):
        """Clear all cached data."""
        self._cache.clear()
        logger.info("Market data cache cleared")
    
    def get_price_history(self, interval: str, limit: int = 500) -> List[float]:
        """Get price history as a list."""
        klines = self._cache.get(f"{interval}_{limit}", ([], None))[0]
        if not klines:
            return []
        return [k["close"] for k in klines]

