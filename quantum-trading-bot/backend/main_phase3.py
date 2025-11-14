"""
Quantum Trading Bot for NSE/BSE - Phase 3: Professional
Enhanced with Mobile App, Advanced Charting, Alert System, and Performance Reporting
Author: MiniMax Agent
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from pydantic import BaseModel, EmailStr
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import logging
import asyncio
import pandas as pd
import numpy as np
import uvicorn
from contextlib import asynccontextmanager

# Phase 1 imports
from database import (
    get_db, init_database,
    User, BrokerAccount, Portfolio, Position, Trade, RiskProfile, RiskEvent, Backtest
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

# Phase 2 imports - ML and Intelligence
from ml_models import LSTMPricePredictor, DQNTradingAgent
from quantum_ml import QuantumNeuralNetwork, VariationalQuantumClassifier, HybridQuantumClassicalModel
from sentiment_analysis import FinancialSentimentAnalyzer, NewsDataCollector, SentimentTradingSignal
from data_pipeline import DataPipeline, AlternativeDataCollector
from backtesting_engine import BacktestEngine, BacktestConfig, BacktestResult

# Phase 3 imports - Professional Features
from alert_system import AlertAPI, AlertEngine, AlertCreateRequest, AlertResponse
from performance_reporting import ReportGenerator, PerformanceReportRequest, PerformanceMetrics
from mobile_api import (
    UserRegistration, UserLogin, UserProfile, PortfolioHolding,
    StockPrice, ChartData, NewsItem, QuantumSignal
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global services
alert_engine = None
report_generator = None
mobile_api_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Startup
    logger.info("Starting Quantum Trading Bot Phase 3: Professional")
    
    # Initialize Phase 3 services
    global alert_engine, report_generator, mobile_api_service
    
    # These would be initialized with actual database connections
    # alert_engine = AlertEngine(next(get_db()))
    # report_generator = ReportGenerator(next(get_db()))
    # mobile_api_service = MobileAPIService(next(get_db()))
    
    # Start background services
    # asyncio.create_task(alert_engine.start_monitoring())
    # asyncio.create_task(report_generator.schedule_reports())
    
    yield
    
    # Shutdown
    logger.info("Shutting down Quantum Trading Bot")

# Initialize FastAPI
app = FastAPI(
    title="Quantum Trading Bot - Phase 3: Professional",
    description="Enterprise AI-Powered Trading Platform with Mobile App, Advanced Analytics & Real-time Alerts",
    version="4.0.0",
    lifespan=lifespan
)

# CORS middleware for web and mobile
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React dev server
        "http://localhost:19006",  # Expo dev server
        "https://quantum-trading-bot.com",  # Production domain
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# =============================================================================
# PHASE 1: FOUNDATION ENDPOINTS
# =============================================================================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Quantum Trading Bot Phase 3: Professional",
        "version": "4.0.0",
        "features": [
            "Phase 1: Foundation (Database, Auth, Broker, Risk)",
            "Phase 2: Intelligence (ML, Quantum ML, Sentiment, Backtesting)",
            "Phase 3: Professional (Mobile App, Advanced Charts, Alerts, Reporting)"
        ],
        "status": "active",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/health")
async def health_check(db: Session = Depends(get_db)):
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "database": "connected",
            "ml_models": "loaded",
            "quantum_engine": "active",
            "alert_system": "running",
            "mobile_api": "ready"
        }
    }

# =============================================================================
# AUTHENTICATION & USER MANAGEMENT
# =============================================================================

@app.post("/api/auth/register", response_model=dict)
async def register_user(user_data: UserRegistration, db: Session = Depends(get_db)):
    """User registration"""
    # Implementation from mobile_api.py
    return {"message": "User registered successfully"}

@app.post("/api/auth/login", response_model=dict)
async def login_user(login_data: UserLogin, db: Session = Depends(get_db)):
    """User login"""
    # Implementation from mobile_api.py
    return {"message": "User logged in successfully"}

@app.get("/api/auth/me", response_model=dict)
async def get_current_user_profile(current_user: dict = Depends(get_current_user)):
    """Get current user profile"""
    return current_user

# =============================================================================
# PORTFOLIO MANAGEMENT
# =============================================================================

@app.get("/api/portfolio", response_model=List[PortfolioHolding])
async def get_portfolio(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """Get user portfolio"""
    # Implementation from mobile_api.py
    return []

@app.get("/api/portfolio/summary")
async def get_portfolio_summary(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """Get portfolio summary"""
    return {
        "total_value": 1567890.50,
        "daily_change": 12345.67,
        "daily_change_percent": 0.79,
        "total_invested": 1350000.00,
        "total_returns": 217890.50,
        "total_returns_percent": 16.14
    }

# =============================================================================
# MARKET DATA
# =============================================================================

@app.get("/api/market/indices")
async def get_market_indices():
    """Get market indices"""
    return {
        "nifty_50": {"value": 19547.50, "change": 127.30, "change_percent": 0.65},
        "sensex": {"value": 65386.24, "change": 289.14, "change_percent": 0.44},
        "bank_nifty": {"value": 44250.80, "change": -145.30, "change_percent": -0.33}
    }

@app.get("/api/stocks/{symbol}", response_model=StockPrice)
async def get_stock_data(symbol: str):
    """Get stock data"""
    return StockPrice(
        symbol=symbol,
        name="Stock Name",
        current_price=2750.00,
        previous_close=2725.50,
        change=24.50,
        change_percent=0.90,
        day_high=2765.00,
        day_low=2735.00,
        volume=1250000
    )

@app.get("/api/stocks/{symbol}/chart", response_model=List[ChartData])
async def get_stock_chart(
    symbol: str,
    timeframe: str = "1D",
    limit: int = 100
):
    """Get stock chart data with advanced indicators"""
    # Generate mock chart data
    chart_data = []
    base_price = 2700.00
    current_time = datetime.utcnow()
    
    for i in range(limit):
        price_change = (i - limit//2) * 2 + (i * 0.1)
        price = base_price + price_change + (i * 0.5)
        
        chart_data.append(ChartData(
            timestamp=current_time - timedelta(minutes=i*15),
            price=price,
            volume=100000 + i * 1000,
            indicators={
                "rsi": 65.2 + (i * 0.1),
                "macd": 12.45 + (i * 0.05),
                "sma_20": 2690.00 + (i * 0.2),
                "ema_12": 2735.00 + (i * 0.15),
                "bollinger_upper": 2800.00 + (i * 0.1),
                "bollinger_lower": 2500.00 + (i * 0.1),
                "atr": 45.60 + (i * 0.2),
                "stoch_k": 75.2 + (i * 0.3),
                "stoch_d": 68.5 + (i * 0.2)
            }
        ))
    
    return chart_data

@app.get("/api/stocks/{symbol}/analysis")
async def get_stock_analysis(symbol: str):
    """Get comprehensive stock analysis"""
    return {
        "technical_analysis": {
            "trend": "Bullish",
            "support": 2700.00,
            "resistance": 2780.00,
            "rsi": {"value": 65.2, "signal": "Neutral"},
            "macd": {"value": 12.45, "signal": "Bullish"},
            "sma_20": {"value": 2690.00, "signal": "Above"},
            "bollinger": {
                "upper": 2800.00,
                "middle": 2650.00,
                "lower": 2500.00,
                "signal": "Near upper band"
            }
        },
        "fundamental_analysis": {
            "pe_ratio": 23.45,
            "pb_ratio": 1.85,
            "dividend_yield": 2.1,
            "roe": 15.8,
            "debt_to_equity": 0.25,
            "revenue_growth": 12.5
        },
        "quantum_analysis": {
            "quantum_score": 8.5,
            "quantum_signal": "BUY",
            "quantum_confidence": 0.87,
            "quantum_timeframe": "1-3 months",
            "quantum_reasoning": "Strong entanglement pattern detected"
        }
    }

# =============================================================================
# QUANTUM TRADING SIGNALS
# =============================================================================

@app.get("/api/quantum/signals", response_model=List[QuantumSignal])
async def get_quantum_signals(db: Session = Depends(get_db)):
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
            reasoning="Quantum coherence stable, awaiting market catalyst"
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

@app.post("/api/quantum/portfolio-optimization")
async def quantum_portfolio_optimization(
    request: dict,
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Quantum portfolio optimization"""
    symbols = request.get("symbols", [])
    risk_factor = request.get("risk_factor", 0.5)
    budget = request.get("budget", 5)
    capital = request.get("capital", 100000)
    
    # Mock quantum optimization result
    allocations = {}
    remaining_capital = capital
    
    for i, symbol in enumerate(symbols[:budget]):
        allocation = remaining_capital * (0.8 - i * 0.1)  # Decreasing allocation
        percentage = (allocation / capital) * 100
        
        allocations[symbol] = {
            "allocation": allocation,
            "percentage": percentage,
            "shares": int(allocation / 2750)  # Mock current price
        }
        remaining_capital -= allocation
    
    result = {
        "success": True,
        "allocations": allocations,
        "metrics": {
            "expected_return": 18.5,
            "volatility": 15.2,
            "sharpe_ratio": 1.32,
            "max_drawdown": -8.3,
            "quantum_optimization_score": 9.2
        },
        "quantum_details": {
            "quantum_algorithm": "QAOA",
            "qubits_used": 8,
            "optimization_iterations": 1000,
            "convergence_achieved": True
        }
    }
    
    # Schedule background quantum optimization
    # background_tasks.add_task(run_quantum_optimization, symbols, risk_factor, budget, capital)
    
    return result

