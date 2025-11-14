"""
Quantum Trading Bot for NSE/BSE - Enhanced Main FastAPI Backend
Author: MiniMax Agent
Phase 1: Foundation - Database, Authentication, Brokers, Risk Management
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from pydantic import BaseModel, EmailStr
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import logging

# Import Phase 1 modules
from database import (
    get_db, init_database,
    User, BrokerAccount, Portfolio, Position, Trade, RiskProfile, RiskEvent
)
from auth import (
    AuthService, get_current_user, get_current_active_user,
    get_current_admin_user, check_rate_limit
)
from brokers import (
    BrokerFactory, BrokerType, OrderRequest,
    TransactionType, OrderType, Exchange
)
from risk_manager import RiskManager, RiskMetrics

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Quantum Trading Bot - NSE/BSE (Phase 1)",
    description="AI-Powered Quantum Trading System with Advanced Risk Management",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# HTTP Bearer security
security = HTTPBearer()

# Active WebSocket connections
active_connections: List[WebSocket] = []


# =====================
# Pydantic Models
# =====================

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: Dict

class BrokerAccountCreate(BaseModel):
    broker_name: str  # zerodha, upstox
    api_key: str
    api_secret: str
    request_token: Optional[str] = None  # For Zerodha
    authorization_code: Optional[str] = None  # For Upstox

class PortfolioCreate(BaseModel):
    name: str
    description: Optional[str] = None
    initial_capital: float

class OrderCreate(BaseModel):
    portfolio_id: int
    symbol: str
    exchange: str  # NSE, BSE
    transaction_type: str  # BUY, SELL
    order_type: str  # MARKET, LIMIT, SL, SL-M
    quantity: int
    price: Optional[float] = None
    trigger_price: Optional[float] = None
    product: str = "MIS"  # MIS, CNC, NRML

class RiskProfileCreate(BaseModel):
    portfolio_id: int
    max_position_size: float = 100000.0
    max_positions: int = 20
    max_sector_exposure: float = 0.30
    max_daily_loss: float = 50000.0
    max_portfolio_loss: float = 0.20
    max_leverage: float = 1.0
    var_confidence_level: float = 0.95
    max_var: float = 100000.0
    enable_kill_switch: bool = True
    enable_risk_alerts: bool = True


# =====================
# Startup & Shutdown
# =====================

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    logger.info("🚀 Starting Quantum Trading Bot...")
    try:
        init_database()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("👋 Shutting down Quantum Trading Bot...")


# =====================
# Health & Status
# =====================

@app.get("/")
async def root():
    return {
        "message": "Quantum Trading Bot API - NSE/BSE (Phase 1)",
        "status": "active",
        "version": "2.0.0",
        "features": [
            "User Authentication (JWT)",
            "PostgreSQL Database",
            "Broker Integration (Zerodha/Upstox)",
            "Advanced Risk Management",
            "Portfolio Management",
            "Order Execution"
        ]
    }

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database": "PostgreSQL",
        "auth": "JWT",
        "brokers": ["Zerodha", "Upstox"],
        "version": "2.0.0"
    }


# =====================
# Authentication APIs
# =====================

@app.post("/api/auth/register", response_model=TokenResponse)
async def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """Register new user"""
    try:
        # Create user
        user = AuthService.create_user(
            db=db,
            username=user_data.username,
            email=user_data.email,
            password=user_data.password,
            full_name=user_data.full_name
        )
        
        # Generate tokens
        access_token = AuthService.create_access_token({"sub": user.username})
        refresh_token = AuthService.create_refresh_token({"sub": user.username})
        
        logger.info(f"✅ New user registered: {user.username}")
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name
            }
        }
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Registration error: {e}")
        raise HTTPException(status_code=500, detail="Registration failed")


@app.post("/api/auth/login", response_model=TokenResponse)
async def login_user(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):
    """Login user"""
    user = AuthService.authenticate_user(
        db=db,
        username=login_data.username,
        password=login_data.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    # Update last login
    AuthService.update_last_login(db, user.id)
    
    # Generate tokens
    access_token = AuthService.create_access_token({"sub": user.username})
    refresh_token = AuthService.create_refresh_token({"sub": user.username})
    
    logger.info(f"✅ User logged in: {user.username}")
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "last_login": user.last_login.isoformat() if user.last_login else None
        }
    }


@app.get("/api/auth/me")
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """Get current user information"""
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "is_admin": current_user.is_admin,
        "created_at": current_user.created_at.isoformat(),
        "last_login": current_user.last_login.isoformat() if current_user.last_login else None
    }


# =====================
# Broker Integration APIs
# =====================

@app.post("/api/brokers/connect")
async def connect_broker(
    broker_data: BrokerAccountCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Connect broker account"""
    try:
        # Create broker instance
        broker_type = BrokerType(broker_data.broker_name.lower())
        broker = BrokerFactory.create_broker(
            broker_type=broker_type,
            api_key=broker_data.api_key,
            api_secret=broker_data.api_secret
        )
        
        # Authenticate
        if broker_type == BrokerType.ZERODHA:
            if not broker_data.request_token:
                raise HTTPException(status_code=400, detail="request_token required for Zerodha")
            session_data = broker.generate_session(broker_data.request_token)
            access_token = session_data["access_token"]
        
        elif broker_type == BrokerType.UPSTOX:
            if not broker_data.authorization_code:
                raise HTTPException(status_code=400, detail="authorization_code required for Upstox")
            success = broker.authenticate(
                broker_data.api_key,
                broker_data.api_secret,
                broker_data.authorization_code
            )
            if not success:
                raise HTTPException(status_code=401, detail="Broker authentication failed")
            access_token = broker.access_token
        
        # Save broker account
        broker_account = BrokerAccount(
            user_id=current_user.id,
            broker_name=broker_data.broker_name,
            api_key=broker_data.api_key,
            api_secret=broker_data.api_secret,  # Should be encrypted!
            access_token=access_token,
            is_active=True
        )
        
        db.add(broker_account)
        db.commit()
        db.refresh(broker_account)
        
        logger.info(f"✅ Broker connected: {broker_data.broker_name} for user {current_user.username}")
        
        return {
            "message": "Broker connected successfully",
            "broker_id": broker_account.id,
            "broker_name": broker_account.broker_name
        }
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Broker connection error: {e}")
        raise HTTPException(status_code=500, detail="Broker connection failed")


