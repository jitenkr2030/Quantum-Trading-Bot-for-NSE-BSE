"""
Mobile App Backend API for Quantum Trading Bot
REST API endpoints for mobile app functionality
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from uuid import uuid4

from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
import uvicorn

from auth import get_current_user, create_access_token, verify_password, get_password_hash
from database import get_db
from alert_system import AlertAPI, AlertCreateRequest
from performance_reporting import ReportGenerator, PerformanceReportRequest


# Security
security = HTTPBearer()
app = FastAPI(title="Quantum Trading Bot Mobile API", version="3.0.0")

# CORS middleware for mobile app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic Models for Mobile API
class UserRegistration(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone_number: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserProfile(BaseModel):
    id: str
    email: str
    full_name: str
    phone_number: Optional[str]
    plan: str = "basic"
    created_at: datetime
    preferences: Dict[str, Any] = {}


class PortfolioHolding(BaseModel):
    symbol: str
    name: str
    shares: float
    avg_price: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    unrealized_pnl_percent: float
    weight: float


class StockPrice(BaseModel):
    symbol: str
    name: str
    current_price: float
    previous_close: float
    change: float
    change_percent: float
    day_high: float
    day_low: float
    volume: int
    market_cap: Optional[float] = None


class ChartData(BaseModel):
    timestamp: datetime
    price: float
    volume: Optional[float] = None
    indicators: Optional[Dict[str, float]] = None


class NewsItem(BaseModel):
    id: str
    title: str
    summary: str
    source: str
    published_at: datetime
    sentiment_score: float
    impact: str
    related_symbols: List[str] = []


class AlertResponse(BaseModel):
    id: str
    symbol: str
    alert_type: str
    condition: str
    threshold_value: float
    status: str
    created_at: datetime
    message: str


class BacktestRequest(BaseModel):
    strategy: str
    symbols: List[str]
    start_date: datetime
    end_date: datetime
    initial_capital: float
    risk_free_rate: float = 0.06


class BacktestResult(BaseModel):
    total_return: float
    annual_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    total_trades: int
    equity_curve: List[float]
    monthly_returns: List[float]
    trade_history: List[Dict[str, Any]]


class QuantumSignal(BaseModel):
    symbol: str
    signal_type: str  # BUY, SELL, HOLD
    confidence: float
    quantum_score: float
    time_horizon: str
    reasoning: str
    price_target: Optional[float] = None
    stop_loss: Optional[float] = None


# API Routes

@app.post("/api/mobile/auth/register", response_model=dict)
async def register_user(user_data: UserRegistration, db=Depends(get_db)):
    """User registration for mobile app"""
    # Check if user exists
    # hashed_password = get_password_hash(user_data.password)
    # Create user in database
    
    # Generate JWT token
    user_id = str(uuid4())
    access_token = create_access_token(data={"user_id": user_id, "email": user_data.email})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "email": user_data.email,
            "full_name": user_data.full_name,
            "plan": "basic"
        }
    }


@app.post("/api/mobile/auth/login", response_model=dict)
async def login_user(login_data: UserLogin, db=Depends(get_db)):
    """User login for mobile app"""
    # Verify credentials
    # user = authenticate_user(db, login_data.email, login_data.password)
    
    # Mock authentication
    user_id = str(uuid4())
    access_token = create_access_token(data={"user_id": user_id, "email": login_data.email})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "email": login_data.email,
            "full_name": "Mobile User",
            "plan": "pro"
        }
    }


@app.get("/api/mobile/profile", response_model=UserProfile)
async def get_user_profile(current_user: dict = Depends(get_current_user), db=Depends(get_db)):
    """Get user profile"""
    return UserProfile(
        id=current_user["user_id"],
        email=current_user["email"],
        full_name="Mobile User",
        phone_number="+91-9876543210",
        plan="pro",
        created_at=datetime.utcnow(),
        preferences={
            "notifications": {
                "price_alerts": True,
                "portfolio_updates": True,
                "quantum_signals": True
            },
            "trading": {
                "auto_trading": False,
                "risk_level": 0.5,
                "max_position_size": 100000
            }
        }
    )


@app.get("/api/mobile/portfolio", response_model=List[PortfolioHolding])
async def get_portfolio_holdings(current_user: dict = Depends(get_current_user), db=Depends(get_db)):
    """Get user's portfolio holdings"""
    # Mock portfolio data
    holdings = [
        PortfolioHolding(
            symbol="RELIANCE.NS",
            name="Reliance Industries",
            shares=150,
            avg_price=2650.00,
            current_price=2750.00,
            market_value=412500.00,
            unrealized_pnl=15000.00,
            unrealized_pnl_percent=3.77,
            weight=26.3
        ),
        PortfolioHolding(
            symbol="TCS.NS",
            name="Tata Consultancy Services",
            shares=200,
            avg_price=3200.00,
            current_price=3350.00,
            market_value=670000.00,
            unrealized_pnl=30000.00,
            unrealized_pnl_percent=4.69,
            weight=42.7
        ),
        PortfolioHolding(
            symbol="HDFCBANK.NS",
            name="HDFC Bank",
            shares=300,
            avg_price=1580.00,
            current_price=1625.00,
            market_value=487500.00,
            unrealized_pnl=13500.00,
            unrealized_pnl_percent=2.85,
            weight=31.1
        )
    ]
    
    return holdings


