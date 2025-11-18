"""
System API endpoints.
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from backend.services_context import get_state_manager, get_config_manager
from backend.api.models import ConfigUpdateRequest, BinanceConfigRequest

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/state")
async def get_state() -> Dict[str, Any]:
    """Get current system state."""
    state_manager = get_state_manager()
    if state_manager is None:
        raise HTTPException(status_code=500, detail="State manager not initialized")
    
    try:
        return state_manager.get_state()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/status")
async def update_status(
    status: str
) -> Dict[str, Any]:
    """Update system status (ON/OFF/PANIC)."""
    state_manager = get_state_manager()
    if state_manager is None:
        raise HTTPException(status_code=500, detail="State manager not initialized")
    
    valid_statuses = ["ON", "OFF", "PANIC"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    try:
        state_manager.update_system_status(status)
        return {
            "success": True,
            "status": status,
            "message": f"System status updated to {status}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/mode")
async def update_mode(
    mode: str
) -> Dict[str, Any]:
    """Update trading mode (MANUAL/AUTO)."""
    state_manager = get_state_manager()
    if state_manager is None:
        raise HTTPException(status_code=500, detail="State manager not initialized")
    
    valid_modes = ["MANUAL", "AUTO"]
    if mode not in valid_modes:
        raise HTTPException(status_code=400, detail=f"Invalid mode. Must be one of: {valid_modes}")
    
    try:
        state_manager.update_trading_mode(mode)
        return {
            "success": True,
            "mode": mode,
            "message": f"Trading mode updated to {mode}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/config")
async def get_config() -> Dict[str, Any]:
    """Get system configuration."""
    config_manager = get_config_manager()
    if config_manager is None:
        raise HTTPException(status_code=500, detail="Config manager not initialized")
    
    try:
        return config_manager.load_config()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/config")
async def update_config(
    request: ConfigUpdateRequest
) -> Dict[str, Any]:
    """Update configuration."""
    config_manager = get_config_manager()
    if config_manager is None:
        raise HTTPException(status_code=500, detail="Config manager not initialized")
    
    try:
        success = config_manager.update_config(request.section, request.key, request.value)
        return {
            "success": success,
            "section": request.section,
            "key": request.key,
            "value": request.value
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/binance/validate")
async def validate_binance_credentials(
    request: BinanceConfigRequest
) -> Dict[str, Any]:
    """Validate Binance API credentials."""
    config_manager = get_config_manager()
    if config_manager is None:
        raise HTTPException(status_code=500, detail="Config manager not initialized")
    
    try:
        valid = config_manager.validate_binance_credentials(request.api_key, request.api_secret)
        
        if valid:
            # Save credentials if valid
            config_manager.update_config("binance", "api_key", request.api_key)
            config_manager.update_config("binance", "api_secret", request.api_secret)
        
        return {
            "valid": valid,
            "message": "Credentials validated successfully" if valid else "Invalid credentials"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/panic")
async def panic_mode() -> Dict[str, Any]:
    """Activate panic mode."""
    state_manager = get_state_manager()
    if state_manager is None:
        raise HTTPException(status_code=500, detail="State manager not initialized")
    
    try:
        state_manager.panic_mode()
        return {
            "success": True,
            "message": "Panic mode activated"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

