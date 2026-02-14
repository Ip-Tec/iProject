"""
WebSocket manager for agent connections
"""
import asyncio
import json
from datetime import datetime
from typing import Dict
from fastapi import WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from .models import Computer, Screenshot, ActivityLog, ComputerStatus, ActivityType
from .storage import storage_manager
from .database import AsyncSessionLocal
import logging

logger = logging.getLogger(__name__)


class AgentConnectionManager:
    def __init__(self):
        # Dictionary to store active connections: {machine_name: WebSocket}
        self.active_connections: Dict[str, WebSocket] = {}
        # Dictionary to store command queues: {machine_name: asyncio.Queue}
        self.command_queues: Dict[str, asyncio.Queue] = {}
    
    async def connect(self, machine_name: str, websocket: WebSocket):
        """Accept a new agent connection"""
        await websocket.accept()
        self.active_connections[machine_name] = websocket
        self.command_queues[machine_name] = asyncio.Queue()
        
        # Update computer status to online
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(Computer).filter(Computer.machine_name == machine_name)
            )
            computer = result.scalar_one_or_none()
            
            if computer:
                computer.status = ComputerStatus.ONLINE
                computer.last_seen_at = datetime.utcnow()
                await db.commit()
            else:
                # Create new computer record
                new_computer = Computer(
                    machine_name=machine_name,
                    status=ComputerStatus.ONLINE,
                    last_seen_at=datetime.utcnow()
                )
                db.add(new_computer)
                await db.commit()
        
        logger.info(f"Agent connected: {machine_name}")
    
    def disconnect(self, machine_name: str):
        """Remove an agent connection"""
        if machine_name in self.active_connections:
            del self.active_connections[machine_name]
        if machine_name in self.command_queues:
            del self.command_queues[machine_name]
        
        # Update computer status to offline (async)
        asyncio.create_task(self._set_offline(machine_name))
        
        logger.info(f"Agent disconnected: {machine_name}")
    
    async def _set_offline(self, machine_name: str):
        """Set computer status to offline"""
        async with AsyncSessionLocal() as db:
            await db.execute(
                update(Computer)
                .where(Computer.machine_name == machine_name)
                .values(status=ComputerStatus.OFFLINE)
            )
            await db.commit()
    
    async def send_command(self, machine_name: str, command: dict) -> bool:
        """Send a command to an agent"""
        if machine_name in self.active_connections:
            try:
                websocket = self.active_connections[machine_name]
                await websocket.send_json(command)
                return True
            except Exception as e:
                logger.error(f"Failed to send command to {machine_name}: {e}")
                return False
        return False
    
    async def process_screenshot(self, machine_name: str, data: dict, db: AsyncSession):
        """Process a screenshot from an agent"""
        try:
            # Get computer
            result = await db.execute(
                select(Computer).filter(Computer.machine_name == machine_name)
            )
            computer = result.scalar_one_or_none()
            
            if not computer:
                logger.error(f"Computer not found: {machine_name}")
                return
            
            # Update last seen
            computer.last_seen_at = datetime.utcnow()
            
            # Save screenshot to storage
            timestamp = datetime.fromisoformat(data.get("timestamp", datetime.utcnow().isoformat()))
            image_path, image_size = await storage_manager.save_screenshot(
                machine_name=machine_name,
                screenshot_b64=data["screenshot_b64"],
                timestamp=timestamp
            )
            
            # Save to database
            screenshot = Screenshot(
                computer_id=computer.id,
                timestamp=timestamp,
                window_title=data.get("window_title"),
                active_url=data.get("active_url"),
                image_path=image_path,
                image_size_bytes=image_size
            )
            db.add(screenshot)
            
            # Log activity if URL or window changed
            if data.get("active_url"):
                activity_log = ActivityLog(
                    computer_id=computer.id,
                    activity_type=ActivityType.URL_VISIT,
                    details={"url": data["active_url"], "title": data.get("window_title")}
                )
                db.add(activity_log)
            
            await db.commit()
            
            # Notify dashboard clients (handled by dashboard manager)
            from .websocket_dashboard import dashboard_manager
            await dashboard_manager.broadcast_screenshot_update({
                "machine_name": machine_name,
                "timestamp": timestamp.isoformat(),
                "window_title": data.get("window_title"),
                "active_url": data.get("active_url"),
                "image_path": image_path
            })
            
        except Exception as e:
            logger.error(f"Failed to process screenshot from {machine_name}: {e}")
            await db.rollback()
    
    def is_connected(self, machine_name: str) -> bool:
        """Check if an agent is connected"""
        return machine_name in self.active_connections
    
    def get_connected_agents(self) -> list:
        """Get list of connected agent machine names"""
        return list(self.active_connections.keys())


# Global agent connection manager
agent_manager = AgentConnectionManager()


async def agent_websocket_endpoint(websocket: WebSocket, machine_name: str):
    """WebSocket endpoint for agent connections"""
    await agent_manager.connect(machine_name, websocket)
    
    try:
        async with AsyncSessionLocal() as db:
            while True:
                # Receive data from agent
                data = await websocket.receive_json()
                
                message_type = data.get("type")
                
                if message_type == "screenshot":
                    await agent_manager.process_screenshot(machine_name, data, db)
                
                elif message_type == "heartbeat":
                    # Update last seen
                    await db.execute(
                        update(Computer)
                        .where(Computer.machine_name == machine_name)
                        .values(last_seen_at=datetime.utcnow())
                    )
                    await db.commit()
                
                elif message_type == "status":
                    # Update computer status
                    status = data.get("status")
                    if status in [s.value for s in ComputerStatus]:
                        await db.execute(
                            update(Computer)
                            .where(Computer.machine_name == machine_name)
                            .values(status=status)
                        )
                        await db.commit()
                
    except WebSocketDisconnect:
        logger.info(f"Agent {machine_name} disconnected normally")
    except Exception as e:
        logger.error(f"Error in agent websocket {machine_name}: {e}")
    finally:
        agent_manager.disconnect(machine_name)
