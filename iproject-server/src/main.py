"""
iProject Server - Main Application
"""
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging
from .config import settings
from .api_routes import router
from .websocket_agent import agent_websocket_endpoint
from .websocket_dashboard import dashboard_websocket_endpoint
from .alert_engine import alert_engine

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting iProject Server...")
    
    # Start alert engine
    import asyncio
    alert_task = asyncio.create_task(alert_engine.start())
    
    yield
    
    # Shutdown
    logger.info("Shutting down iProject Server...")
    await alert_engine.stop()
    alert_task.cancel()


# Create FastAPI application
app = FastAPI(
    title="iProject Server",
    description="School Computer Monitoring & Control System",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)


# WebSocket endpoints
@app.websocket("/ws/agent/{machine_name}")
async def websocket_agent(websocket: WebSocket, machine_name: str):
    """WebSocket endpoint for agent connections"""
    await agent_websocket_endpoint(websocket, machine_name)


@app.websocket("/ws/dashboard")
async def websocket_dashboard(websocket: WebSocket):
    """WebSocket endpoint for dashboard connections"""
    await dashboard_websocket_endpoint(websocket)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "application": "iProject Server",
        "version": "1.0.0",
        "status": "running"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )
