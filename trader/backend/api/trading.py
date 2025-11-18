"""
Trading API endpoints.
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List
from backend.services_context import (
    get_decision_engine,
    get_execution_service,
    get_state_manager
)
from backend.api.models import OrderRequest, UpdateSLTPRequest

router = APIRouter(prefix="/trading", tags=["trading"])


@router.post("/signal")
async def generate_signal() -> Dict[str, Any]:
    """Generate trading signal."""
    decision_engine = get_decision_engine()
    if decision_engine is None:
        raise HTTPException(status_code=500, detail="Decision engine not initialized")
    
    try:
        signal = await decision_engine.generate_signal()
        return signal
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/recommendation/{position_id}")
async def get_recommendation(
    position_id: str
) -> Dict[str, Any]:
    """Get recommendation for a position."""
    decision_engine = get_decision_engine()
    if decision_engine is None:
        raise HTTPException(status_code=500, detail="Decision engine not initialized")
    
    try:
        recommendation = await decision_engine.get_recommendation(position_id)
        return {"recommendation": recommendation, "position_id": position_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/open/long")
async def open_long(
    request: OrderRequest
) -> Dict[str, Any]:
    """Open a long position."""
    execution_service = get_execution_service()
    if execution_service is None:
        raise HTTPException(status_code=500, detail="Execution service not initialized")
    
    try:
        result = await execution_service.open_long(
            size=request.size,
            entry_price=request.entry_price,
            stop_loss=request.stop_loss,
            take_profit=request.take_profit
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/open/short")
async def open_short(
    request: OrderRequest
) -> Dict[str, Any]:
    """Open a short position."""
    execution_service = get_execution_service()
    if execution_service is None:
        raise HTTPException(status_code=500, detail="Execution service not initialized")
    
    try:
        result = await execution_service.open_short(
            size=request.size,
            entry_price=request.entry_price,
            stop_loss=request.stop_loss,
            take_profit=request.take_profit
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/close/{position_id}")
async def close_position(
    position_id: str,
    reason: str = "manual"
) -> Dict[str, Any]:
    """Close a position."""
    execution_service = get_execution_service()
    if execution_service is None:
        raise HTTPException(status_code=500, detail="Execution service not initialized")
    
    try:
        result = await execution_service.close_position(position_id, reason=reason)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/update/{position_id}/sltp")
async def update_sl_tp(
    position_id: str,
    request: UpdateSLTPRequest
) -> Dict[str, Any]:
    """Update stop loss and/or take profit."""
    execution_service = get_execution_service()
    if execution_service is None:
        raise HTTPException(status_code=500, detail="Execution service not initialized")
    
    try:
        result = await execution_service.update_sl_tp(
            position_id,
            stop_loss=request.stop_loss,
            take_profit=request.take_profit
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/kill-switch")
async def kill_switch() -> Dict[str, Any]:
    """Activate kill switch - close all positions."""
    execution_service = get_execution_service()
    if execution_service is None:
        raise HTTPException(status_code=500, detail="Execution service not initialized")
    
    try:
        result = await execution_service.kill_switch()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/positions")
async def get_positions() -> Dict[str, Any]:
    """Get all positions."""
    state_manager = get_state_manager()
    if state_manager is None:
        raise HTTPException(status_code=500, detail="State manager not initialized")
    
    try:
        state = state_manager.get_state()
        return {
            "active": state["trading"]["active_positions"],
            "closed": state["trading"]["closed_positions"][-50:]  # Last 50 closed positions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/positions/{position_id}")
async def get_position(
    position_id: str
) -> Dict[str, Any]:
    """Get a specific position."""
    state_manager = get_state_manager()
    if state_manager is None:
        raise HTTPException(status_code=500, detail="State manager not initialized")
    
    try:
        position = state_manager.get_position(position_id)
        if not position:
            raise HTTPException(status_code=404, detail="Position not found")
        return position
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