@app.get("/api/mobile/portfolio/summary")
async def get_portfolio_summary(current_user: dict = Depends(get_current_user), db=Depends(get_db)):
    """Get portfolio summary metrics"""
    return {
        "total_value": 1567890.50,
        "daily_change": 12345.67,
        "daily_change_percent": 0.79,
        "total_invested": 1350000.00,
        "total_returns": 217890.50,
        "total_returns_percent": 16.14,
        "cash_balance": 156789.05,
        "invested_amount": 1411101.45
    }


@app.get("/api/mobile/market/indices")
async def get_market_indices():
    """Get current market indices"""
    return {
        "nifty_50": {
            "value": 19547.50,
            "change": 127.30,
            "change_percent": 0.65
        },
        "sensex": {
            "value": 65386.24,
            "change": 289.14,
            "change_percent": 0.44
        },
        "bank_nifty": {
            "value": 44250.80,
            "change": -145.30,
            "change_percent": -0.33
        }
    }


@app.get("/api/mobile/stocks/{symbol}", response_model=StockPrice)
async def get_stock_price(symbol: str):
    """Get current stock price and basic info"""
    # Mock stock data
    return StockPrice(
        symbol=symbol,
        name="Reliance Industries Limited",
        current_price=2750.00,
        previous_close=2725.50,
        change=24.50,
        change_percent=0.90,
        day_high=2765.00,
        day_low=2735.00,
        volume=1250000,
        market_cap=1850000000000
    )


