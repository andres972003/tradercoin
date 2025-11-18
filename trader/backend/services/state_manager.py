"""
State management service for system state.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum
import json
from pathlib import Path
from ..core.logger import get_logger

logger = get_logger(__name__)


class SystemStatus(Enum):
    """System status enumeration."""
    OFF = "OFF"
    ON = "ON"
    PANIC = "PANIC"


class TradingMode(Enum):
    """Trading mode enumeration."""
    MANUAL = "MANUAL"
    AUTO = "AUTO"


class StateManager:
    """Manages global system state."""
    
    def __init__(self):
        self._state = {
            "system": {
                "status": SystemStatus.OFF.value,
                "mode": TradingMode.MANUAL.value,
                "last_update": datetime.now().isoformat()
            },
            "signal": {
                "current": "neutral",
                "confidence": 0.0,
                "timestamp": None
            },
            "forecast": {
                "fast_15m": None,
                "fast_1h": None,
                "slow_4h": None,
                "slow_1d": None
            },
            "statistics": {
                "atr": 0.0,
                "volatility": 0.0,
                "zscore": 0.0,
                "residuals": 0.0,
                "mean_reversion_score": 0.0
            },
            "trading": {
                "pnl_total": 0.0,
                "pnl_today": 0.0,
                "capital_available": 10000.0,
                "risk_estimated": 0.0,
                "active_positions": [],
                "closed_positions": []
            },
            "connections": {
                "binance": False,
                "websocket": False
            }
        }
        self._positions = {}  # Active positions by ID
    
    def get_state(self) -> Dict[str, Any]:
        """Get current state."""
        self._state["system"]["last_update"] = datetime.now().isoformat()
        return self._state.copy()
    
    def update_system_status(self, status: str) -> None:
        """Update system status."""
        self._state["system"]["status"] = status
        logger.info(f"System status updated to: {status}")
    
    def update_trading_mode(self, mode: str) -> None:
        """Update trading mode."""
        self._state["system"]["mode"] = mode
        logger.info(f"Trading mode updated to: {mode}")
    
    def update_signal(self, signal: str, confidence: float) -> None:
        """Update current signal."""
        self._state["signal"] = {
            "current": signal,
            "confidence": confidence,
            "timestamp": datetime.now().isoformat()
        }
    
    def update_forecast(self, forecast_type: str, forecast_data: Dict[str, Any]) -> None:
        """Update forecast data."""
        if forecast_type in self._state["forecast"]:
            self._state["forecast"][forecast_type] = forecast_data
    
    def update_statistics(self, stats: Dict[str, Any]) -> None:
        """Update statistics."""
        self._state["statistics"].update(stats)
    
    def add_position(self, position: Dict[str, Any]) -> str:
        """Add a new position."""
        position_id = f"pos_{len(self._positions) + 1}_{int(datetime.now().timestamp())}"
        position["id"] = position_id
        position["opened_at"] = datetime.now().isoformat()
        position["status"] = "open"
        
        self._positions[position_id] = position
        self._state["trading"]["active_positions"].append(position)
        
        return position_id
    
    def close_position(self, position_id: str, reason: str = "manual") -> Optional[Dict[str, Any]]:
        """Close a position."""
        if position_id not in self._positions:
            return None
        
        position = self._positions[position_id]
        position["closed_at"] = datetime.now().isoformat()
        position["status"] = "closed"
        position["close_reason"] = reason
        
        # Calculate PnL (simplified)
        entry_price = position.get("entry_price", 0)
        exit_price = position.get("exit_price", entry_price)
        size = position.get("size", 0)
        
        if position.get("type") == "long":
            pnl = (exit_price - entry_price) * size
        else:
            pnl = (entry_price - exit_price) * size
        
        position["pnl"] = pnl
        self._state["trading"]["pnl_total"] += pnl
        self._state["trading"]["capital_available"] += pnl
        
        # Move to closed positions
        self._state["trading"]["closed_positions"].append(position)
        self._state["trading"]["active_positions"] = [
            p for p in self._state["trading"]["active_positions"]
            if p["id"] != position_id
        ]
        
        del self._positions[position_id]
        
        return position
    
    def update_position(self, position_id: str, updates: Dict[str, Any]) -> bool:
        """Update position data."""
        if position_id not in self._positions:
            return False
        
        self._positions[position_id].update(updates)
        
        # Update in active positions list
        for i, pos in enumerate(self._state["trading"]["active_positions"]):
            if pos["id"] == position_id:
                self._state["trading"]["active_positions"][i].update(updates)
                break
        
        return True
    
    def get_position(self, position_id: str) -> Optional[Dict[str, Any]]:
        """Get position by ID."""
        return self._positions.get(position_id)
    
    def get_all_positions(self) -> List[Dict[str, Any]]:
        """Get all active positions."""
        return list(self._positions.values())
    
    def update_connection_status(self, service: str, status: bool) -> None:
        """Update connection status."""
        if service in self._state["connections"]:
            self._state["connections"][service] = status
    
    def panic_mode(self) -> None:
        """Activate panic mode - close all positions."""
        logger.warning("PANIC MODE ACTIVATED - Closing all positions")
        self._state["system"]["status"] = SystemStatus.PANIC.value
        
        for position_id in list(self._positions.keys()):
            self.close_position(position_id, reason="panic")
    
    def reset_state(self) -> None:
        """Reset state to initial values."""
        self.__init__()

