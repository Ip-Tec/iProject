"""
Alert engine for monitoring and triggering alerts
"""
import asyncio
import re
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .models import AlertRule, Alert, ActivityLog, Computer
from .database import AsyncSessionLocal
from .websocket_dashboard import dashboard_manager
import logging

logger = logging.getLogger(__name__)


class AlertEngine:
    def __init__(self):
        self.running = False
        self.check_interval = 5  # seconds
    
    async def start(self):
        """Start the alert engine"""
        self.running = True
        logger.info("Alert engine started")
        
        while self.running:
            try:
                await self.check_alerts()
            except Exception as e:
                logger.error(f"Error in alert engine: {e}")
            
            await asyncio.sleep(self.check_interval)
    
    async def stop(self):
        """Stop the alert engine"""
        self.running = False
        logger.info("Alert engine stopped")
    
    async def check_alerts(self):
        """Check for alert conditions"""
        async with AsyncSessionLocal() as db:
            # Get enabled alert rules
            result = await db.execute(
                select(AlertRule).filter(AlertRule.enabled == True)
            )
            rules = result.scalars().all()
            
            if not rules:
                return
            
            # Get recent activity logs (last 10 seconds)
            from datetime import datetime, timedelta
            cutoff_time = datetime.utcnow() - timedelta(seconds=10)
            
            result = await db.execute(
                select(ActivityLog)
                .filter(ActivityLog.timestamp >= cutoff_time)
                .order_by(ActivityLog.timestamp.desc())
            )
            activities = result.scalars().all()
            
            # Check each activity against rules
            for activity in activities:
                for rule in rules:
                    if await self.check_rule(activity, rule, db):
                        # Trigger alert
                        await self.trigger_alert(activity, rule, db)
    
    async def check_rule(self, activity: ActivityLog, rule: AlertRule, db: AsyncSession) -> bool:
        """Check if an activity matches a rule"""
        try:
            if rule.rule_type.value == "url_blacklist":
                # Check URL against pattern
                url = activity.details.get("url", "") if activity.details else ""
                if url and re.search(rule.pattern, url, re.IGNORECASE):
                    return True
            
            elif rule.rule_type.value == "app_blacklist":
                # Check window title against pattern
                title = activity.details.get("title", "") if activity.details else ""
                if title and re.search(rule.pattern, title, re.IGNORECASE):
                    return True
            
            elif rule.rule_type.value == "keyword":
                # Check any text content against pattern
                details_str = str(activity.details) if activity.details else ""
                if re.search(rule.pattern, details_str, re.IGNORECASE):
                    return True
        
        except Exception as e:
            logger.error(f"Error checking rule {rule.id}: {e}")
        
        return False
    
    async def trigger_alert(self, activity: ActivityLog, rule: AlertRule, db: AsyncSession):
        """Trigger an alert"""
        # Check if alert already exists for this activity
        result = await db.execute(
            select(Alert).filter(
                Alert.computer_id == activity.computer_id,
                Alert.rule_id == rule.id,
                Alert.resolved == False,
                Alert.triggered_at >= activity.timestamp
            )
        )
        existing_alert = result.scalar_one_or_none()
        
        if existing_alert:
            # Alert already exists, don't duplicate
            return
        
        # Create new alert
        alert = Alert(
            computer_id=activity.computer_id,
            rule_id=rule.id,
            details=activity.details,
            resolved=False
        )
        db.add(alert)
        await db.commit()
        await db.refresh(alert)
        
        # Get computer info
        result = await db.execute(
            select(Computer).filter(Computer.id == activity.computer_id)
        )
        computer = result.scalar_one_or_none()
        
        if computer:
            # Broadcast alert to dashboards
            await dashboard_manager.broadcast_alert({
                "alert_id": str(alert.id),
                "machine_name": computer.machine_name,
                "rule_type": rule.rule_type.value,
                "severity": rule.severity.value,
                "pattern": rule.pattern,
                "details": activity.details,
                "triggered_at": alert.triggered_at.isoformat()
            })
            
            logger.info(f"Alert triggered for {computer.machine_name}: {rule.rule_type.value}")


# Global alert engine instance
alert_engine = AlertEngine()
