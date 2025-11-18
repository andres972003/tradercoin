"""
Configuration management service.
"""
from typing import Dict, Any, Optional
import json
from pathlib import Path
from ..core.logger import get_logger

logger = get_logger(__name__)


class ConfigManager:
    """Manages system configuration."""
    
    def __init__(self, config_path: str = "trader/config/config.json"):
        self.config_path = Path(config_path)
        self._ensure_config_file()
    
    def _ensure_config_file(self):
        """Ensure config file exists with default values."""
        if not self.config_path.exists():
            default_config = {
                "trading": {
                    "symbol": "LTCUSDT",
                    "base_size": 1.0,
                    "max_risk": 0.02,
                    "daily_loss_limit": 0.05,
                    "auto_trading": False,
                    "demo_mode": True
                },
                "forecast": {
                    "fast_15m_horizon": 4,
                    "fast_1h_horizon": 4,
                    "slow_4h_horizon": 6,
                    "slow_1d_horizon": 7,
                    "ensemble_weights": {
                        "15m": 0.25,
                        "1h": 0.25,
                        "4h": 0.25,
                        "1d": 0.25
                    },
                    "thresholds": {
                        "min_confidence": 0.6,
                        "volatility_threshold": 0.05
                    }
                },
                "binance": {
                    "api_key": "",
                    "api_secret": "",
                    "testnet": True
                },
                "system": {
                    "log_level": "INFO",
                    "refresh_interval": 1.0
                }
            }
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, "w") as f:
                json.dump(default_config, f, indent=2)
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file."""
        try:
            with open(self.config_path, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return {}
    
    def save_config(self, config: Dict[str, Any]) -> bool:
        """Save configuration to file."""
        try:
            with open(self.config_path, "w") as f:
                json.dump(config, f, indent=2)
            logger.info("Configuration saved successfully")
            return True
        except Exception as e:
            logger.error(f"Error saving config: {e}")
            return False
    
    def update_config(self, section: str, key: str, value: Any) -> bool:
        """Update a specific config value."""
        config = self.load_config()
        if section not in config:
            config[section] = {}
        config[section][key] = value
        return self.save_config(config)
    
    def get_config_value(self, section: str, key: str, default: Any = None) -> Any:
        """Get a specific config value."""
        config = self.load_config()
        return config.get(section, {}).get(key, default)
    
    def validate_binance_credentials(self, api_key: str, api_secret: str) -> bool:
        """Validate Binance API credentials."""
        # In demo mode, always return True
        if self.get_config_value("trading", "demo_mode", True):
            return True
        
        # TODO: Implement real validation
        # For now, just check if they're not empty
        return bool(api_key and api_secret)
    
    def get_trading_config(self) -> Dict[str, Any]:
        """Get trading-specific configuration."""
        config = self.load_config()
        return config.get("trading", {})
    
    def get_forecast_config(self) -> Dict[str, Any]:
        """Get forecast-specific configuration."""
        config = self.load_config()
        return config.get("forecast", {})
    
    def get_binance_config(self) -> Dict[str, Any]:
        """Get Binance-specific configuration."""
        config = self.load_config()
        return config.get("binance", {})

