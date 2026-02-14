"""
SQLAlchemy models for iProject
"""
from sqlalchemy import Column, String, Integer, Boolean, ForeignKey, Enum, DateTime, Text, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID, INET, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from .database import Base


# Enums
class UserRole(str, enum.Enum):
    TEACHER = "teacher"
    ADMIN = "admin"


class ComputerStatus(str, enum.Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    LOCKED = "locked"


class ActivityType(str, enum.Enum):
    URL_VISIT = "url_visit"
    APP_LAUNCH = "app_launch"
    WINDOW_FOCUS = "window_focus"


class RuleType(str, enum.Enum):
    URL_BLACKLIST = "url_blacklist"
    APP_BLACKLIST = "app_blacklist"
    KEYWORD = "keyword"


class SeverityLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.TEACHER)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    alert_rules = relationship("AlertRule", back_populates="creator")
    resolved_alerts = relationship("Alert", foreign_keys="Alert.resolved_by", back_populates="resolver")


class Computer(Base):
    __tablename__ = "computers"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    machine_name = Column(String(100), unique=True, nullable=False, index=True)
    ip_address = Column(INET)
    mac_address = Column(String(17))
    status = Column(Enum(ComputerStatus), nullable=False, default=ComputerStatus.OFFLINE, index=True)
    last_seen_at = Column(TIMESTAMP(timezone=True))
    rustdesk_id = Column(String(100))
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    sessions = relationship("Session", back_populates="computer", cascade="all, delete-orphan")
    screenshots = relationship("Screenshot", back_populates="computer", cascade="all, delete-orphan")
    activity_logs = relationship("ActivityLog", back_populates="computer", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="computer", cascade="all, delete-orphan")


class Student(Base):
    __tablename__ = "students"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id = Column(String(50), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255))
    pin_hash = Column(String(255))
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    sessions = relationship("Session", back_populates="student")


class Session(Base):
    __tablename__ = "sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    computer_id = Column(UUID(as_uuid=True), ForeignKey("computers.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id", ondelete="SET NULL"), index=True)
    started_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    ended_at = Column(TIMESTAMP(timezone=True))
    duration_seconds = Column(Integer)
    
    # Relationships
    computer = relationship("Computer", back_populates="sessions")
    student = relationship("Student", back_populates="sessions")
    screenshots = relationship("Screenshot", back_populates="session")
    activity_logs = relationship("ActivityLog", back_populates="session")


class Screenshot(Base):
    __tablename__ = "screenshots"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    computer_id = Column(UUID(as_uuid=True), ForeignKey("computers.id", ondelete="CASCADE"), nullable=False, index=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id", ondelete="SET NULL"), index=True)
    timestamp = Column(TIMESTAMP(timezone=True), server_default=func.now(), index=True)
    window_title = Column(String(500))
    active_url = Column(Text)
    image_path = Column(String(500), nullable=False)
    image_size_bytes = Column(Integer)
    
    # Relationships
    computer = relationship("Computer", back_populates="screenshots")
    session = relationship("Session", back_populates="screenshots")


class ActivityLog(Base):
    __tablename__ = "activity_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    computer_id = Column(UUID(as_uuid=True), ForeignKey("computers.id", ondelete="CASCADE"), nullable=False, index=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id", ondelete="SET NULL"), index=True)
    timestamp = Column(TIMESTAMP(timezone=True), server_default=func.now(), index=True)
    activity_type = Column(Enum(ActivityType), nullable=False)
    details = Column(JSONB)
    
    # Relationships
    computer = relationship("Computer", back_populates="activity_logs")
    session = relationship("Session", back_populates="activity_logs")


class AlertRule(Base):
    __tablename__ = "alert_rules"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_type = Column(Enum(RuleType), nullable=False)
    pattern = Column(Text, nullable=False)
    severity = Column(Enum(SeverityLevel), nullable=False, default=SeverityLevel.MEDIUM)
    enabled = Column(Boolean, default=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    creator = relationship("User", back_populates="alert_rules")
    alerts = relationship("Alert", back_populates="rule")


class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    computer_id = Column(UUID(as_uuid=True), ForeignKey("computers.id", ondelete="CASCADE"), nullable=False, index=True)
    rule_id = Column(UUID(as_uuid=True), ForeignKey("alert_rules.id", ondelete="SET NULL"))
    triggered_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    details = Column(JSONB)
    resolved = Column(Boolean, default=False, index=True)
    resolved_at = Column(TIMESTAMP(timezone=True))
    resolved_by = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    
    # Relationships
    computer = relationship("Computer", back_populates="alerts")
    rule = relationship("AlertRule", back_populates="alerts")
    resolver = relationship("User", foreign_keys=[resolved_by], back_populates="resolved_alerts")
