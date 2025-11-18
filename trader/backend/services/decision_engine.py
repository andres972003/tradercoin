"""
Decision engine for trading signals.
"""
from typing import Dict, Any, Optional
from datetime import datetime
from ..core.logger import get_logger
from ..services.forecast_service import ForecastService
from ..services.stats_service import StatsService
from ..services.market_data_service import MarketDataService
from ..core.utils import merge_signals, calculate_position_size
from ..services.state_manager import StateManager
from ..services.config_manager import ConfigManager

logger = get_logger(__name__)


class DecisionEngine:
    """Main decision engine for generating trading signals."""
    
    def __init__(
        self,
        forecast_service: ForecastService,
        stats_service: StatsService,
        market_data_service: MarketDataService,
        state_manager: StateManager,
        config_manager: ConfigManager
    ):
        self.forecast_service = forecast_service
        self.stats_service = stats_service
        self.market_data = market_data_service
        self.state_manager = state_manager
        self.config_manager = config_manager
    
    async def preflight_check(self) -> Dict[str, Any]:
        """Pre-flight checks before generating signals."""
        checks = {
            "system_ready": False,
            "data_quality": False,
            "models_loaded": False,
            "warnings": []
        }
        
        # Check system status
        state = self.state_manager.get_state()
        if state["system"]["status"] == "ON":
            checks["system_ready"] = True
        else:
            checks["warnings"].append("System is not active")
        
        # Check data quality
        klines_15m = await self.market_data.get_klines("15m", limit=100)
        if len(klines_15m) >= 50:
            checks["data_quality"] = True
        else:
            checks["warnings"].append("Insufficient market data")
        
        # Check models
        all_loaded = all(
            self.forecast_service.models[interval] is not None
            for interval in ["15m", "1h", "4h", "1d"]
        )
        if all_loaded:
            checks["models_loaded"] = True
        else:
            checks["warnings"].append("Some models not loaded")
        
        return checks
    
    async def generate_signal(self) -> Dict[str, Any]:
        """Generate trading signal using all layers."""
        # Pre-flight check
        preflight = await self.preflight_check()
        if not preflight["system_ready"]:
            return {
                "signal": "neutral",
                "confidence": 0.0,
                "reason": "System not ready",
                "position_size": 0.0
            }
        
        # Get all forecasts
        forecasts = await self.forecast_service.get_all_forecasts()
        
        fast_15m = forecasts.get("fast_15m", {})
        fast_1h = forecasts.get("fast_1h", {})
        slow_4h = forecasts.get("slow_4h", {})
        slow_1d = forecasts.get("slow_1d", {})
        
        # Merge fast signals
        fast_signals = merge_signals(
            {"direction": fast_15m.get("direction"), "confidence": fast_15m.get("confidence", 0.0)},
            {"direction": fast_1h.get("direction"), "confidence": fast_1h.get("confidence", 0.0)}
        )
        
        # Merge slow signals
        slow_signals = merge_signals(
            {"direction": slow_4h.get("direction"), "confidence": slow_4h.get("confidence", 0.0)},
            {"direction": slow_1d.get("direction"), "confidence": slow_1d.get("confidence", 0.0)}
        )
        
        # Get statistics
        stats = await self.stats_service.get_all_statistics()
        
        # Statistical filters
        stats_validation = self.stats_service.validate_statistics(stats)
        
        # Determine final signal
        fast_direction = fast_signals.get("direction", "neutral")
        slow_direction = slow_signals.get("direction", "neutral")
        fast_confidence = fast_signals.get("confidence", 0.0)
        slow_confidence = slow_signals.get("confidence", 0.0)
        
        # Statistical risk filters
        zscore = stats.get("zscore", 0)
        volatility = stats.get("volatility", 0)
        mr_score = stats.get("mean_reversion_score", 0)
        
        # Check if statistics block the signal
        stats_block = False
        stats_reason = ""
        
        if abs(zscore) > 2.5:
            stats_block = True
            stats_reason = "Extreme Z-score"
        elif volatility > 0.15:
            stats_block = True
            stats_reason = "Excessive volatility"
        elif mr_score > 0.9 and fast_direction != slow_direction:
            stats_block = True
            stats_reason = "High mean reversion risk with signal divergence"
        
        # Generate final signal
        if stats_block:
            signal = "neutral"
            confidence = 0.0
            reason = f"Blocked by statistics: {stats_reason}"
        elif fast_direction == slow_direction and fast_direction != "neutral":
            # Both fast and slow agree
            signal = fast_direction  # "bull" or "bear"
            confidence = (fast_confidence + slow_confidence) / 2
            reason = "Fast and slow signals aligned"
        elif fast_direction != "neutral" and slow_direction == "neutral":
            # Only fast signal
            if fast_confidence > 0.7:  # High confidence required
                signal = fast_direction
                confidence = fast_confidence * 0.6  # Reduced confidence
                reason = "Fast signal only (high confidence)"
            else:
                signal = "neutral"
                confidence = 0.0
                reason = "Fast signal confidence too low"
        elif fast_direction == "neutral" and slow_direction != "neutral":
            # Only slow signal
            signal = "neutral"
            confidence = 0.0
            reason = "Slow signal only (waiting for fast confirmation)"
        else:
            # Divergence or both neutral
            signal = "neutral"
            confidence = 0.0
            reason = "Signal divergence or neutral"
        
        # Calculate position size
        fast_aligned = fast_direction == signal
        slow_aligned = slow_direction == signal
        
        trading_config = self.config_manager.get_trading_config()
        base_size = trading_config.get("base_size", 1.0)
        
        position_size = calculate_position_size(
            base_size,
            fast_aligned,
            slow_aligned,
            risk_multiplier=1.0 - (abs(zscore) / 5.0)  # Reduce size with extreme Z-score
        )
        
        # If blocked by stats, zero size
        if stats_block:
            position_size = 0.0
        
        result = {
            "signal": signal,
            "confidence": round(confidence, 4),
            "reason": reason,
            "position_size": round(position_size, 4),
            "fast_signals": fast_signals,
            "slow_signals": slow_signals,
            "statistics": stats,
            "stats_block": stats_block,
            "stats_reason": stats_reason,
            "timestamp": datetime.now().isoformat()
        }
        
        # Update state
        self.state_manager.update_signal(signal, confidence)
        
        logger.info(f"Signal generated: {signal} (confidence: {confidence:.2f}) - {reason}")
        
        return result
    
    async def get_recommendation(self, position_id: Optional[str] = None) -> str:
        """Get recommendation for a position."""
        if not position_id:
            signal_data = await self.generate_signal()
            signal = signal_data.get("signal", "neutral")
            
            if signal == "bull":
                return "OPEN_LONG"
            elif signal == "bear":
                return "OPEN_SHORT"
            else:
                return "HOLD"
        
        # Get position-specific recommendation
        position = self.state_manager.get_position(position_id)
        if not position:
            return "HOLD"
        
        position_type = position.get("type")
        current_signal = self.state_manager.get_state()["signal"]["current"]
        
        # If signal opposes position, recommend close
        if position_type == "long" and current_signal == "bear":
            return "CLOSE"
        elif position_type == "short" and current_signal == "bull":
            return "CLOSE"
        else:
            return "HOLD"

