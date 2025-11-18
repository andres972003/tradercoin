"""
Statistics API endpoints.
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from backend.services_context import get_stats_service
from backend.api.models import StatisticsResponse

router = APIRouter(prefix="/statistics", tags=["statistics"])


@router.get("/atr")
async def get_atr(
    period: int = 14,
) -> Dict[str, Any]:
    """Get Average True Range."""
    stats_service = get_stats_service()
    if stats_service is None:
        raise HTTPException(status_code=500, detail="Stats service not initialized")
    
    try:
        atr = await stats_service.calculate_atr(period)
        return {"atr": atr, "period": period}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/volatility")
async def get_volatility(
    period: int = 20,
) -> Dict[str, Any]:
    """Get volatility."""
    stats_service = get_stats_service()
    if stats_service is None:
        raise HTTPException(status_code=500, detail="Stats service not initialized")
    
    try:
        volatility = await stats_service.calculate_volatility(period)
        return {"volatility": volatility, "period": period}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/zscore")
async def get_zscore(
    period: int = 20,
) -> Dict[str, Any]:
    """Get Z-score."""
    stats_service = get_stats_service()
    if stats_service is None:
        raise HTTPException(status_code=500, detail="Stats service not initialized")
    
    try:
        zscore = await stats_service.calculate_zscore(period)
        return {"zscore": zscore, "period": period}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/residuals")
async def get_residuals() -> Dict[str, Any]:
    """Get residuals."""
    stats_service = get_stats_service()
    if stats_service is None:
        raise HTTPException(status_code=500, detail="Stats service not initialized")
    
    try:
        residuals = await stats_service.calculate_residuals()
        return {"residuals": residuals}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/mean-reversion-score")
async def get_mean_reversion_score() -> Dict[str, Any]:
    """Get mean reversion score."""
    stats_service = get_stats_service()
    if stats_service is None:
        raise HTTPException(status_code=500, detail="Stats service not initialized")
    
    try:
        score = await stats_service.calculate_mean_reversion_score()
        return {"mean_reversion_score": score}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/all")
async def get_all_statistics() -> Dict[str, Any]:
    """Get all statistics."""
    stats_service = get_stats_service()
    if stats_service is None:
        raise HTTPException(status_code=500, detail="Stats service not initialized")
    
    try:
        stats = await stats_service.get_all_statistics()
        validation = stats_service.validate_statistics(stats)
        return {
            **stats,
            "validation": validation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

