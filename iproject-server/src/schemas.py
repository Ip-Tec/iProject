"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from .models import UserRole, ComputerStatus, ActivityType, RuleType, SeverityLevel


# Auth schemas
class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: UUID
    username: str
    email: str
    role: UserRole
    created_at: datetime
    
    class Config:
        from_attributes = True


# Computer schemas
class ComputerResponse(BaseModel):
    id: UUID
    machine_name: str
    ip_address: Optional[str]
    mac_address: Optional[str]
    status: ComputerStatus
    last_seen_at: Optional[datetime]
    rustdesk_id: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Screenshot schemas
class ScreenshotResponse(BaseModel):
    id: UUID
    computer_id: UUID
    timestamp: datetime
    window_title: Optional[str]
    active_url: Optional[str]
    image_path: str
    image_size_bytes: Optional[int]
    
    class Config:
        from_attributes = True


# Activity log schemas
class ActivityLogResponse(BaseModel):
    id: UUID
    computer_id: UUID
    timestamp: datetime
    activity_type: ActivityType
    details: Optional[dict]
    
    class Config:
        from_attributes = True


# Command schema
class CommandRequest(BaseModel):
    machine_name: str
    command_type: str  # lock, unlock, message, network_disable, network_enable
    parameters: Optional[dict] = {}


# Alertrule schemas
class AlertRuleCreate(BaseModel):
    rule_type: RuleType
    pattern: str
    severity: SeverityLevel = SeverityLevel.MEDIUM
    enabled: bool = True


class AlertRuleResponse(BaseModel):
    id: UUID
    rule_type: RuleType
    pattern: str
    severity: SeverityLevel
    enabled: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Alert schemas
class AlertResponse(BaseModel):
    id: UUID
    computer_id: UUID
    rule_id: Optional[UUID]
    triggered_at: datetime
    details: Optional[dict]
    resolved: bool
    resolved_at: Optional[datetime]
    
    class Config:
        from_attributes = True
