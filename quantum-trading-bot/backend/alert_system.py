"""
Advanced Alert System for Quantum Trading Bot
Real-time notifications across multiple channels
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from enum import Enum
from dataclasses import dataclass, asdict
import json
import asyncio
from uuid import uuid4

import numpy as np
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc

from database import get_db
from auth import get_current_user
from pydantic import BaseModel, EmailStr


class AlertType(Enum):
    PRICE = "price"
    VOLUME = "volume"
    RSI = "rsi"
    MACD = "macd"
    MOVING_AVERAGE = "moving_average"
    BOLLINGER_BANDS = "bollinger_bands"
    QUANTUM_SIGNAL = "quantum_signal"
    NEWS_SENTIMENT = "news_sentiment"
    PORTFOLIO_VALUE = "portfolio_value"
    RISK_THRESHOLD = "risk_threshold"


class AlertCondition(Enum):
    ABOVE = "above"
    BELOW = "below"
    EQUALS = "equals"
    CROSSES_ABOVE = "crosses_above"
    CROSSES_BELOW = "crosses_below"
    PERCENTAGE_CHANGE = "percentage_change"


class AlertPriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class AlertStatus(Enum):
    ACTIVE = "active"
    TRIGGERED = "triggered"
    EXPIRED = "expired"
    DISABLED = "disabled"


class NotificationChannel(Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    SLACK = "slack"
    DISCORD = "discord"
    WEBHOOK = "webhook"


@dataclass
class AlertConfig:
    """Configuration for alert conditions and thresholds"""
    symbol: str
    alert_type: AlertType
    condition: AlertCondition
    threshold_value: float
    threshold_percentage: Optional[float] = None
    time_window: Optional[int] = None  # in minutes
    cooldown_period: int = 300  # seconds before same alert can trigger again
    priority: AlertPriority = AlertPriority.MEDIUM
    description: Optional[str] = None


@dataclass
class AlertEvent:
    """Alert event data structure"""
    id: str
    config: AlertConfig
    current_value: float
    triggered_at: datetime
    status: AlertStatus
    message: str
    additional_data: Optional[Dict[str, Any]] = None


class AlertEngine:
    """Advanced Alert Engine with real-time monitoring"""
    
    def __init__(self, db: Session):
        self.db = db
        self.active_alerts: Dict[str, AlertEvent] = {}
        self.alert_history: List[AlertEvent] = []
        self.last_trigger_times: Dict[str, datetime] = {}
        
    async def create_alert(self, config: AlertConfig, user_id: str, channels: List[NotificationChannel]) -> str:
        """Create a new alert with specified notification channels"""
        alert_id = str(uuid4())
        
        # Store alert configuration in database
        alert_data = {
            "id": alert_id,
            "user_id": user_id,
            "symbol": config.symbol,
            "alert_type": config.alert_type.value,
            "condition": config.condition.value,
            "threshold_value": config.threshold_value,
            "threshold_percentage": config.threshold_percentage,
            "time_window": config.time_window,
            "cooldown_period": config.cooldown_period,
            "priority": config.priority.value,
            "description": config.description,
            "channels": [ch.value for ch in channels],
            "status": AlertStatus.ACTIVE.value,
            "created_at": datetime.utcnow()
        }
        
        # Save to database (implement database schema as needed)
        await self._save_alert_to_db(alert_data)
        
        # Start monitoring if alert is price-based
        if config.alert_type in [AlertType.PRICE, AlertType.VOLUME, AlertType.RSI, AlertType.MACD]:
            asyncio.create_task(self._monitor_alert(alert_id, config))
            
        return alert_id
    
    async def _monitor_alert(self, alert_id: str, config: AlertConfig):
        """Monitor an alert condition continuously"""
        while True:
            try:
                # Get current market data
                current_data = await self._get_market_data(config.symbol, config.alert_type)
                
                if current_data is None:
                    await asyncio.sleep(60)  # Wait 1 minute before retrying
                    continue
                
                # Check if alert condition is met
                if await self._check_alert_condition(config, current_data):
                    # Check cooldown period
                    if self._is_in_cooldown(alert_id):
                        await asyncio.sleep(60)
                        continue
                    
                    # Create alert event
                    alert_event = await self._create_alert_event(alert_id, config, current_data)
                    
                    # Send notifications
                    await self._send_notifications(alert_event)
                    
                    # Update last trigger time
                    self.last_trigger_times[alert_id] = datetime.utcnow()
                    
                    # Sleep for cooldown period
                    await asyncio.sleep(config.cooldown_period)
                
                else:
                    # Sleep for shorter interval to check again
                    await asyncio.sleep(30)
                    
            except Exception as e:
                print(f"Error monitoring alert {alert_id}: {e}")
                await asyncio.sleep(300)  # Wait 5 minutes on error
    
    async def _get_market_data(self, symbol: str, alert_type: AlertType) -> Optional[Dict[str, float]]:
        """Fetch current market data for the specified symbol and alert type"""
        try:
            # Mock implementation - replace with real market data API
            data = {
                AlertType.PRICE: {"value": 2750.0 + np.random.normal(0, 50)},
                AlertType.VOLUME: {"value": 1000000 + np.random.normal(0, 200000)},
                AlertType.RSI: {"value": np.random.uniform(20, 80)},
                AlertType.MACD: {"value": np.random.uniform(-5, 5)},
                AlertType.MOVING_AVERAGE: {"value": 2650.0 + np.random.normal(0, 30)},
                AlertType.BOLLINGER_BANDS: {"upper": 2800, "lower": 2500, "middle": 2650},
            }
            
            return data.get(alert_type)
            
        except Exception as e:
            print(f"Error fetching market data for {symbol}: {e}")
            return None
    
    async def _check_alert_condition(self, config: AlertConfig, current_data: Dict[str, float]) -> bool:
        """Check if the alert condition is satisfied"""
        current_value = current_data["value"]
        threshold = config.threshold_value
        
        if config.alert_type == AlertType.PRICE:
            return self._evaluate_condition(current_value, threshold, config.condition)
            
        elif config.alert_type == AlertType.VOLUME:
            return self._evaluate_condition(current_value, threshold, config.condition)
            
        elif config.alert_type == AlertType.RSI:
            return self._evaluate_condition(current_value, threshold, config.condition)
            
        elif config.alert_type == AlertType.MACD:
            return self._evaluate_condition(current_value, threshold, config.condition)
            
        elif config.alert_type == AlertType.BOLLINGER_BANDS:
            upper = current_data["upper"]
            lower = current_data["lower"]
            return current_value >= upper or current_value <= lower
            
        return False
    
    def _evaluate_condition(self, current: float, threshold: float, condition: AlertCondition) -> bool:
        """Evaluate alert condition"""
        tolerance = 0.01  # 0.01% tolerance
        
        if condition == AlertCondition.ABOVE:
            return current > threshold
        elif condition == AlertCondition.BELOW:
            return current < threshold
        elif condition == AlertCondition.EQUALS:
            return abs(current - threshold) < tolerance
        elif condition == AlertCondition.PERCENTAGE_CHANGE:
            return abs((current - threshold) / threshold) > config.threshold_percentage / 100
        
        return False
    
    def _is_in_cooldown(self, alert_id: str) -> bool:
        """Check if alert is in cooldown period"""
        if alert_id not in self.last_trigger_times:
            return False
        
        last_trigger = self.last_trigger_times[alert_id]
        cooldown_elapsed = (datetime.utcnow() - last_trigger).total_seconds()
        
        # Get cooldown period from alert config
        # This is a simplified version - in reality, you'd fetch from database
        cooldown_period = 300  # 5 minutes default
        
        return cooldown_elapsed < cooldown_period
    
    async def _create_alert_event(self, alert_id: str, config: AlertConfig, current_data: Dict[str, float]) -> AlertEvent:
        """Create an alert event when condition is triggered"""
        event_id = str(uuid4())
        current_value = current_data["value"]
        
        # Create descriptive message
        message = f"Alert triggered for {config.symbol}: {config.alert_type.value} is {current_value:.2f}"
        if config.description:
            message += f" - {config.description}"
        
        alert_event = AlertEvent(
            id=event_id,
            config=config,
            current_value=current_value,
            triggered_at=datetime.utcnow(),
            status=AlertStatus.TRIGGERED,
            message=message,
            additional_data={
                "previous_value": None,  # Would be fetched from historical data
                "percent_change": None,
                "volume": current_data.get("volume", 0)
            }
        )
        
        self.alert_history.append(alert_event)
        return alert_event
    
    async def _send_notifications(self, alert_event: AlertEvent):
        """Send alert notifications through all configured channels"""
        # Get user's notification preferences from database
        channels = await self._get_user_channels(alert_event.config.symbol)  # This would be user-specific
        
        # Default to email and push notifications
        default_channels = [NotificationChannel.EMAIL, NotificationChannel.PUSH]
        
        for channel in channels if channels else default_channels:
            try:
                if channel == NotificationChannel.EMAIL:
                    await self._send_email_notification(alert_event)
                elif channel == NotificationChannel.SMS:
                    await self._send_sms_notification(alert_event)
                elif channel == NotificationChannel.PUSH:
                    await self._send_push_notification(alert_event)
                elif channel == NotificationChannel.SLACK:
                    await self._send_slack_notification(alert_event)
                elif channel == NotificationChannel.DISCORD:
                    await self._send_discord_notification(alert_event)
                elif channel == NotificationChannel.WEBHOOK:
                    await self._send_webhook_notification(alert_event)
                    
            except Exception as e:
                print(f"Failed to send notification via {channel.value}: {e}")
    
    async def _send_email_notification(self, alert_event: AlertEvent):
        """Send email notification"""
        # Mock implementation - integrate with email service
        print(f"📧 Email Alert: {alert_event.message}")
        
        # Example implementation with aiosmtplib:
        # await send_email(
        #     to="user@example.com",
        #     subject=f"Trading Alert: {alert_event.config.symbol}",
        #     body=f"{alert_event.message}\n\nTriggered at: {alert_event.triggered_at}"
        # )
    
    async def _send_sms_notification(self, alert_event: AlertEvent):
        """Send SMS notification"""
        # Mock implementation - integrate with Twilio
        print(f"📱 SMS Alert: {alert_event.message}")
    
    async def _send_push_notification(self, alert_event: AlertEvent):
        """Send push notification to mobile app"""
        # Mock implementation - integrate with Firebase
        print(f"🔔 Push Alert: {alert_event.message}")
        
        # Would send to FCM (Firebase Cloud Messaging) or similar
        # notification_data = {
        #     "title": f"Trading Alert: {alert_event.config.symbol}",
        #     "body": alert_event.message,
        #     "data": {
        #         "alert_id": alert_event.id,
        #         "symbol": alert_event.config.symbol,
        #         "alert_type": alert_event.config.alert_type.value
        #     }
        # }
        # await send_fcm_notification(user_token, notification_data)
    
    async def _send_slack_notification(self, alert_event: AlertEvent):
        """Send Slack notification"""
        # Mock implementation - integrate with Slack SDK
        print(f"💬 Slack Alert: {alert_event.message}")
    
    async def _send_discord_notification(self, alert_event: AlertEvent):
        """Send Discord notification"""
        # Mock implementation - integrate with discord.py
        print(f"🎮 Discord Alert: {alert_event.message}")
    
    async def _send_webhook_notification(self, alert_event: AlertEvent):
        """Send webhook notification"""
        # Mock implementation - send HTTP POST to webhook URL
        print(f"🔗 Webhook Alert: {alert_event.message}")
        
        # payload = {
        #     "alert_id": alert_event.id,
        #     "message": alert_event.message,
        #     "timestamp": alert_event.triggered_at.isoformat(),
        #     "data": asdict(alert_event)
        # }
        # await send_webhook(webhook_url, payload)
    
    async def _get_user_channels(self, symbol: str) -> List[NotificationChannel]:
        """Get user's notification channel preferences"""
        # Mock implementation - fetch from user settings
        return [NotificationChannel.EMAIL, NotificationChannel.PUSH]
    
    async def _save_alert_to_db(self, alert_data: Dict[str, Any]):
        """Save alert configuration to database"""
        # Mock implementation - replace with actual database operations
        print(f"Saving alert to database: {alert_data['id']}")
    
    def get_alert_history(self, user_id: str, limit: int = 100) -> List[AlertEvent]:
        """Get alert history for a user"""
        return [event for event in self.alert_history if event.config.symbol][-limit:]
    
    def get_active_alerts(self, user_id: str) -> List[AlertEvent]:
        """Get all active alerts for a user"""
        return [event for event in self.active_alerts.values() if event.config.symbol]
    
    async def disable_alert(self, alert_id: str) -> bool:
        """Disable an active alert"""
        if alert_id in self.active_alerts:
            self.active_alerts[alert_id].status = AlertStatus.DISABLED
            return True
        return False
    
    async def delete_alert(self, alert_id: str) -> bool:
        """Delete an alert completely"""
        if alert_id in self.active_alerts:
            del self.active_alerts[alert_id]
            return True
        return False


class AlertAPI:
    """REST API for alert management"""
    
    def __init__(self, db: Session):
        self.alert_engine = AlertEngine(db)
    
    async def create_price_alert(
        self,
        symbol: str,
        condition: str,
        threshold: float,
        user_id: str,
        description: Optional[str] = None
    ) -> str:
        """Create a price-based alert"""
        config = AlertConfig(
            symbol=symbol,
            alert_type=AlertType.PRICE,
            condition=AlertCondition(condition),
            threshold_value=threshold,
            description=description
        )
        
        channels = [NotificationChannel.EMAIL, NotificationChannel.PUSH]
        return await self.alert_engine.create_alert(config, user_id, channels)
    
    async def create_rsi_alert(
        self,
        symbol: str,
        condition: str,
        threshold: float,
        user_id: str,
        description: Optional[str] = None
    ) -> str:
        """Create an RSI-based alert"""
        config = AlertConfig(
            symbol=symbol,
            alert_type=AlertType.RSI,
            condition=AlertCondition(condition),
            threshold_value=threshold,
            description=description
        )
        
        channels = [NotificationChannel.EMAIL, NotificationChannel.PUSH]
        return await self.alert_engine.create_alert(config, user_id, channels)
    
    async def create_quantum_signal_alert(
        self,
        symbol: str,
        signal_type: str,
        user_id: str,
        description: Optional[str] = None
    ) -> str:
        """Create a quantum signal-based alert"""
        config = AlertConfig(
            symbol=symbol,
            alert_type=AlertType.QUANTUM_SIGNAL,
            condition=AlertCondition.EQUALS,
            threshold_value=1.0 if signal_type == "buy" else -1.0,
            description=description
        )
        
        channels = [NotificationChannel.EMAIL, NotificationChannel.PUSH, NotificationChannel.SLACK]
        return await self.alert_engine.create_alert(config, user_id, channels)


# Pydantic models for API
class AlertCreateRequest(BaseModel):
    symbol: str
    alert_type: str
    condition: str
    threshold_value: float
    threshold_percentage: Optional[float] = None
    time_window: Optional[int] = None
    cooldown_period: int = 300
    priority: str = "medium"
    description: Optional[str] = None
    channels: List[str] = ["email", "push"]


class AlertResponse(BaseModel):
    id: str
    symbol: str
    alert_type: str
    condition: str
    threshold_value: float
    status: str
    created_at: datetime
    message: str


# Example usage
async def main():
    """Example usage of the alert system"""
    # Initialize alert engine (would be done with real database)
    # db = next(get_db())
    # alert_api = AlertAPI(db)
    
    # Create a price alert
    # alert_id = await alert_api.create_price_alert(
    #     symbol="RELIANCE.NS",
    #     condition="above",
    #     threshold=2800.0,
    #     user_id="user123",
    #     description="Alert when Reliance price goes above ₹2800"
    # )
    
    # Create an RSI alert
    # alert_id = await alert_api.create_rsi_alert(
    #     symbol="TCS.NS",
    #     condition="below",
    #     threshold=30.0,
    #     user_id="user123",
    #     description="Alert when TCS RSI goes below 30 (oversold)"
    # )
    
    print("Alert system initialized successfully!")


if __name__ == "__main__":
    asyncio.run(main())