"""
Services context for dependency injection.
"""
from typing import Optional
from .services.config_manager import ConfigManager
from .services.state_manager import StateManager
from .services.market_data_service import MarketDataService
from .services.forecast_service import ForecastService
from .services.stats_service import StatsService
from .services.decision_engine import DecisionEngine
from .services.execution_service import ExecutionService

# Global services instance
_services = None


def initialize_services():
    """Initialize all services."""
    global _services
    
    config_manager = ConfigManager()
    state_manager = StateManager()
    market_data_service = MarketDataService()
    forecast_service = ForecastService(market_data_service)
    stats_service = StatsService(market_data_service)
    decision_engine = DecisionEngine(
        forecast_service,
        stats_service,
        market_data_service,
        state_manager,
        config_manager
    )
    execution_service = ExecutionService(
        state_manager,
        config_manager,
        market_data_service
    )
    
    _services = {
        "config_manager": config_manager,
        "state_manager": state_manager,
        "market_data_service": market_data_service,
        "forecast_service": forecast_service,
        "stats_service": stats_service,
        "decision_engine": decision_engine,
        "execution_service": execution_service
    }
    
    return _services


def get_services():
    """Get services context."""
    if _services is None:
        initialize_services()
    return _services


def get_market_data_service() -> Optional[MarketDataService]:
    """Get market data service."""
    services = get_services()
    return services.get("market_data_service")


def get_forecast_service() -> Optional[ForecastService]:
    """Get forecast service."""
    services = get_services()
    return services.get("forecast_service")


def get_stats_service() -> Optional[StatsService]:
    """Get stats service."""
    services = get_services()
    return services.get("stats_service")


def get_decision_engine() -> Optional[DecisionEngine]:
    """Get decision engine."""
    services = get_services()
    return services.get("decision_engine")


def get_execution_service() -> Optional[ExecutionService]:
    """Get execution service."""
    services = get_services()
    return services.get("execution_service")


def get_state_manager() -> Optional[StateManager]:
    """Get state manager."""
    services = get_services()
    return services.get("state_manager")


def get_config_manager() -> Optional[ConfigManager]:
    """Get config manager."""
    services = get_services()
    return services.get("config_manager")

