"""
Advanced Risk Management System
Real-time risk monitoring, circuit breakers, and position limits
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import numpy as np
from sqlalchemy.orm import Session
from database import RiskProfile, RiskEvent, Portfolio, Position as DBPosition, Trade
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RiskSeverity(Enum):
    """Risk severity levels"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class RiskEventType(Enum):
    """Risk event types"""
    POSITION_LIMIT = "POSITION_LIMIT"
    DAILY_LOSS = "DAILY_LOSS"
    PORTFOLIO_LOSS = "PORTFOLIO_LOSS"
    VAR_BREACH = "VAR_BREACH"
    SECTOR_EXPOSURE = "SECTOR_EXPOSURE"
    LEVERAGE_BREACH = "LEVERAGE_BREACH"
    KILL_SWITCH = "KILL_SWITCH"
    CORRELATION_RISK = "CORRELATION_RISK"


@dataclass
class RiskMetrics:
    """Risk metrics data structure"""
    portfolio_value: float
    cash_balance: float
    invested_amount: float
    total_pnl: float
    daily_pnl: float
    portfolio_var: float
    portfolio_cvar: float
    max_drawdown: float
    leverage: float
    position_count: int
    largest_position_pct: float
    sector_exposures: Dict[str, float]
    risk_score: float  # 0-100


@dataclass
class PositionRisk:
    """Position-level risk metrics"""
    symbol: str
    quantity: int
    value: float
    portfolio_percentage: float
    daily_var: float
    beta: float
    volatility: float
    risk_contribution: float