@app.get("/api/mobile/stocks/{symbol}/chart", response_model=List[ChartData])
async def get_stock_chart_data(
    symbol: str,
    timeframe: str = "1D",
    limit: int = 100
):
    """Get stock chart data for mobile charts"""
    # Mock chart data
    chart_data = []
    base_price = 2700.00
    current_time = datetime.utcnow()
    
    for i in range(limit):
        price_change = (i - limit//2) * 2 + (i * 0.1)
        price = base_price + price_change + (i * 0.5)
        volume = 100000 + i * 1000
        
        chart_data.append(ChartData(
            timestamp=current_time - timedelta(minutes=i*15),
            price=price,
            volume=volume,
            indicators={
                "rsi": 65.2 + (i * 0.1),
                "macd": 12.45 + (i * 0.05),
                "sma20": 2690.00 + (i * 0.2)
            }
        ))
    
    return chart_data


@app.get("/api/mobile/stocks/{symbol}/analysis")
async def get_stock_analysis(symbol: str):
    """Get comprehensive stock analysis"""
    return {
        "consensus": "BUY",
        "target_price": 2900.00,
        "upside": 5.45,
        "analysts": {
            "strong_buy": 7,
            "buy": 3,
            "hold": 2,
            "sell": 0,
            "strong_sell": 0
        },
        "technical_indicators": {
            "rsi": {
                "value": 65.2,
                "signal": "Neutral"
            },
            "macd": {
                "value": 12.45,
                "signal": "Bullish"
            },
            "sma_20": {
                "value": 2690.00,
                "signal": "Above"
            },
            "bollinger": {
                "upper": 2800.00,
                "middle": 2650.00,
                "lower": 2500.00,
                "signal": "Near upper band"
            }
        },
        "quantum_signals": [
            {
                "type": "BUY",
                "confidence": 0.85,
                "time_horizon": "1-3 months",
                "reasoning": "Strong quantum momentum pattern detected"
            }
        ]
    }


@app.get("/api/mobile/news", response_model=List[NewsItem])
async def get_market_news(limit: int = 20):
    """Get latest market news"""
    # Mock news data
    news_items = []
    for i in range(limit):
        news_items.append(NewsItem(
            id=str(uuid4()),
            title=f"Market Update {i+1}: Economic indicators show positive trends",
            summary="Latest economic data suggests continued growth momentum in key sectors with improved corporate earnings expectations.",
            source="Financial Times",
            published_at=datetime.utcnow() - timedelta(hours=i),
            sentiment_score=0.7 + (i * 0.1) % 0.3,
            impact="positive",
            related_symbols=["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS"]
        ))
    
    return news_items


@app.get("/api/mobile/alerts", response_model=List[AlertResponse])
async def get_user_alerts(current_user: dict = Depends(get_current_user), db=Depends(get_db)):
    """Get user's alerts"""
    # Mock alerts data
    alerts = [
        AlertResponse(
            id=str(uuid4()),
            symbol="RELIANCE.NS",
            alert_type="price",
            condition="above",
            threshold_value=2800.00,
            status="active",
            created_at=datetime.utcnow() - timedelta(days=1),
            message="RELIANCE.NS price above ₹2,800"
        ),
        AlertResponse(
            id=str(uuid4()),
            symbol="TCS.NS",
            alert_type="rsi",
            condition="below",
            threshold_value=30.00,
            status="active",
            created_at=datetime.utcnow() - timedelta(days=2),
            message="TCS.NS RSI below 30"
        )
    ]
    
    return alerts


@app.post("/api/mobile/alerts", response_model=dict)
async def create_alert(
    alert_data: AlertCreateRequest,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    """Create a new alert"""
    # Initialize alert API
    alert_api = AlertAPI(db)
    
    # Create alert based on type
    if alert_data.alert_type == "price":
        alert_id = await alert_api.create_price_alert(
            symbol=alert_data.symbol,
            condition=alert_data.condition,
            threshold=alert_data.threshold_value,
            user_id=current_user["user_id"],
            description=alert_data.description
        )
    elif alert_data.alert_type == "rsi":
        alert_id = await alert_api.create_rsi_alert(
            symbol=alert_data.symbol,
            condition=alert_data.condition,
            threshold=alert_data.threshold_value,
            user_id=current_user["user_id"],
            description=alert_data.description
        )
    else:
        raise HTTPException(status_code=400, detail="Unsupported alert type")
    
    return {
        "alert_id": alert_id,
        "message": "Alert created successfully",
        "status": "active"
    }


@app.delete("/api/mobile/alerts/{alert_id}")
async def delete_alert(
    alert_id: str,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    """Delete an alert"""
    alert_api = AlertAPI(db)
    success = await alert_api.delete_alert(alert_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return {"message": "Alert deleted successfully"}


@app.post("/api/mobile/backtest", response_model=BacktestResult)
async def run_backtest(
    backtest_request: BacktestRequest,
    background_tasks: BackgroundTasks,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    """Run strategy backtest"""
    # Mock backtest result
    return BacktestResult(
        total_return=24.67,
        annual_return=18.45,
        sharpe_ratio=1.32,
        max_drawdown=-8.23,
        win_rate=65.4,
        total_trades=87,
        equity_curve=[100000, 101500, 98500, 103200, 107800],
        monthly_returns=[2.3, -1.8, 4.1, 2.9, -0.8, 3.4],
        trade_history=[
            {
                "date": "2023-02-15",
                "symbol": "RELIANCE.NS",
                "type": "BUY",
                "price": 2650,
                "quantity": 100
            }
        ]
    )


@app.get("/api/mobile/quantum/signals", response_model=List[QuantumSignal])
async def get_quantum_signals(current_user: dict = Depends(get_current_user), db=Depends(get_db)):
    """Get current quantum trading signals"""
    signals = [
        QuantumSignal(
            symbol="RELIANCE.NS",
            signal_type="BUY",
            confidence=0.87,
            quantum_score=8.5,
            time_horizon="1-3 months",
            reasoning="Strong quantum entanglement pattern with bullish momentum indicators",
            price_target=2950.00,
            stop_loss=2680.00
        ),
        QuantumSignal(
            symbol="TCS.NS",
            signal_type="HOLD",
            confidence=0.72,
            quantum_score=6.8,
            time_horizon="2-4 weeks",
            reasoning="Quantum coherence stable, awaiting market catalyst",
            price_target=None,
            stop_loss=None
        ),
        QuantumSignal(
            symbol="HDFCBANK.NS",
            signal_type="SELL",
            confidence=0.79,
            quantum_score=7.2,
            time_horizon="1-2 months",
            reasoning="Quantum decoherence detected with bearish divergence",
            price_target=1580.00,
            stop_loss=1650.00
        )
    ]
    
    return signals


@app.get("/api/mobile/performance/summary")
async def get_performance_summary(
    period: str = "1M",
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    """Get performance summary for mobile dashboard"""
    # Calculate period dates
    end_date = datetime.utcnow()
    if period == "1D":
        start_date = end_date - timedelta(days=1)
    elif period == "1W":
        start_date = end_date - timedelta(weeks=1)
    elif period == "1M":
        start_date = end_date - timedelta(days=30)
    elif period == "3M":
        start_date = end_date - timedelta(days=90)
    elif period == "6M":
        start_date = end_date - timedelta(days=180)
    elif period == "1Y":
        start_date = end_date - timedelta(days=365)
    else:
        start_date = end_date - timedelta(days=30)
    
    # Mock performance data
    return {
        "period": period,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "returns": {
            "total": 8.45,
            "annualized": 24.67,
            "monthly": 2.3,
            "daily": 0.12
        },
        "risk_metrics": {
            "sharpe_ratio": 1.24,
            "max_drawdown": -8.2,
            "volatility": 15.6,
            "var_95": -2.8
        },
        "quantum_metrics": {
            "signal_accuracy": 78.5,
            "quantum_alpha": 3.2,
            "quantum_beta": 1.05
        },
        "trading_metrics": {
            "total_trades": 87,
            "win_rate": 65.4,
            "profit_factor": 1.75,
            "avg_trade": 0.8
        }
    }


@app.get("/api/mobile/performance/charts")
async def get_performance_charts(
    chart_type: str = "equity_curve",
    period: str = "1Y",
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    """Get performance charts for mobile visualization"""
    # Mock chart data
    if chart_type == "equity_curve":
        dates = pd.date_range(end=datetime.utcnow(), periods=365, freq='D')
        values = [100000 + i * 150 + np.random.normal(0, 500) for i in range(365)]
        
        return {
            "chart_type": chart_type,
            "data": [
                {"date": date.isoformat(), "value": value}
                for date, value in zip(dates, values)
            ],
            "benchmark_data": [
                {"date": date.isoformat(), "value": value * 0.95}
                for date, value in zip(dates, values)
            ]
        }
    
    elif chart_type == "monthly_returns":
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        returns = [2.3, -1.8, 4.1, 2.9, -0.8, 3.4, 2.1, -1.2, 4.5, 3.8, 2.1, 1.4]
        
        return {
            "chart_type": chart_type,
            "data": [
                {"month": month, "return": return_value}
                for month, return_value in zip(months, returns)
            ]
        }
    
    else:
        return {"error": "Unsupported chart type"}


@app.get("/api/mobile/settings/notifications")
async def get_notification_settings(current_user: dict = Depends(get_current_user), db=Depends(get_db)):
    """Get user's notification settings"""
    return {
        "price_alerts": True,
        "portfolio_updates": True,
        "quantum_signals": True,
        "market_news": False,
        "email": True,
        "sms": False,
        "push": True,
        "slack": False,
        "sound": True,
        "vibration": True
    }


@app.put("/api/mobile/settings/notifications")
async def update_notification_settings(
    settings: dict,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    """Update user's notification settings"""
    # Save settings to database
    return {"message": "Notification settings updated successfully"}


@app.get("/api/mobile/settings/trading")
async def get_trading_settings(current_user: dict = Depends(get_current_user), db=Depends(get_db)):
    """Get user's trading settings"""
    return {
        "auto_trading": False,
        "risk_level": 0.5,
        "max_position_size": 100000,
        "stop_loss_percent": 5.0,
        "take_profit_percent": 10.0,
        "max_daily_trades": 10,
        "trading_hours": {
            "start": "09:15",
            "end": "15:30"
        }
    }


@app.put("/api/mobile/settings/trading")
async def update_trading_settings(
    settings: dict,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    """Update user's trading settings"""
    # Save settings to database
    return {"message": "Trading settings updated successfully"}


@app.post("/api/mobile/support")
async def submit_support_ticket(
    ticket_data: dict,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    """Submit support ticket from mobile app"""
    ticket_id = str(uuid4())
    
    # Save ticket to database or external system
    return {
        "ticket_id": ticket_id,
        "message": "Support ticket submitted successfully",
        "estimated_response": "24 hours"
    }


@app.get("/api/mobile/support/tickets")
async def get_support_tickets(current_user: dict = Depends(get_current_user), db=Depends(get_db)):
    """Get user's support tickets"""
    # Mock support tickets
    return [
        {
            "id": str(uuid4()),
            "subject": "Question about quantum signals",
            "status": "open",
            "created_at": datetime.utcnow() - timedelta(days=2),
            "last_updated": datetime.utcnow() - timedelta(hours=5)
        },
        {
            "id": str(uuid4()),
            "subject": "Alert not working properly",
            "status": "resolved",
            "created_at": datetime.utcnow() - timedelta(days=7),
            "last_updated": datetime.utcnow() - timedelta(days=1)
        }
    ]


# Error handling
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return {"error": exc.detail, "status_code": exc.status_code}


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return {"error": "Internal server error", "status_code": 500}


if __name__ == "__main__":
    uvicorn.run(
        "mobile_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )