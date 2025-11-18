"""
FastAPI main application.
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
from typing import Dict, Any

from .core.logger import get_logger
from .services_context import initialize_services, get_services

from .api import (
    market_data,
    forecast,
    statistics,
    trading,
    system
)

logger = get_logger(__name__)

# Global service instances
config_manager = None
state_manager = None
market_data_service = None
forecast_service = None
stats_service = None
decision_engine = None
execution_service = None

# WebSocket connections
active_connections: list[WebSocket] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown."""
    global config_manager, state_manager, market_data_service
    global forecast_service, stats_service, decision_engine, execution_service
    
    # Startup
    logger.info("Starting Trading System Backend...")
    
    # Initialize services
    services = initialize_services()
    config_manager = services["config_manager"]
    state_manager = services["state_manager"]
    market_data_service = services["market_data_service"]
    forecast_service = services["forecast_service"]
    stats_service = services["stats_service"]
    decision_engine = services["decision_engine"]
    execution_service = services["execution_service"]
    
    logger.info("Trading System Backend started successfully")
    
    # Start background tasks
    background_task = asyncio.create_task(price_stream_task())
    background_task_2 = asyncio.create_task(position_monitor_task())
    
    yield
    
    # Shutdown
    logger.info("Shutting down Trading System Backend...")
    background_task.cancel()
    background_task_2.cancel()
    logger.info("Trading System Backend shutdown complete")


app = FastAPI(
    title="Trader Coin API",
    description="Multi-forecast trading algorithm API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Services are initialized via services_context
# Routes get services directly from services_context functions


# Include routers
app.include_router(market_data.router)
app.include_router(forecast.router)
app.include_router(statistics.router)
app.include_router(trading.router)
app.include_router(system.router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Trader Coin API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "services": {
            "config": config_manager is not None,
            "state": state_manager is not None,
            "market_data": market_data_service is not None,
            "forecast": forecast_service is not None,
            "stats": stats_service is not None,
            "decision": decision_engine is not None,
            "execution": execution_service is not None
        }
    }


@app.websocket("/ws/price")
async def websocket_price(websocket: WebSocket):
    """WebSocket endpoint for price updates."""
    await websocket.accept()
    active_connections.append(websocket)
    logger.info(f"WebSocket connection established. Total connections: {len(active_connections)}")
    
    try:
        while True:
            # Send price updates
            if market_data_service:
                price = await market_data_service.get_current_price()
                data = {
                    "type": "price",
                    "symbol": market_data_service.symbol,
                    "price": price,
                    "timestamp": asyncio.get_event_loop().time()
                }
                await websocket.send_json(data)
            
            await asyncio.sleep(1)  # Update every second
    
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(active_connections)}")


@app.websocket("/ws/state")
async def websocket_state(websocket: WebSocket):
    """WebSocket endpoint for state updates."""
    await websocket.accept()
    active_connections.append(websocket)
    logger.info(f"State WebSocket connection established. Total connections: {len(active_connections)}")
    
    try:
        while True:
            if state_manager:
                state = state_manager.get_state()
                data = {
                    "type": "state",
                    "data": state,
                    "timestamp": asyncio.get_event_loop().time()
                }
                await websocket.send_json(data)
            
            await asyncio.sleep(2)  # Update every 2 seconds
    
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        logger.info(f"State WebSocket disconnected. Total connections: {len(active_connections)}")


async def broadcast_message(message: Dict[str, Any]):
    """Broadcast message to all WebSocket connections."""
    if not active_connections:
        return
    
    disconnected = []
    for connection in active_connections:
        try:
            await connection.send_json(message)
        except Exception as e:
            logger.error(f"Error sending message to WebSocket: {e}")
            disconnected.append(connection)
    
    # Remove disconnected connections
    for connection in disconnected:
        if connection in active_connections:
            active_connections.remove(connection)


async def price_stream_task():
    """Background task to stream price updates."""
    try:
        while True:
            if market_data_service and active_connections:
                price = await market_data_service.get_current_price()
                message = {
                    "type": "price_update",
                    "symbol": market_data_service.symbol,
                    "price": price
                }
                await broadcast_message(message)
            
            await asyncio.sleep(1)
    
    except asyncio.CancelledError:
        logger.info("Price stream task cancelled")
    except Exception as e:
        logger.error(f"Error in price stream task: {e}")


async def position_monitor_task():
    """Background task to monitor positions and check stop losses."""
    try:
        while True:
            if execution_service and state_manager:
                state = state_manager.get_state()
                if state["system"]["status"] == "ON":
                    closed_positions = await execution_service.check_stop_losses()
                    if closed_positions:
                        message = {
                            "type": "positions_closed",
                            "positions": closed_positions
                        }
                        await broadcast_message(message)
            
            await asyncio.sleep(5)  # Check every 5 seconds
    
    except asyncio.CancelledError:
        logger.info("Position monitor task cancelled")
    except Exception as e:
        logger.error(f"Error in position monitor task: {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