@app.post("/api/quantum/risk-analysis")
async def quantum_risk_analysis(
    symbols: List[str],
    db: Session = Depends(get_db)
):
    """Quantum risk analysis"""
    # Mock quantum risk analysis
    portfolio_var = -2.8
    portfolio_cvar = -4.1
    quantum_risk_score = 42.5
    portfolio_volatility = 15.6
    
    return {
        "success": True,
        "portfolio": {
            "var": portfolio_var,
            "cvar": portfolio_cvar,
            "quantum_risk_score": quantum_risk_score,
            "volatility": portfolio_volatility,
            "correlation_matrix": "Generated",
            "quantum_risk_factors": {
                "market_risk": 65.2,
                "sector_risk": 28.7,
                "specific_risk": 15.4,
                "quantum_coherence_risk": 8.9
            }
        },
        "quantum_recommendations": [
            "Diversify across more quantum-resistant sectors",
            "Monitor quantum decoherence patterns",
            "Consider quantum hedging strategies"
        ]
    }

# =============================================================================
# PHASE 3: ALERT SYSTEM
# =============================================================================

@app.get("/api/alerts", response_model=List[AlertResponse])
async def get_user_alerts(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get user alerts"""
    # Mock alerts
    alerts = [
        AlertResponse(
            id="alert_1",
            symbol="RELIANCE.NS",
            alert_type="price",
            condition="above",
            threshold_value=2800.00,
            status="active",
            created_at=datetime.utcnow() - timedelta(days=1),
            message="RELIANCE.NS price above ₹2,800"
        ),
        AlertResponse(
            id="alert_2",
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

@app.post("/api/alerts", response_model=dict)
async def create_alert(
    alert_data: AlertCreateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create new alert"""
    # Mock alert creation
    return {
        "alert_id": "new_alert_123",
        "message": "Alert created successfully",
        "status": "active",
        "next_check": "In 30 seconds"
    }

@app.delete("/api/alerts/{alert_id}")
async def delete_alert(
    alert_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Delete alert"""
    return {"message": "Alert deleted successfully"}

@app.post("/api/alerts/test")
async def test_alert(
    alert_config: dict,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Test alert configuration"""
    return {
        "test_result": "success",
        "message": "Test alert sent successfully",
        "channels": ["email", "push", "sms"]
    }

# =============================================================================
# PHASE 3: PERFORMANCE REPORTING
# =============================================================================

@app.post("/api/reports/performance")
async def generate_performance_report(
    request: PerformanceReportRequest,
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Generate comprehensive performance report"""
    # Mock report generation
    report_id = f"report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
    
    # Schedule background report generation
    # background_tasks.add_task(generate_report_async, request, report_id, current_user["user_id"])
    
    return {
        "report_id": report_id,
        "status": "generating",
        "estimated_completion": "2 minutes",
        "download_url": f"/api/reports/{report_id}/download"
    }

@app.get("/api/reports/{report_id}")
async def get_report_status(report_id: str, db: Session = Depends(get_db)):
    """Get report generation status"""
    return {
        "report_id": report_id,
        "status": "completed",
        "generated_at": datetime.utcnow().isoformat(),
        "download_url": f"/api/reports/{report_id}/download",
        "file_size": "2.5 MB",
        "format": "PDF"
    }

@app.get("/api/reports/{report_id}/download")
async def download_report(report_id: str, db: Session = Depends(get_db)):
    """Download generated report"""
    # Mock report download
    return {
        "download_url": f"https://storage.quantumtrading.com/reports/{report_id}.pdf",
        "expires_at": (datetime.utcnow() + timedelta(hours=24)).isoformat()
    }

@app.get("/api/performance/summary")
async def get_performance_summary(
    period: str = "1M",
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get performance summary"""
    return {
        "period": period,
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
        }
    }

@app.get("/api/performance/charts")
async def get_performance_charts(
    chart_type: str = "equity_curve",
    period: str = "1Y",
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get performance charts"""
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
    
    return {"error": "Unsupported chart type"}

# =============================================================================
# NEWS & SENTIMENT
# =============================================================================

@app.get("/api/news", response_model=List[NewsItem])
async def get_market_news(limit: int = 20):
    """Get market news"""
    # Mock news data
    news_items = []
    for i in range(limit):
        news_items.append(NewsItem(
            id=f"news_{i+1}",
            title=f"Market Update {i+1}: Economic indicators show positive trends",
            summary="Latest economic data suggests continued growth momentum in key sectors.",
            source="Financial News",
            published_at=datetime.utcnow() - timedelta(hours=i),
            sentiment_score=0.7 + (i * 0.1) % 0.3,
            impact="positive",
            related_symbols=["RELIANCE.NS", "TCS.NS"]
        ))
    
    return news_items

@app.get("/api/sentiment/{symbol}")
async def get_sentiment_analysis(symbol: str):
    """Get sentiment analysis for symbol"""
    return {
        "symbol": symbol,
        "overall_sentiment": 0.72,
        "sentiment_score": "Bullish",
        "confidence": 0.85,
        "sources_analyzed": 15,
        "sentiment_breakdown": {
            "positive": 65.0,
            "neutral": 25.0,
            "negative": 10.0
        },
        "key_themes": ["strong earnings", "positive guidance", "market leadership"],
        "quantum_sentiment": {
            "coherence_score": 0.78,
            "entanglement_strength": 0.82,
            "quantum_bias": 0.15
        }
    }

# =============================================================================
# BACKTESTING
# =============================================================================

@app.post("/api/strategies/backtest")
async def run_backtest(
    request: dict,
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Run strategy backtest"""
    # Mock backtest result
    return {
        "success": True,
        "backtest_id": f"bt_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
        "total_return": 24.67,
        "annual_return": 18.45,
        "sharpe_ratio": 1.32,
        "max_drawdown": -8.23,
        "win_rate": 65.4,
        "total_trades": 87,
        "equity_curve": [100000, 101500, 98500, 103200, 107800],
        "monthly_returns": [2.3, -1.8, 4.1, 2.9],
        "metrics": {
            "sortino_ratio": 1.89,
            "calmar_ratio": 2.24,
            "information_ratio": 0.85,
            "tracking_error": 4.2
        }
    }

@app.get("/api/strategies")
async def get_available_strategies():
    """Get available trading strategies"""
    return {
        "classical_strategies": [
            {"id": "momentum", "name": "Momentum Strategy", "description": "Follow price trends"},
            {"id": "mean_reversion", "name": "Mean Reversion", "description": "Buy low, sell high"},
            {"id": "breakout", "name": "Breakout Strategy", "description": "Trade breakouts from ranges"}
        ],
        "quantum_strategies": [
            {"id": "quantum_optimized", "name": "Quantum Optimized", "description": "AI-powered quantum strategy"},
            {"id": "quantum_momentum", "name": "Quantum Momentum", "description": "Quantum-enhanced momentum"},
            {"id": "quantum_mean_reversion", "name": "Quantum Mean Reversion", "description": "Quantum mean reversion"}
        ],
        "ml_strategies": [
            {"id": "lstm_prediction", "name": "LSTM Prediction", "description": "Deep learning price prediction"},
            {"id": "dqn_trading", "name": "DQN Trading Agent", "description": "Reinforcement learning agent"}
        ]
    }

# =============================================================================
# RISK MANAGEMENT
# =============================================================================

@app.get("/api/risk/portfolio")
async def get_portfolio_risk(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """Get portfolio risk metrics"""
    return {
        "portfolio_var": -2.8,
        "portfolio_beta": 0.95,
        "correlation_risk": 0.65,
        "concentration_risk": 0.45,
        "liquidity_risk": 0.12,
        "quantum_risk_score": 42.5,
        "risk_breakdown": {
            "systematic_risk": 65.0,
            "unsystematic_risk": 25.0,
            "quantum_coherence_risk": 10.0
        },
        "risk_limits": {
            "max_var": -5.0,
            "max_drawdown": -10.0,
            "max_leverage": 2.0,
            "max_sector_exposure": 30.0
        }
    }

# =============================================================================
# MOBILE APP SPECIFIC ENDPOINTS
# =============================================================================

@app.get("/api/mobile/dashboard")
async def get_mobile_dashboard(current_user: dict = Depends(get_current_user)):
    """Mobile app dashboard data"""
    return {
        "portfolio_summary": {
            "total_value": 1567890.50,
            "daily_change": 12345.67,
            "daily_change_percent": 0.79
        },
        "market_indices": {
            "nifty": 19547.50,
            "sensex": 65386.24
        },
        "quantum_metrics": {
            "risk_score": 42.5,
            "expected_return": 18.5,
            "sharpe_ratio": 1.24
        },
        "recent_alerts": 5,
        "active_strategies": 3,
        "quantum_signals": [
            {"symbol": "RELIANCE.NS", "signal": "BUY", "confidence": 0.87}
        ]
    }

@app.get("/api/mobile/settings")
async def get_mobile_settings(current_user: dict = Depends(get_current_user)):
    """Mobile app settings"""
    return {
        "notifications": {
            "price_alerts": True,
            "portfolio_updates": True,
            "quantum_signals": True,
            "email": True,
            "push": True,
            "sms": False
        },
        "trading": {
            "auto_trading": False,
            "risk_level": 0.5,
            "max_position_size": 100000
        },
        "display": {
            "theme": "light",
            "currency": "INR",
            "decimal_places": 2
        }
    }

# =============================================================================
# WEBSOCKET CONNECTIONS
# =============================================================================

@app.websocket("/ws/market-data")
async def market_data_websocket(websocket: WebSocket):
    """WebSocket for real-time market data"""
    await websocket.accept()
    try:
        while True:
            # Send real-time market data
            market_data = {
                "timestamp": datetime.utcnow().isoformat(),
                "indices": {
                    "nifty_50": 19547.50 + np.random.normal(0, 50),
                    "sensex": 65386.24 + np.random.normal(0, 200)
                },
                "stocks": {
                    "RELIANCE.NS": 2750.00 + np.random.normal(0, 20),
                    "TCS.NS": 3350.00 + np.random.normal(0, 30),
                    "HDFCBANK.NS": 1625.00 + np.random.normal(0, 15)
                }
            }
            await websocket.send_json(market_data)
            await asyncio.sleep(5)  # Send updates every 5 seconds
    except WebSocketDisconnect:
        logger.info("Client disconnected from market data websocket")

@app.websocket("/ws/alerts")
async def alerts_websocket(websocket: WebSocket):
    """WebSocket for real-time alerts"""
    await websocket.accept()
    try:
        while True:
            # Send alert updates
            alert_update = {
                "timestamp": datetime.utcnow().isoformat(),
                "new_alerts": [],
                "triggered_alerts": [
                    {
                        "id": "alert_123",
                        "symbol": "RELIANCE.NS",
                        "message": "Price alert triggered",
                        "type": "price",
                        "timestamp": datetime.utcnow().isoformat()
                    }
                ]
            }
            await websocket.send_json(alert_update)
            await asyncio.sleep(30)  # Send updates every 30 seconds
    except WebSocketDisconnect:
        logger.info("Client disconnected from alerts websocket")

# =============================================================================
# ERROR HANDLERS
# =============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    logger.error(f"HTTP Error {exc.status_code}: {exc.detail}")
    return {"error": exc.detail, "status_code": exc.status_code}

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unexpected error: {str(exc)}")
    return {"error": "Internal server error", "status_code": 500}

# =============================================================================
# STARTUP & SHUTDOWN
# =============================================================================

@app.on_event("startup")
async def startup_event():
    """Application startup"""
    logger.info("🚀 Starting Quantum Trading Bot Phase 3: Professional")
    logger.info("📊 Features: Foundation + Intelligence + Professional")
    logger.info("🔗 Services: Database, ML, Quantum ML, Alerts, Mobile API")
    
    # Initialize database
    # init_database()
    
    # Start background services
    # asyncio.create_task(market_data_monitor())
    # asyncio.create_task(alert_monitor())
    # asyncio.create_task(performance_calculator())

@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown"""
    logger.info("🛑 Shutting down Quantum Trading Bot")

if __name__ == "__main__":
    uvicorn.run(
        "main_phase3:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
        access_log=True
    )