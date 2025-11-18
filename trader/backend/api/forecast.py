"""
Forecast API endpoints.
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Dict, Any, List
from backend.services_context import get_forecast_service
from backend.api.models import ForecastResponse

router = APIRouter(prefix="/forecast", tags=["forecast"])


@router.get("/15m")
async def forecast_15m(
    horizon: int = 4,
) -> Dict[str, Any]:
    """Get 15m forecast."""
    forecast_service = get_forecast_service()
    if forecast_service is None:
        raise HTTPException(status_code=500, detail="Forecast service not initialized")
    
    try:
        forecast = await forecast_service.forecast_15m(horizon)
        return forecast
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/1h")
async def forecast_1h(
    horizon: int = 4,
) -> Dict[str, Any]:
    """Get 1h forecast."""
    forecast_service = get_forecast_service()
    if forecast_service is None:
        raise HTTPException(status_code=500, detail="Forecast service not initialized")
    
    try:
        forecast = await forecast_service.forecast_1h(horizon)
        return forecast
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/4h")
async def forecast_4h(
    horizon: int = 6,
) -> Dict[str, Any]:
    """Get 4h forecast."""
    forecast_service = get_forecast_service()
    if forecast_service is None:
        raise HTTPException(status_code=500, detail="Forecast service not initialized")
    
    try:
        forecast = await forecast_service.forecast_4h(horizon)
        return forecast
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/1d")
async def forecast_1d(
    horizon: int = 7,
) -> Dict[str, Any]:
    """Get 1d forecast."""
    forecast_service = get_forecast_service()
    if forecast_service is None:
        raise HTTPException(status_code=500, detail="Forecast service not initialized")
    
    try:
        forecast = await forecast_service.forecast_1d(horizon)
        return forecast
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/all")
async def get_all_forecasts(
) -> Dict[str, Any]:
    """Get all forecasts."""
    forecast_service = get_forecast_service()
    if forecast_service is None:
        raise HTTPException(status_code=500, detail="Forecast service not initialized")
    
    try:
        forecasts = await forecast_service.get_all_forecasts()
        return forecasts
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/models/upload/{interval}")
async def upload_model(
    interval: str,
    file: UploadFile = File(...)
) -> Dict[str, Any]:
    """Upload a forecast model."""
    forecast_service = get_forecast_service()
    if forecast_service is None:
        raise HTTPException(status_code=500, detail="Forecast service not initialized")
    
    valid_intervals = ["15m", "1h", "4h", "1d"]
    if interval not in valid_intervals:
        raise HTTPException(status_code=400, detail=f"Invalid interval. Must be one of: {valid_intervals}")
    
    try:
        # Save uploaded file
        from pathlib import Path
        model_dir = Path("trader/models")
        model_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = model_dir / f"{interval}_{file.filename}"
        content = await file.read()
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Load model
        success = forecast_service.load_model(interval, str(file_path))
        
        if success:
            return {
                "success": True,
                "interval": interval,
                "file_path": str(file_path),
                "message": "Model uploaded and loaded successfully"
            }
        else:
            return {
                "success": False,
                "message": "Failed to load model"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models/{interval}/status")
async def get_model_status(
    interval: str
) -> Dict[str, Any]:
    """Get model status."""
    forecast_service = get_forecast_service()
    if forecast_service is None:
        raise HTTPException(status_code=500, detail="Forecast service not initialized")
    
    try:
        status = forecast_service.get_model_status(interval)
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models/list")
async def list_models() -> List[str]:
    """List available models."""
    forecast_service = get_forecast_service()
    if forecast_service is None:
        raise HTTPException(status_code=500, detail="Forecast service not initialized")
    
    try:
        models = forecast_service.list_available_models()
        return models
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

