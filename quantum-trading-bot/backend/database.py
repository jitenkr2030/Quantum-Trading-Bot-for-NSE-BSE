"""
Database Configuration and Models
PostgreSQL database setup with SQLAlchemy ORM
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, JSON, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

# Database configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://trading_user:trading_pass@localhost:5432/quantum_trading_db"
)

# Create engine
engine = create_engine(DATABASE_URL, pool_pre_ping=True, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Database Models
class User(Base):
    """User account model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    # Relationships
    broker_accounts = relationship("BrokerAccount", back_populates="user", cascade="all, delete-orphan")
    portfolios = relationship("Portfolio", back_populates="user", cascade="all, delete-orphan")
    trades = relationship("Trade", back_populates="user", cascade="all, delete-orphan")
    risk_profiles = relationship("RiskProfile", back_populates="user", cascade="all, delete-orphan")


class BrokerAccount(Base):
    """Broker account credentials"""
    __tablename__ = "broker_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    broker_name = Column(String(50), nullable=False)  # zerodha, upstox, etc.
    api_key = Column(String(255), nullable=False)
    api_secret = Column(String(255), nullable=False)
    access_token = Column(String(500))
    refresh_token = Column(String(500))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="broker_accounts")
    
    __table_args__ = (
        Index('idx_user_broker', 'user_id', 'broker_name'),
    )


class Portfolio(Base):
    """Portfolio holdings"""
    __tablename__ = "portfolios"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(String(500))
    total_value = Column(Float, default=0.0)
    cash_balance = Column(Float, default=0.0)
    invested_amount = Column(Float, default=0.0)
    unrealized_pnl = Column(Float, default=0.0)
    realized_pnl = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="portfolios")
    positions = relationship("Position", back_populates="portfolio", cascade="all, delete-orphan")


class Position(Base):
    """Current holdings in portfolio"""
    __tablename__ = "positions"
    
    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    symbol = Column(String(20), nullable=False, index=True)
    quantity = Column(Integer, nullable=False)
    average_price = Column(Float, nullable=False)
    current_price = Column(Float)
    invested_value = Column(Float, nullable=False)
    current_value = Column(Float)
    unrealized_pnl = Column(Float)
    pnl_percentage = Column(Float)
    sector = Column(String(50))
    exchange = Column(String(10))  # NSE, BSE
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    portfolio = relationship("Portfolio", back_populates="positions")
    
    __table_args__ = (
        Index('idx_portfolio_symbol', 'portfolio_id', 'symbol'),
    )


class Trade(Base):
    """Trade execution history"""
    __tablename__ = "trades"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"))
    order_id = Column(String(100), unique=True, index=True)
    symbol = Column(String(20), nullable=False, index=True)
    exchange = Column(String(10), nullable=False)
    transaction_type = Column(String(10), nullable=False)  # BUY, SELL
    order_type = Column(String(20), nullable=False)  # MARKET, LIMIT, SL, SL-M
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    trigger_price = Column(Float)
    executed_quantity = Column(Integer, default=0)
    executed_price = Column(Float)
    status = Column(String(20), default="PENDING")  # PENDING, EXECUTED, CANCELLED, REJECTED
    broker_order_id = Column(String(100))
    commission = Column(Float, default=0.0)
    taxes = Column(Float, default=0.0)
    total_cost = Column(Float)
    strategy_name = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    executed_at = Column(DateTime)
    
    # Relationships
    user = relationship("User", back_populates="trades")
    
    __table_args__ = (
        Index('idx_user_symbol_date', 'user_id', 'symbol', 'created_at'),
    )


class RiskProfile(Base):
    """User risk management settings"""
    __tablename__ = "risk_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"))
    
    # Position limits
    max_position_size = Column(Float, default=100000.0)  # Max amount per position
    max_positions = Column(Integer, default=20)  # Max number of positions
    max_sector_exposure = Column(Float, default=0.30)  # Max 30% per sector
    
    # Risk limits
    max_daily_loss = Column(Float, default=50000.0)  # Kill switch threshold
    max_portfolio_loss = Column(Float, default=0.20)  # Max 20% portfolio loss
    max_leverage = Column(Float, default=1.0)  # No leverage by default
    
    # VaR settings
    var_confidence_level = Column(Float, default=0.95)
    var_time_horizon = Column(Integer, default=1)  # days
    max_var = Column(Float, default=100000.0)
    
    # Circuit breakers
    enable_kill_switch = Column(Boolean, default=True)
    kill_switch_activated = Column(Boolean, default=False)
    kill_switch_timestamp = Column(DateTime)
    
    # Alerts
    enable_risk_alerts = Column(Boolean, default=True)
    alert_threshold = Column(Float, default=0.80)  # Alert at 80% of limit
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="risk_profiles")


class RiskEvent(Base):
    """Risk events and violations log"""
    __tablename__ = "risk_events"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"))
    event_type = Column(String(50), nullable=False, index=True)  # LIMIT_BREACH, KILL_SWITCH, WARNING
    severity = Column(String(20), nullable=False)  # LOW, MEDIUM, HIGH, CRITICAL
    description = Column(String(500))
    metric_name = Column(String(100))
    metric_value = Column(Float)
    threshold_value = Column(Float)
    action_taken = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        Index('idx_user_event_date', 'user_id', 'event_type', 'created_at'),
    )


class MarketData(Base):
    """Historical market data cache"""
    __tablename__ = "market_data"
    
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(20), nullable=False, index=True)
    exchange = Column(String(10), nullable=False)
    timestamp = Column(DateTime, nullable=False, index=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Integer)
    timeframe = Column(String(10), default="1d")  # 1m, 5m, 15m, 1h, 1d
    
    __table_args__ = (
        Index('idx_symbol_timestamp', 'symbol', 'timestamp'),
    )


class StrategyBacktest(Base):
    """Backtest results storage"""
    __tablename__ = "strategy_backtests"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    strategy_name = Column(String(100), nullable=False, index=True)
    symbols = Column(JSON)  # List of symbols tested
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    initial_capital = Column(Float, nullable=False)
    final_capital = Column(Float)
    total_return = Column(Float)
    annual_return = Column(Float)
    sharpe_ratio = Column(Float)
    max_drawdown = Column(Float)
    win_rate = Column(Float)
    total_trades = Column(Integer)
    parameters = Column(JSON)  # Strategy parameters
    results = Column(JSON)  # Detailed results
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        Index('idx_user_strategy', 'user_id', 'strategy_name'),
    )


# Database utility functions
def get_db():
    """Dependency for FastAPI endpoints"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_database():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully")


def drop_database():
    """Drop all database tables (use with caution!)"""
    Base.metadata.drop_all(bind=engine)
    print("⚠️  Database tables dropped")


if __name__ == "__main__":
    # Initialize database
    init_database()
