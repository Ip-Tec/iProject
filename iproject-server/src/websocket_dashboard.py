"""
WebSocket manager for dashboard connections
"""
import asyncio
import json
from typing import Dict, Set
from fastapi import WebSocket, WebSocketDisconnect
import logging

logger = logging.getLogger(__name__)


class DashboardConnectionManager:
    def __init__(self):
        # Set of active dashboard connections
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        """Accept a new dashboard connection"""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"Dashboard connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove a dashboard connection"""
        self.active_connections.discard(websocket)
        logger.info(f"Dashboard disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Broadcast a message to all connected dashboards"""
        disconnected = set()
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Failed to send to dashboard: {e}")
                disconnected.add(connection)
        
        # Remove disconnected clients
        self.active_connections -= disconnected
    
    async def broadcast_screenshot_update(self, data: dict):
        """Broadcast a screenshot update"""
        await self.broadcast({
            "type": "screenshot_update",
            "data": data
        })
    
    async def broadcast_status_update(self, machine_name: str, status: str):
        """Broadcast a computer status update"""
        await self.broadcast({
            "type": "status_update",
            "data": {
                "machine_name": machine_name,
                "status": status
            }
        })
    
    async def broadcast_alert(self, alert_data: dict):
        """Broadcast an alert notification"""
        await self.broadcast({
            "type": "alert",
            "data": alert_data
        })
    
    async def send_to_specific(self, websocket: WebSocket, message: dict):
        """Send a message to a specific dashboard"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Failed to send to specific dashboard: {e}")


# Global dashboard connection manager
dashboard_manager = DashboardConnectionManager()


async def dashboard_websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for dashboard connections"""
    await dashboard_manager.connect(websocket)
    
    try:
        while True:
            # Keep connection alive and listen for any dashboard requests
            data = await websocket.receive_json()
            
            # Handle any dashboard-specific requests here
            message_type = data.get("type")
            
            if message_type == "ping":
                await dashboard_manager.send_to_specific(websocket, {"type": "pong"})
            
    except WebSocketDisconnect:
        logger.info("Dashboard disconnected normally")
    except Exception as e:
        logger.error(f"Error in dashboard websocket: {e}")
    finally:
        dashboard_manager.disconnect(websocket)