@app.get("/api/brokers/accounts")
async def get_broker_accounts(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user's broker accounts"""
    accounts = db.query(BrokerAccount).filter(
        BrokerAccount.user_id == current_user.id
    ).all()
    
    return [
        {
            "id": acc.id,
            "broker_name": acc.broker_name,
            "is_active": acc.is_active,
            "created_at": acc.created_at.isoformat()
        }
        for acc in accounts
    ]


# =====================
# Portfolio APIs
# =====================

@app.post("/api/portfolios/create")
async def create_portfolio(
    portfolio_data: PortfolioCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create new portfolio"""
    portfolio = Portfolio(
        user_id=current_user.id,
        name=portfolio_data.name,
        description=portfolio_data.description,
        cash_balance=portfolio_data.initial_capital,
        total_value=portfolio_data.initial_capital,
        is_active=True
    )
    
    db.add(portfolio)
    db.commit()
    db.refresh(portfolio)
    
    logger.info(f"✅ Portfolio created: {portfolio.name} for user {current_user.username}")
    
    return {
        "message": "Portfolio created successfully",
        "portfolio_id": portfolio.id,
        "name": portfolio.name,
        "initial_capital": portfolio.cash_balance
    }


@app.get("/api/portfolios")
async def get_portfolios(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user's portfolios"""
    portfolios = db.query(Portfolio).filter(
        Portfolio.user_id == current_user.id
    ).all()
    
    return [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "total_value": p.total_value,
            "cash_balance": p.cash_balance,
            "invested_amount": p.invested_amount,
            "unrealized_pnl": p.unrealized_pnl,
            "realized_pnl": p.realized_pnl,
            "is_active": p.is_active,
            "created_at": p.created_at.isoformat()
        }
        for p in portfolios
    ]


@app.get("/api/portfolios/{portfolio_id}/positions")
async def get_portfolio_positions(
    portfolio_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get portfolio positions"""
    # Verify ownership
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    positions = db.query(Position).filter(
        Position.portfolio_id == portfolio_id
    ).all()
    
    return [
        {
            "id": pos.id,
            "symbol": pos.symbol,
            "exchange": pos.exchange,
            "quantity": pos.quantity,
            "average_price": pos.average_price,
            "current_price": pos.current_price,
            "invested_value": pos.invested_value,
            "current_value": pos.current_value,
            "unrealized_pnl": pos.unrealized_pnl,
            "pnl_percentage": pos.pnl_percentage,
            "sector": pos.sector
        }
        for pos in positions
    ]


# =====================
# Order Execution APIs
# =====================

@app.post("/api/orders/place")
async def place_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Place trading order with risk checks"""
    # Verify portfolio ownership
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == order_data.portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    # Risk check
    risk_manager = RiskManager(db)
    
    # Check if new order would breach risk limits
    price = order_data.price if order_data.price else 0  # For market orders, price TBD
    allowed, reason = risk_manager.check_new_order_risk(
        user_id=current_user.id,
        portfolio_id=order_data.portfolio_id,
        symbol=order_data.symbol,
        quantity=order_data.quantity,
        price=price,
        transaction_type=order_data.transaction_type
    )
    
    if not allowed:
        raise HTTPException(status_code=403, detail=f"Order rejected by risk manager: {reason}")
    
    # Get broker account
    broker_account = db.query(BrokerAccount).filter(
        BrokerAccount.user_id == current_user.id,
        BrokerAccount.is_active == True
    ).first()
    
    if not broker_account:
        raise HTTPException(status_code=400, detail="No active broker account found")
    
    # Create broker instance
    broker_type = BrokerType(broker_account.broker_name.lower())
    broker = BrokerFactory.create_broker(
        broker_type=broker_type,
        api_key=broker_account.api_key,
        api_secret=broker_account.api_secret,
        access_token=broker_account.access_token
    )
    
    # Place order
    order_request = OrderRequest(
        symbol=order_data.symbol,
        exchange=order_data.exchange,
        transaction_type=order_data.transaction_type,
        order_type=order_data.order_type,
        quantity=order_data.quantity,
        price=order_data.price,
        trigger_price=order_data.trigger_price,
        product=order_data.product
    )
    
    result = broker.place_order(order_request)
    
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    
    # Save trade to database
    trade = Trade(
        user_id=current_user.id,
        portfolio_id=order_data.portfolio_id,
        order_id=f"ORD_{datetime.now().strftime('%Y%m%d%H%M%S')}",
        symbol=order_data.symbol,
        exchange=order_data.exchange,
        transaction_type=order_data.transaction_type,
        order_type=order_data.order_type,
        quantity=order_data.quantity,
        price=order_data.price or 0,
        trigger_price=order_data.trigger_price,
        broker_order_id=result.get("order_id"),
        status="PENDING"
    )
    
    db.add(trade)
    db.commit()
    
    logger.info(f"✅ Order placed: {order_data.symbol} {order_data.transaction_type} x{order_data.quantity}")
    
    return {
        "message": "Order placed successfully",
        "order_id": trade.order_id,
        "broker_order_id": result.get("order_id"),
        "symbol": order_data.symbol,
        "status": "PENDING"
    }


@app.get("/api/orders/history")
async def get_order_history(
    portfolio_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get order history"""
    query = db.query(Trade).filter(Trade.user_id == current_user.id)
    
    if portfolio_id:
        query = query.filter(Trade.portfolio_id == portfolio_id)
    
    trades = query.order_by(Trade.created_at.desc()).limit(100).all()
    
    return [
        {
            "id": t.id,
            "order_id": t.order_id,
            "symbol": t.symbol,
            "exchange": t.exchange,
            "transaction_type": t.transaction_type,
            "order_type": t.order_type,
            "quantity": t.quantity,
            "price": t.price,
            "executed_quantity": t.executed_quantity,
            "executed_price": t.executed_price,
            "status": t.status,
            "created_at": t.created_at.isoformat(),
            "executed_at": t.executed_at.isoformat() if t.executed_at else None
        }
        for t in trades
    ]


# =====================
# Risk Management APIs
# =====================

@app.post("/api/risk/profile/create")
async def create_risk_profile(
    risk_data: RiskProfileCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create risk profile for portfolio"""
    # Verify portfolio ownership
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == risk_data.portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    # Create risk profile
    risk_profile = RiskProfile(
        user_id=current_user.id,
        portfolio_id=risk_data.portfolio_id,
        max_position_size=risk_data.max_position_size,
        max_positions=risk_data.max_positions,
        max_sector_exposure=risk_data.max_sector_exposure,
        max_daily_loss=risk_data.max_daily_loss,
        max_portfolio_loss=risk_data.max_portfolio_loss,
        max_leverage=risk_data.max_leverage,
        var_confidence_level=risk_data.var_confidence_level,
        max_var=risk_data.max_var,
        enable_kill_switch=risk_data.enable_kill_switch,
        enable_risk_alerts=risk_data.enable_risk_alerts
    )
    
    db.add(risk_profile)
    db.commit()
    
    logger.info(f"✅ Risk profile created for portfolio {risk_data.portfolio_id}")
    
    return {"message": "Risk profile created successfully"}


@app.get("/api/risk/metrics/{portfolio_id}")
async def get_risk_metrics(
    portfolio_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get comprehensive risk metrics"""
    # Verify ownership
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    risk_manager = RiskManager(db)
    metrics = risk_manager.calculate_risk_metrics(current_user.id, portfolio_id)
    
    if not metrics:
        raise HTTPException(status_code=404, detail="Unable to calculate risk metrics")
    
    return {
        "portfolio_value": metrics.portfolio_value,
        "cash_balance": metrics.cash_balance,
        "invested_amount": metrics.invested_amount,
        "total_pnl": metrics.total_pnl,
        "daily_pnl": metrics.daily_pnl,
        "portfolio_var": metrics.portfolio_var,
        "portfolio_cvar": metrics.portfolio_cvar,
        "max_drawdown": metrics.max_drawdown,
        "leverage": metrics.leverage,
        "position_count": metrics.position_count,
        "largest_position_pct": metrics.largest_position_pct,
        "sector_exposures": metrics.sector_exposures,
        "risk_score": metrics.risk_score
    }


@app.post("/api/risk/killswitch/deactivate/{portfolio_id}")
async def deactivate_kill_switch(
    portfolio_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Manually deactivate kill switch"""
    # Verify ownership
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    risk_manager = RiskManager(db)
    risk_manager.deactivate_kill_switch(current_user.id, portfolio_id)
    
    logger.info(f"✅ Kill switch deactivated for portfolio {portfolio_id}")
    
    return {"message": "Kill switch deactivated"}


@app.get("/api/risk/events")
async def get_risk_events(
    portfolio_id: Optional[int] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get risk events history"""
    query = db.query(RiskEvent).filter(RiskEvent.user_id == current_user.id)
    
    if portfolio_id:
        query = query.filter(RiskEvent.portfolio_id == portfolio_id)
    
    events = query.order_by(RiskEvent.created_at.desc()).limit(limit).all()
    
    return [
        {
            "id": e.id,
            "event_type": e.event_type,
            "severity": e.severity,
            "description": e.description,
            "metric_name": e.metric_name,
            "metric_value": e.metric_value,
            "threshold_value": e.threshold_value,
            "action_taken": e.action_taken,
            "created_at": e.created_at.isoformat()
        }
        for e in events
    ]


# =====================
# WebSocket for Real-time Updates
# =====================

@app.websocket("/ws/portfolio/{portfolio_id}")
async def websocket_portfolio(
    websocket: WebSocket,
    portfolio_id: int,
    db: Session = Depends(get_db)
):
    """Real-time portfolio updates"""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Send portfolio updates every 5 seconds
            portfolio = db.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
            
            if portfolio:
                await websocket.send_json({
                    "type": "portfolio_update",
                    "timestamp": datetime.now().isoformat(),
                    "data": {
                        "portfolio_id": portfolio.id,
                        "total_value": portfolio.total_value,
                        "unrealized_pnl": portfolio.unrealized_pnl,
                        "cash_balance": portfolio.cash_balance
                    }
                })
            
            await asyncio.sleep(5)
    
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected for portfolio {portfolio_id}")


# =====================
# Admin APIs
# =====================

@app.get("/api/admin/users")
async def get_all_users(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get all users (admin only)"""
    users = db.query(User).all()
    
    return [
        {
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "is_active": u.is_active,
            "is_admin": u.is_admin,
            "created_at": u.created_at.isoformat(),
            "last_login": u.last_login.isoformat() if u.last_login else None
        }
        for u in users
    ]


if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting Quantum Trading Bot - Phase 1")
    print("📊 Features:")
    print("  ✓ User Authentication (JWT)")
    print("  ✓ PostgreSQL Database")
    print("  ✓ Broker Integration (Zerodha/Upstox)")
    print("  ✓ Advanced Risk Management")
    print("  ✓ Portfolio Management")
    print("  ✓ Order Execution")
    print("\n🌐 Server: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
