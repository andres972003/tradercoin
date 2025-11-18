"""
Market data API endpoints.
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List
from backend.services_context import get_market_data_service

router = APIRouter(prefix="/market-data", tags=["market-data"])


@router.get("/klines/{interval}")
async def get_klines(
    interval: str,
    limit: int = 500
) -> List[Dict[str, Any]]:
    """Get candlestick data for a specific interval."""
    market_data = get_market_data_service()
    if market_data is None:
        raise HTTPException(status_code=500, detail="Market data service not initialized")
    
    valid_intervals = ["15m", "1h", "4h", "1d"]
    if interval not in valid_intervals:
        raise HTTPException(status_code=400, detail=f"Invalid interval. Must be one of: {valid_intervals}")
    
    try:
        klines = await market_data.get_klines(interval, limit)
        return klines
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/klines")
async def get_all_klines(
    limit: int = 500
) -> Dict[str, List[Dict[str, Any]]]:
    """Get klines for all intervals."""
    market_data = get_market_data_service()
    if market_data is None:
        raise HTTPException(status_code=500, detail="Market data service not initialized")
    
    try:
        return await market_data.get_all_klines(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/price")
async def get_current_price() -> Dict[str, Any]:
    """Get current price."""
    market_data = get_market_data_service()
    if market_data is None:
        raise HTTPException(status_code=500, detail="Market data service not initialized")
    
    try:
        price = await market_data.get_current_price()
        return {"symbol": market_data.symbol, "price": price}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/orderbook")
async def get_orderbook(
    limit: int = 20
) -> Dict[str, Any]:
    """Get order book."""
    market_data = get_market_data_service()
    if market_data is None:
        raise HTTPException(status_code=500, detail="Market data service not initialized")
    
    try:
        return await market_data.get_orderbook(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trades")
async def get_trades(
    limit: int = 100
) -> List[Dict[str, Any]]:
    """Get recent trades."""
    market_data = get_market_data_service()
    if market_data is None:
        raise HTTPException(status_code=500, detail="Market data service not initialized")
    
    try:
        return await market_data.get_trades(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