class RiskManager:
    """Advanced risk management system"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def check_all_risks(
        self,
        user_id: int,
        portfolio_id: int
    ) -> Tuple[bool, List[Dict]]:
        """
        Comprehensive risk check
        Returns: (passed, [violations])
        """
        violations = []
        
        # Get risk profile
        risk_profile = self.db.query(RiskProfile).filter(
            RiskProfile.user_id == user_id,
            RiskProfile.portfolio_id == portfolio_id
        ).first()
        
        if not risk_profile:
            logger.warning(f"No risk profile found for user {user_id}, portfolio {portfolio_id}")
            return True, []
        
        # Check if kill switch is activated
        if risk_profile.kill_switch_activated:
            violations.append({
                "type": RiskEventType.KILL_SWITCH.value,
                "severity": RiskSeverity.CRITICAL.value,
                "message": "Kill switch is activated. All trading is disabled.",
                "timestamp": risk_profile.kill_switch_timestamp
            })
            return False, violations
        
        # Get portfolio and positions
        portfolio = self.db.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
        if not portfolio:
            return True, []
        
        positions = self.db.query(DBPosition).filter(
            DBPosition.portfolio_id == portfolio_id
        ).all()
        
        # 1. Check daily loss limit
        daily_pnl = self._calculate_daily_pnl(user_id, portfolio_id)
        if daily_pnl < -risk_profile.max_daily_loss:
            violations.append({
                "type": RiskEventType.DAILY_LOSS.value,
                "severity": RiskSeverity.CRITICAL.value,
                "message": f"Daily loss limit breached: ₹{abs(daily_pnl):,.2f} exceeds limit of ₹{risk_profile.max_daily_loss:,.2f}",
                "current": daily_pnl,
                "limit": -risk_profile.max_daily_loss
            })
            
            # Activate kill switch
            if risk_profile.enable_kill_switch:
                self._activate_kill_switch(risk_profile)
        
        # 2. Check portfolio loss limit
        total_pnl_pct = (portfolio.unrealized_pnl + portfolio.realized_pnl) / portfolio.invested_amount if portfolio.invested_amount > 0 else 0
        if total_pnl_pct < -risk_profile.max_portfolio_loss:
            violations.append({
                "type": RiskEventType.PORTFOLIO_LOSS.value,
                "severity": RiskSeverity.HIGH.value,
                "message": f"Portfolio loss limit breached: {abs(total_pnl_pct)*100:.2f}% exceeds limit of {risk_profile.max_portfolio_loss*100:.2f}%",
                "current": total_pnl_pct,
                "limit": -risk_profile.max_portfolio_loss
            })
        
        # 3. Check position count limit
        if len(positions) >= risk_profile.max_positions:
            violations.append({
                "type": RiskEventType.POSITION_LIMIT.value,
                "severity": RiskSeverity.MEDIUM.value,
                "message": f"Position count limit reached: {len(positions)} positions (max: {risk_profile.max_positions})",
                "current": len(positions),
                "limit": risk_profile.max_positions
            })
        
        # 4. Check sector exposure limits
        sector_exposures = self._calculate_sector_exposures(positions, portfolio.total_value)
        for sector, exposure in sector_exposures.items():
            if exposure > risk_profile.max_sector_exposure:
                violations.append({
                    "type": RiskEventType.SECTOR_EXPOSURE.value,
                    "severity": RiskSeverity.HIGH.value,
                    "message": f"Sector exposure limit breached for {sector}: {exposure*100:.2f}% exceeds {risk_profile.max_sector_exposure*100:.2f}%",
                    "sector": sector,
                    "current": exposure,
                    "limit": risk_profile.max_sector_exposure
                })
        
        # 5. Check leverage
        leverage = portfolio.invested_amount / (portfolio.cash_balance + portfolio.invested_amount) if (portfolio.cash_balance + portfolio.invested_amount) > 0 else 0
        if leverage > risk_profile.max_leverage:
            violations.append({
                "type": RiskEventType.LEVERAGE_BREACH.value,
                "severity": RiskSeverity.HIGH.value,
                "message": f"Leverage limit breached: {leverage:.2f}x exceeds limit of {risk_profile.max_leverage:.2f}x",
                "current": leverage,
                "limit": risk_profile.max_leverage
            })
        
        # 6. Check VaR limit
        portfolio_var = self._calculate_var(positions, risk_profile.var_confidence_level)
        if portfolio_var > risk_profile.max_var:
            violations.append({
                "type": RiskEventType.VAR_BREACH.value,
                "severity": RiskSeverity.HIGH.value,
                "message": f"VaR limit breached: ₹{portfolio_var:,.2f} exceeds limit of ₹{risk_profile.max_var:,.2f}",
                "current": portfolio_var,
                "limit": risk_profile.max_var
            })
        
        # Log violations
        for violation in violations:
            self._log_risk_event(user_id, portfolio_id, violation)
        
        # Send alerts if enabled
        if violations and risk_profile.enable_risk_alerts:
            self._send_risk_alerts(user_id, violations)
        
        # Return true if no critical violations
        critical_violations = [v for v in violations if v["severity"] == RiskSeverity.CRITICAL.value]
        return len(critical_violations) == 0, violations
    
    def check_new_order_risk(
        self,
        user_id: int,
        portfolio_id: int,
        symbol: str,
        quantity: int,
        price: float,
        transaction_type: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if new order would breach risk limits
        Returns: (allowed, reason)
        """
        risk_profile = self.db.query(RiskProfile).filter(
            RiskProfile.user_id == user_id,
            RiskProfile.portfolio_id == portfolio_id
        ).first()
        
        if not risk_profile:
            return True, None
        
        # Check kill switch
        if risk_profile.kill_switch_activated:
            return False, "Kill switch is activated"
        
        portfolio = self.db.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
        if not portfolio:
            return False, "Portfolio not found"
        
        order_value = quantity * price
        
        # 1. Check position size limit
        if order_value > risk_profile.max_position_size:
            return False, f"Order value ₹{order_value:,.2f} exceeds max position size ₹{risk_profile.max_position_size:,.2f}"
        
        # 2. Check if adding new position exceeds max positions
        if transaction_type == "BUY":
            existing_position = self.db.query(DBPosition).filter(
                DBPosition.portfolio_id == portfolio_id,
                DBPosition.symbol == symbol
            ).first()
            
            if not existing_position:
                current_positions = self.db.query(DBPosition).filter(
                    DBPosition.portfolio_id == portfolio_id
                ).count()
                
                if current_positions >= risk_profile.max_positions:
                    return False, f"Cannot add new position. Maximum {risk_profile.max_positions} positions allowed"
        
        # 3. Check sufficient balance for BUY orders
        if transaction_type == "BUY":
            if order_value > portfolio.cash_balance:
                return False, f"Insufficient balance. Required: ₹{order_value:,.2f}, Available: ₹{portfolio.cash_balance:,.2f}"
        
        # 4. Check leverage after order
        new_invested = portfolio.invested_amount + (order_value if transaction_type == "BUY" else -order_value)
        new_leverage = new_invested / (portfolio.cash_balance + new_invested) if (portfolio.cash_balance + new_invested) > 0 else 0
        
        if new_leverage > risk_profile.max_leverage:
            return False, f"Order would breach leverage limit: {new_leverage:.2f}x exceeds {risk_profile.max_leverage:.2f}x"
        
        return True, None
    
    def calculate_risk_metrics(
        self,
        user_id: int,
        portfolio_id: int
    ) -> Optional[RiskMetrics]:
        """Calculate comprehensive risk metrics"""
        portfolio = self.db.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
        if not portfolio:
            return None
        
        positions = self.db.query(DBPosition).filter(
            DBPosition.portfolio_id == portfolio_id
        ).all()
        
        risk_profile = self.db.query(RiskProfile).filter(
            RiskProfile.user_id == user_id,
            RiskProfile.portfolio_id == portfolio_id
        ).first()
        
        # Calculate daily PnL
        daily_pnl = self._calculate_daily_pnl(user_id, portfolio_id)
        
        # Calculate VaR and CVaR
        confidence = risk_profile.var_confidence_level if risk_profile else 0.95
        portfolio_var = self._calculate_var(positions, confidence)
        portfolio_cvar = self._calculate_cvar(positions, confidence)
        
        # Calculate max drawdown
        max_drawdown = self._calculate_max_drawdown(portfolio_id)
        
        # Calculate leverage
        leverage = portfolio.invested_amount / (portfolio.cash_balance + portfolio.invested_amount) if (portfolio.cash_balance + portfolio.invested_amount) > 0 else 0
        
        # Calculate largest position percentage
        largest_position_pct = 0
        if positions and portfolio.total_value > 0:
            largest_position = max([p.current_value or p.invested_value for p in positions])
            largest_position_pct = (largest_position / portfolio.total_value) * 100
        
        # Calculate sector exposures
        sector_exposures = self._calculate_sector_exposures(positions, portfolio.total_value)
        
        # Calculate overall risk score (0-100, higher = riskier)
        risk_score = self._calculate_risk_score(
            leverage,
            len(positions),
            largest_position_pct,
            max_drawdown,
            sector_exposures
        )
        
        return RiskMetrics(
            portfolio_value=portfolio.total_value,
            cash_balance=portfolio.cash_balance,
            invested_amount=portfolio.invested_amount,
            total_pnl=portfolio.unrealized_pnl + portfolio.realized_pnl,
            daily_pnl=daily_pnl,
            portfolio_var=portfolio_var,
            portfolio_cvar=portfolio_cvar,
            max_drawdown=max_drawdown,
            leverage=leverage,
            position_count=len(positions),
            largest_position_pct=largest_position_pct,
            sector_exposures=sector_exposures,
            risk_score=risk_score
        )
    
    def get_position_risks(
        self,
        portfolio_id: int
    ) -> List[PositionRisk]:
        """Calculate risk metrics for each position"""
        positions = self.db.query(DBPosition).filter(
            DBPosition.portfolio_id == portfolio_id
        ).all()
        
        portfolio = self.db.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
        if not portfolio or portfolio.total_value == 0:
            return []
        
        position_risks = []
        
        for pos in positions:
            value = pos.current_value or pos.invested_value
            portfolio_pct = (value / portfolio.total_value) * 100
            
            # Calculate volatility (placeholder - use historical data in production)
            volatility = 0.02  # 2% daily volatility assumption
            
            # Calculate position VaR (95% confidence)
            position_var = value * 1.645 * volatility
            
            # Beta (placeholder - calculate against index in production)
            beta = 1.0
            
            # Risk contribution (simplified)
            risk_contribution = position_var / portfolio.total_value * 100
            
            position_risks.append(PositionRisk(
                symbol=pos.symbol,
                quantity=pos.quantity,
                value=value,
                portfolio_percentage=portfolio_pct,
                daily_var=position_var,
                beta=beta,
                volatility=volatility * 100,
                risk_contribution=risk_contribution
            ))
        
        return sorted(position_risks, key=lambda x: x.risk_contribution, reverse=True)
    
    def _calculate_daily_pnl(self, user_id: int, portfolio_id: int) -> float:
        """Calculate today's PnL"""
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        trades = self.db.query(Trade).filter(
            Trade.user_id == user_id,
            Trade.portfolio_id == portfolio_id,
            Trade.executed_at >= today_start,
            Trade.status == "EXECUTED"
        ).all()
        
        daily_pnl = 0.0
        for trade in trades:
            if trade.transaction_type == "SELL":
                # Calculate realized PnL (simplified)
                daily_pnl += trade.executed_price * trade.executed_quantity
        
        return daily_pnl
    
    def _calculate_sector_exposures(
        self,
        positions: List[DBPosition],
        portfolio_value: float
    ) -> Dict[str, float]:
        """Calculate sector-wise exposure"""
        if portfolio_value == 0:
            return {}
        
        sector_values = {}
        for pos in positions:
            sector = pos.sector or "Unknown"
            value = pos.current_value or pos.invested_value
            sector_values[sector] = sector_values.get(sector, 0) + value
        
        # Convert to percentages
        return {
            sector: value / portfolio_value
            for sector, value in sector_values.items()
        }
    
    def _calculate_var(
        self,
        positions: List[DBPosition],
        confidence: float = 0.95
    ) -> float:
        """Calculate portfolio Value at Risk"""
        if not positions:
            return 0.0
        
        # Simplified VaR calculation (normally use historical data)
        total_value = sum([p.current_value or p.invested_value for p in positions])
        
        # Assume 2% daily volatility and normal distribution
        volatility = 0.02
        z_score = 1.645 if confidence == 0.95 else 2.326 if confidence == 0.99 else 1.282
        
        var = total_value * z_score * volatility
        return var
    
    def _calculate_cvar(
        self,
        positions: List[DBPosition],
        confidence: float = 0.95
    ) -> float:
        """Calculate Conditional Value at Risk (Expected Shortfall)"""
        var = self._calculate_var(positions, confidence)
        # CVaR is typically 1.3-1.5x VaR for normal distribution
        return var * 1.4
    
    def _calculate_max_drawdown(self, portfolio_id: int) -> float:
        """Calculate maximum drawdown"""
        # Placeholder - in production, calculate from historical portfolio values
        return 0.15  # 15% max drawdown assumption
    
    def _calculate_risk_score(
        self,
        leverage: float,
        position_count: int,
        largest_position_pct: float,
        max_drawdown: float,
        sector_exposures: Dict[str, float]
    ) -> float:
        """Calculate overall risk score (0-100)"""
        score = 0.0
        
        # Leverage component (0-25 points)
        score += min(leverage * 12.5, 25)
        
        # Concentration risk (0-25 points)
        score += min(largest_position_pct / 4, 25)
        
        # Diversification risk (0-20 points)
        if position_count < 5:
            score += 20
        elif position_count < 10:
            score += 10
        
        # Drawdown risk (0-20 points)
        score += min(max_drawdown * 100, 20)
        
        # Sector concentration (0-10 points)
        if sector_exposures:
            max_sector = max(sector_exposures.values())
            score += min(max_sector * 20, 10)
        
        return min(score, 100)
    
    def _activate_kill_switch(self, risk_profile: RiskProfile):
        """Activate emergency kill switch"""
        risk_profile.kill_switch_activated = True
        risk_profile.kill_switch_timestamp = datetime.utcnow()
        self.db.commit()
        
        logger.critical(f"🚨 KILL SWITCH ACTIVATED for user {risk_profile.user_id}")
    
    def deactivate_kill_switch(self, user_id: int, portfolio_id: int):
        """Manually deactivate kill switch"""
        risk_profile = self.db.query(RiskProfile).filter(
            RiskProfile.user_id == user_id,
            RiskProfile.portfolio_id == portfolio_id
        ).first()
        
        if risk_profile:
            risk_profile.kill_switch_activated = False
            self.db.commit()
            logger.info(f"✅ Kill switch deactivated for user {user_id}")
    
    def _log_risk_event(self, user_id: int, portfolio_id: int, violation: Dict):
        """Log risk event to database"""
        event = RiskEvent(
            user_id=user_id,
            portfolio_id=portfolio_id,
            event_type=violation["type"],
            severity=violation["severity"],
            description=violation["message"],
            metric_name=violation.get("type"),
            metric_value=violation.get("current"),
            threshold_value=violation.get("limit"),
            action_taken="LOGGED",
            created_at=datetime.utcnow()
        )
        
        self.db.add(event)
        self.db.commit()
    
    def _send_risk_alerts(self, user_id: int, violations: List[Dict]):
        """Send risk alerts to user"""
        # In production, send email/SMS/push notifications
        for violation in violations:
            logger.warning(f"⚠️  RISK ALERT for user {user_id}: {violation['message']}")


if __name__ == "__main__":
    print("🛡️  Advanced Risk Management System")
    print("\nFeatures:")
    print("  ✓ Position size limits")
    print("  ✓ Daily loss limits with kill switch")
    print("  ✓ Portfolio loss monitoring")
    print("  ✓ Sector exposure limits")
    print("  ✓ Leverage controls")
    print("  ✓ VaR/CVaR calculations")
    print("  ✓ Real-time risk scoring")
    print("  ✓ Automated risk alerts")
