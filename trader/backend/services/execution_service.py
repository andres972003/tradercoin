"""
Execution service for order management.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
from ..core.logger import get_logger
from ..services.state_manager import StateManager
from ..services.config_manager import ConfigManager
from ..services.market_data_service import MarketDataService

logger = get_logger(__name__)


class ExecutionService:
    """Service for executing trades."""
    
    def __init__(
        self,
        state_manager: StateManager,
        config_manager: ConfigManager,
        market_data_service: MarketDataService
    ):
        self.state_manager = state_manager
        self.config_manager = config_manager
        self.market_data = market_data_service
        self.demo_mode = True
    
    async def open_long(
        self,
        size: float,
        entry_price: Optional[float] = None,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None
    ) -> Dict[str, Any]:
        """Open a long position."""
        state = self.state_manager.get_state()
        
        # Check if system is active
        if state["system"]["status"] != "ON":
            return {
                "success": False,
                "error": "System is not active"
            }
        
        # Check if in demo mode or auto mode
        trading_config = self.config_manager.get_trading_config()
        if not trading_config.get("demo_mode", True) and state["system"]["mode"] != "AUTO":
            return {
                "success": False,
                "error": "Not in auto mode"
            }
        
        # Get current price if not provided
        if entry_price is None:
            entry_price = await self.market_data.get_current_price()
        
        if entry_price == 0:
            return {
                "success": False,
                "error": "Could not get current price"
            }
        
        # Calculate SL/TP if not provided
        if stop_loss is None:
            stop_loss = entry_price * (1 - 0.02)  # 2% default
        
        if take_profit is None:
            take_profit = entry_price * (1 + 0.04)  # 4% default
        
        # Create position
        position = {
            "type": "long",
            "size": size,
            "entry_price": entry_price,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "current_price": entry_price
        }
        
        position_id = self.state_manager.add_position(position)
        
        logger.info(f"Long position opened: {position_id} - Size: {size}, Entry: {entry_price}")
        
        return {
            "success": True,
            "position_id": position_id,
            "position": position
        }
    
    async def open_short(
        self,
        size: float,
        entry_price: Optional[float] = None,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None
    ) -> Dict[str, Any]:
        """Open a short position."""
        state = self.state_manager.get_state()
        
        if state["system"]["status"] != "ON":
            return {
                "success": False,
                "error": "System is not active"
            }
        
        trading_config = self.config_manager.get_trading_config()
        if not trading_config.get("demo_mode", True) and state["system"]["mode"] != "AUTO":
            return {
                "success": False,
                "error": "Not in auto mode"
            }
        
        if entry_price is None:
            entry_price = await self.market_data.get_current_price()
        
        if entry_price == 0:
            return {
                "success": False,
                "error": "Could not get current price"
            }
        
        if stop_loss is None:
            stop_loss = entry_price * (1 + 0.02)
        
        if take_profit is None:
            take_profit = entry_price * (1 - 0.04)
        
        position = {
            "type": "short",
            "size": size,
            "entry_price": entry_price,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "current_price": entry_price
        }
        
        position_id = self.state_manager.add_position(position)
        
        logger.info(f"Short position opened: {position_id} - Size: {size}, Entry: {entry_price}")
        
        return {
            "success": True,
            "position_id": position_id,
            "position": position
        }
    
    async def close_position(
        self,
        position_id: str,
        exit_price: Optional[float] = None,
        reason: str = "manual"
    ) -> Dict[str, Any]:
        """Close a position."""
        position = self.state_manager.get_position(position_id)
        
        if not position:
            return {
                "success": False,
                "error": "Position not found"
            }
        
        if exit_price is None:
            exit_price = await self.market_data.get_current_price()
        
        if exit_price == 0:
            return {
                "success": False,
                "error": "Could not get current price"
            }
        
        # Update position with exit price
        self.state_manager.update_position(position_id, {"exit_price": exit_price})
        
        # Close position
        closed_position = self.state_manager.close_position(position_id, reason=reason)
        
        if closed_position:
            logger.info(f"Position closed: {position_id} - PnL: {closed_position.get('pnl', 0)}")
            return {
                "success": True,
                "position": closed_position
            }
        
        return {
            "success": False,
            "error": "Failed to close position"
        }
    
    async def update_sl_tp(
        self,
        position_id: str,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None
    ) -> Dict[str, Any]:
        """Update stop loss and/or take profit."""
        position = self.state_manager.get_position(position_id)
        
        if not position:
            return {
                "success": False,
                "error": "Position not found"
            }
        
        updates = {}
        if stop_loss is not None:
            updates["stop_loss"] = stop_loss
        if take_profit is not None:
            updates["take_profit"] = take_profit
        
        if updates:
            self.state_manager.update_position(position_id, updates)
            logger.info(f"Position {position_id} updated: {updates}")
            return {
                "success": True,
                "position": self.state_manager.get_position(position_id)
            }
        
        return {
            "success": False,
            "error": "No updates provided"
        }
    
    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """Cancel an order (placeholder for future implementation)."""
        # TODO: Implement order cancellation
        logger.warning(f"Order cancellation requested for {order_id} - not yet implemented")
        return {
            "success": False,
            "error": "Order cancellation not yet implemented"
        }
    
    async def kill_switch(self) -> Dict[str, Any]:
        """Activate kill switch - close all positions immediately."""
        logger.critical("KILL SWITCH ACTIVATED")
        
        state = self.state_manager.get_state()
        active_positions = state["trading"]["active_positions"]
        
        closed_count = 0
        errors = []
        
        for position in active_positions:
            result = await self.close_position(position["id"], reason="kill_switch")
            if result["success"]:
                closed_count += 1
            else:
                errors.append(f"Failed to close {position['id']}: {result.get('error')}")
        
        # Activate panic mode
        self.state_manager.panic_mode()
        
        return {
            "success": True,
            "closed_count": closed_count,
            "total_positions": len(active_positions),
            "errors": errors
        }
    
    async def check_stop_losses(self) -> List[Dict[str, Any]]:
        """Check and execute stop losses for all positions."""
        state = self.state_manager.get_state()
        active_positions = state["trading"]["active_positions"]
        
        closed_positions = []
        current_price = await self.market_data.get_current_price()
        
        if current_price == 0:
            return closed_positions
        
        for position in active_positions:
            entry_price = position.get("entry_price", 0)
            stop_loss = position.get("stop_loss")
            position_type = position.get("type")
            
            if stop_loss is None:
                continue
            
            should_close = False
            
            if position_type == "long" and current_price <= stop_loss:
                should_close = True
            elif position_type == "short" and current_price >= stop_loss:
                should_close = True
            
            if should_close:
                result = await self.close_position(position["id"], exit_price=current_price, reason="stop_loss")
                if result["success"]:
                    closed_positions.append(result["position"])
        
        return closed_positions

