"""
Forecast service for multi-horizon predictions.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import numpy as np
from ..core.logger import get_logger
from ..services.market_data_service import MarketDataService
from ..core.utils import merge_signals
from pathlib import Path
import pickle

logger = get_logger(__name__)


class ForecastModel:
    """Wrapper for forecast models."""
    
    def __init__(self, model_path: Optional[str] = None, model_type: str = "dummy"):
        self.model_path = model_path
        self.model_type = model_type
        self.model = None
        self.loaded = False
        self.horizon = 4
        self.accuracy = 0.0
        
        if model_path and Path(model_path).exists():
            self.load_model()
    
    def load_model(self) -> bool:
        """Load model from file."""
        try:
            if self.model_path and Path(self.model_path).exists():
                with open(self.model_path, "rb") as f:
                    self.model = pickle.load(f)
                self.loaded = True
                logger.info(f"Model loaded from {self.model_path}")
                return True
        except Exception as e:
            logger.error(f"Error loading model: {e}")
        
        return False
    
    def predict(self, data: List[float]) -> Dict[str, Any]:
        """Generate prediction."""
        # Dummy model for demo
        if not self.model or not self.loaded:
            return self._dummy_predict(data)
        
        # TODO: Implement real model prediction
        try:
            # This is a placeholder for real model inference
            prediction = self.model.predict(np.array(data).reshape(-1, 1))
            direction = "bull" if prediction > 0 else "bear"
            confidence = min(abs(prediction) / 10, 1.0)
            
            return {
                "direction": direction,
                "confidence": float(confidence),
                "value": float(prediction),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error in prediction: {e}")
            return self._dummy_predict(data)
    
    def _dummy_predict(self, data: List[float]) -> Dict[str, Any]:
        """Dummy prediction for demo."""
        if not data:
            return {
                "direction": "neutral",
                "confidence": 0.0,
                "value": 0.0,
                "timestamp": datetime.now().isoformat()
            }
        
        # Simple trend detection
        recent_prices = data[-20:] if len(data) >= 20 else data
        price_change = recent_prices[-1] - recent_prices[0]
        avg_price = np.mean(recent_prices)
        
        if abs(price_change) < avg_price * 0.001:  # Less than 0.1% change
            direction = "neutral"
            confidence = 0.3
        elif price_change > 0:
            direction = "bull"
            confidence = min(abs(price_change) / avg_price * 10, 0.95)
        else:
            direction = "bear"
            confidence = min(abs(price_change) / avg_price * 10, 0.95)
        
        return {
            "direction": direction,
            "confidence": float(confidence),
            "value": float(price_change),
            "timestamp": datetime.now().isoformat()
        }


class ForecastService:
    """Service for managing forecast models and predictions."""
    
    def __init__(self, market_data_service: MarketDataService):
        self.market_data = market_data_service
        self.models = {
            "15m": None,
            "1h": None,
            "4h": None,
            "1d": None
        }
        self.model_dir = Path("trader/models")
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize with dummy models
        self._initialize_dummy_models()
    
    def _initialize_dummy_models(self):
        """Initialize with dummy models for demo."""
        for interval in ["15m", "1h", "4h", "1d"]:
            self.models[interval] = ForecastModel(model_type="dummy")
            if interval == "15m":
                self.models[interval].horizon = 4
            elif interval == "1h":
                self.models[interval].horizon = 4
            elif interval == "4h":
                self.models[interval].horizon = 6
            elif interval == "1d":
                self.models[interval].horizon = 7
    
    def load_model(self, interval: str, model_path: str) -> bool:
        """Load a model for a specific interval."""
        try:
            model = ForecastModel(model_path=model_path)
            if model.loaded:
                self.models[interval] = model
                logger.info(f"Model loaded for {interval}")
                return True
        except Exception as e:
            logger.error(f"Error loading model for {interval}: {e}")
        
        return False
    
    async def forecast_15m(self, horizon: int = 4) -> Dict[str, Any]:
        """Generate 15m forecast."""
        klines = await self.market_data.get_klines("15m", limit=500)
        prices = [k["close"] for k in klines]
        
        if not prices:
            return {
                "direction": "neutral",
                "confidence": 0.0,
                "horizon": horizon
            }
        
        model = self.models["15m"]
        if not model:
            model = ForecastModel(model_type="dummy")
            self.models["15m"] = model
        
        prediction = model.predict(prices)
        prediction["horizon"] = horizon
        prediction["interval"] = "15m"
        
        return prediction
    
    async def forecast_1h(self, horizon: int = 4) -> Dict[str, Any]:
        """Generate 1h forecast."""
        klines = await self.market_data.get_klines("1h", limit=500)
        prices = [k["close"] for k in klines]
        
        if not prices:
            return {
                "direction": "neutral",
                "confidence": 0.0,
                "horizon": horizon
            }
        
        model = self.models["1h"]
        if not model:
            model = ForecastModel(model_type="dummy")
            self.models["1h"] = model
        
        prediction = model.predict(prices)
        prediction["horizon"] = horizon
        prediction["interval"] = "1h"
        
        return prediction
    
    async def forecast_4h(self, horizon: int = 6) -> Dict[str, Any]:
        """Generate 4h forecast."""
        klines = await self.market_data.get_klines("4h", limit=500)
        prices = [k["close"] for k in klines]
        
        if not prices:
            return {
                "direction": "neutral",
                "confidence": 0.0,
                "horizon": horizon
            }
        
        model = self.models["4h"]
        if not model:
            model = ForecastModel(model_type="dummy")
            self.models["4h"] = model
        
        prediction = model.predict(prices)
        prediction["horizon"] = horizon
        prediction["interval"] = "4h"
        
        return prediction
    
    async def forecast_1d(self, horizon: int = 7) -> Dict[str, Any]:
        """Generate 1d forecast."""
        klines = await self.market_data.get_klines("1d", limit=500)
        prices = [k["close"] for k in klines]
        
        if not prices:
            return {
                "direction": "neutral",
                "confidence": 0.0,
                "horizon": horizon
            }
        
        model = self.models["1d"]
        if not model:
            model = ForecastModel(model_type="dummy")
            self.models["1d"] = model
        
        prediction = model.predict(prices)
        prediction["horizon"] = horizon
        prediction["interval"] = "1d"
        
        return prediction
    
    async def get_all_forecasts(self) -> Dict[str, Any]:
        """Get all forecasts."""
        forecasts = {
            "fast_15m": await self.forecast_15m(),
            "fast_1h": await self.forecast_1h(),
            "slow_4h": await self.forecast_4h(),
            "slow_1d": await self.forecast_1d()
        }
        
        return forecasts
    
    def merge_fast_signals(self) -> Dict[str, Any]:
        """Merge fast forecast signals (15m + 1h)."""
        fast_15m = self.models["15m"].predict([]) if self.models["15m"] else None
        fast_1h = self.models["1h"].predict([]) if self.models["1h"] else None
        
        if not fast_15m or not fast_1h:
            return {
                "direction": "neutral",
                "confidence": 0.0
            }
        
        return merge_signals(
            {"direction": fast_15m.get("direction"), "confidence": fast_15m.get("confidence", 0.0)},
            {"direction": fast_1h.get("direction"), "confidence": fast_1h.get("confidence", 0.0)}
        )
    
    def merge_slow_signals(self) -> Dict[str, Any]:
        """Merge slow forecast signals (4h + 1d)."""
        slow_4h = self.models["4h"].predict([]) if self.models["4h"] else None
        slow_1d = self.models["1d"].predict([]) if self.models["1d"] else None
        
        if not slow_4h or not slow_1d:
            return {
                "direction": "neutral",
                "confidence": 0.0
            }
        
        return merge_signals(
            {"direction": slow_4h.get("direction"), "confidence": slow_4h.get("confidence", 0.0)},
            {"direction": slow_1d.get("direction"), "confidence": slow_1d.get("confidence", 0.0)}
        )
    
    def get_model_status(self, interval: str) -> Dict[str, Any]:
        """Get model status."""
        model = self.models.get(interval)
        if not model:
            return {
                "loaded": False,
                "model_type": "none",
                "accuracy": 0.0,
                "horizon": 0
            }
        
        return {
            "loaded": model.loaded,
            "model_type": model.model_type,
            "accuracy": model.accuracy,
            "horizon": model.horizon,
            "model_path": model.model_path
        }
    
    def list_available_models(self) -> List[str]:
        """List available model files."""
        model_files = []
        for file in self.model_dir.glob("*.pkl"):
            model_files.append(str(file))
        return model_files

