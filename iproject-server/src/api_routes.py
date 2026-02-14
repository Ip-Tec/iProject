"""
REST API routes for iProject
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, and_
from typing import List
from datetime import datetime
from .database import get_db
from .auth import get_current_user, create_access_token, verify_password, require_admin
from .models import User, Computer, Screenshot, ActivityLog, AlertRule, Alert, ComputerStatus
from .schemas import (
    LoginRequest, TokenResponse, UserResponse,
    ComputerResponse, ScreenshotResponse, ActivityLogResponse,
    CommandRequest, AlertRuleCreate, AlertRuleResponse, AlertResponse
)
from .websocket_agent import agent_manager
from .websocket_dashboard import dashboard_manager
from .storage import storage_manager
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")


# ============= Authentication Routes =============
@router.post("/auth/login", response_model=TokenResponse)
async def login(
    credentials: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """Login endpoint for teachers/admins"""
    result = await db.execute(
        select(User).filter(User.username == credentials.username)
    )
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    access_token = create_access_token(data={"sub": user.username, "role": user.role.value})
    
    return TokenResponse(access_token=access_token)


@router.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user


# ============= Computer Routes =============
@router.get("/computers", response_model=List[ComputerResponse])
async def list_computers(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all computers"""
    result = await db.execute(select(Computer).order_by(Computer.machine_name))
    computers = result.scalars().all()
    return computers


@router.get("/computers/{machine_name}", response_model=ComputerResponse)
async def get_computer(
    machine_name: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific computer"""
    result = await db.execute(
        select(Computer).filter(Computer.machine_name == machine_name)
    )
    computer = result.scalar_one_or_none()
    
    if not computer:
        raise HTTPException(status_code=404, detail="Computer not found")
    
    return computer


# ============= Screenshot Routes =============
@router.get("/screenshots/{machine_name}", response_model=List[ScreenshotResponse])
async def get_screenshots(
    machine_name: str,
    limit: int = 1,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get screenshots for a computer"""
    # Get computer
    result = await db.execute(
        select(Computer).filter(Computer.machine_name == machine_name)
    )
    computer = result.scalar_one_or_none()
    
    if not computer:
        raise HTTPException(status_code=404, detail="Computer not found")
    
    # Get screenshots
    result = await db.execute(
        select(Screenshot)
        .filter(Screenshot.computer_id == computer.id)
        .order_by(desc(Screenshot.timestamp))
        .limit(limit)
    )
    screenshots = result.scalars().all()
    
    return screenshots


@router.get("/screenshots/image/{image_path:path}")
async def get_screenshot_image(
    image_path: str,
    current_user: User = Depends(get_current_user)
):
    """Serve a screenshot image file"""
    file_path = storage_manager.get_screenshot_path(image_path)
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    
    return FileResponse(file_path, media_type="image/jpeg")


# ============= Activity Routes =============
@router.get("/activity/{machine_name}", response_model=List[ActivityLogResponse])
async def get_activity(
    machine_name: str,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get activity logs for a computer"""
    # Get computer
    result = await db.execute(
        select(Computer).filter(Computer.machine_name == machine_name)
    )
    computer = result.scalar_one_or_none()
    
    if not computer:
        raise HTTPException(status_code=404, detail="Computer not found")
    
    # Get activity logs
    result = await db.execute(
        select(ActivityLog)
        .filter(ActivityLog.computer_id == computer.id)
        .order_by(desc(ActivityLog.timestamp))
        .limit(limit)
        .offset(offset)
    )
    activities = result.scalars().all()
    
    return activities


# ============= Command Routes =============
@router.post("/command")
async def send_command(
    command: CommandRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Send a command to an agent"""
    # Check if agent is connected
    if not agent_manager.is_connected(command.machine_name):
        raise HTTPException(status_code=404, detail="Agent not connected")
    
    # Prepare command payload
    command_payload = {
        "type": "command",
        "command": command.command_type,
        "parameters": command.parameters
    }
    
    # Send command
    success = await agent_manager.send_command(command.machine_name, command_payload)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to send command")
    
    # Update computer status if lock/unlock
    if command.command_type == "lock":
        await db.execute(
            select(Computer)
            .filter(Computer.machine_name == command.machine_name)
        )
        result = await db.execute(
            select(Computer).filter(Computer.machine_name == command.machine_name)
        )
        computer = result.scalar_one_or_none()
        if computer:
            computer.status = ComputerStatus.LOCKED
            await db.commit()
            
            # Broadcast status update
            await dashboard_manager.broadcast_status_update(command.machine_name, "locked")
    
    elif command.command_type == "unlock":
        result = await db.execute(
            select(Computer).filter(Computer.machine_name == command.machine_name)
        )
        computer = result.scalar_one_or_none()
        if computer:
            computer.status = ComputerStatus.ONLINE
            await db.commit()
            
            # Broadcast status update
            await dashboard_manager.broadcast_status_update(command.machine_name, "online")
    
    return {"success": True, "message": "Command sent successfully"}


# ============= Alert Rule Routes =============
@router.post("/alert-rules", response_model=AlertRuleResponse)
async def create_alert_rule(
    rule: AlertRuleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create a new alert rule (admin only)"""
    new_rule = AlertRule(
        rule_type=rule.rule_type,
        pattern=rule.pattern,
        severity=rule.severity,
        enabled=rule.enabled,
        created_by=current_user.id
    )
    db.add(new_rule)
    await db.commit()
    await db.refresh(new_rule)
    
    return new_rule


@router.get("/alert-rules", response_model=List[AlertRuleResponse])
async def list_alert_rules(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all alert rules"""
    result = await db.execute(select(AlertRule).order_by(desc(AlertRule.created_at)))
    rules = result.scalars().all()
    return rules


# ============= Alert Routes =============
@router.get("/alerts", response_model=List[AlertResponse])
async def list_alerts(
    resolved: bool = False,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List alerts"""
    result = await db.execute(
        select(Alert)
        .filter(Alert.resolved == resolved)
        .order_by(desc(Alert.triggered_at))
        .limit(limit)
    )
    alerts = result.scalars().all()
    return alerts


# ============= Health Check =============
@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "connected_agents": len(agent_manager.get_connected_agents())
    }
