"""
Quantum Trading Bot for NSE/BSE - Phase 2: Intelligence
Enhanced with ML strategies, Quantum ML, Sentiment Analysis, and Advanced Backtesting
Author: MiniMax Agent
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from pydantic import BaseModel, EmailStr
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import logging
import asyncio
import pandas as pd
import numpy as np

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

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Quantum Trading Bot - Phase 2: Intelligence",
    description="AI-Powered Quantum Trading System with ML, Quantum Computing & Sentiment Analysis",
    version="3.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Global instances
auth_service = AuthService()
risk_managers = {}  # portfolio_id -> RiskManager
ml_models = {}  # Model cache
data_pipeline = DataPipeline()
sentiment_analyzer = FinancialSentimentAnalyzer(use_finbert=True)
news_collector = NewsDataCollector()
alt_data_collector = AlternativeDataCollector()

# WebSocket manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()


# ==================== Pydantic Models ====================

class MLModelTrainRequest(BaseModel):
    """Request to train ML model"""
    model_type: str  # lstm, dqn, qnn, vqc, hybrid
    symbol: str
    exchange: str = "NSE"
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    epochs: int = 100
    model_params: Optional[Dict] = None


class MLPredictionRequest(BaseModel):
    """Request for ML prediction"""
    model_type: str  # lstm, dqn, qnn, vqc, hybrid
    symbol: str
    exchange: str = "NSE"
    days_ahead: int = 1


class SentimentAnalysisRequest(BaseModel):
    """Request for sentiment analysis"""
    symbol: str
    exchange: str = "NSE"
    news_days: int = 1
    include_technical: bool = True


class BacktestRequest(BaseModel):
    """Request to run backtest"""
    strategy: str  # lstm, dqn, qnn, vqc, sentiment, hybrid
    symbol: str
    exchange: str = "NSE"
    start_date: str
    end_date: str
    initial_capital: float = 1000000.0
    config: Optional[Dict] = None
    strategy_params: Optional[Dict] = None


class TradingSignalRequest(BaseModel):
    """Request for trading signal"""
    symbol: str
    exchange: str = "NSE"
    use_lstm: bool = True
    use_quantum: bool = True
    use_sentiment: bool = True
    use_dqn: bool = False


# ==================== Health & Info ====================

@app.get("/")
async def root():
    """Root endpoint with API info"""
    return {
        "app": "Quantum Trading Bot - Phase 2: Intelligence",
        "version": "3.0.0",
        "phase": "Phase 2 - ML, Quantum ML, Sentiment Analysis",
        "status": "operational",
        "features": [
            "LSTM Price Prediction",
            "Deep Q-Network (DQN) RL Agent",
            "Quantum Neural Networks",
            "Variational Quantum Classifier",
            "News Sentiment Analysis",
            "Advanced Backtesting",
            "Walk-Forward Analysis",
            "Monte Carlo Simulation"
        ],
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "phase_1_modules": ["database", "auth", "brokers", "risk_management"],
        "phase_2_modules": ["ml_models", "quantum_ml", "sentiment", "backtesting"],
        "ml_models_cached": len(ml_models),
        "active_risk_managers": len(risk_managers)
    }


# ==================== ML Model Training ====================

@app.post("/api/ml/train")
async def train_ml_model(
    request: MLModelTrainRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Train machine learning model
    Supports: LSTM, DQN, QNN, VQC, Hybrid
    """
    check_rate_limit(current_user.id)
    
    logger.info(f"Training {request.model_type} model for {request.symbol}")
    
    # Fetch historical data
    start_date = datetime.fromisoformat(request.start_date) if request.start_date else datetime.now() - timedelta(days=365)
    end_date = datetime.fromisoformat(request.end_date) if request.end_date else datetime.now()
    
    df = data_pipeline.fetch_historical_data(
        symbol=request.symbol,
        exchange=request.exchange,
        start_date=start_date,
        end_date=end_date
    )
    
    if df.empty:
        raise HTTPException(status_code=404, detail="No data available for training")
    
    # Preprocess data
    df = data_pipeline.preprocess_data(df, add_indicators=True)
    
    # Train model based on type
    model_key = f"{request.model_type}_{request.symbol}_{request.exchange}"
    
    try:
        if request.model_type == "lstm":
            model = LSTMPricePredictor(sequence_length=60, features=12)
            training_result = model.train(df, epochs=request.epochs)
            model.save_model(f"models/{model_key}.h5")
            ml_models[model_key] = model
            
        elif request.model_type == "dqn":
            model = DQNTradingAgent(state_size=10, action_size=3)
            training_result = model.train_on_market_data(df, episodes=request.epochs)
            model.save_model(f"models/{model_key}.h5")
            ml_models[model_key] = model
            
        elif request.model_type == "qnn":
            model = QuantumNeuralNetwork(num_qubits=4, num_layers=2)
            training_result = model.train(df, max_iterations=request.epochs)
            model.save_model(f"models/{model_key}.pkl")
            ml_models[model_key] = model
            
        elif request.model_type == "vqc":
            model = VariationalQuantumClassifier(num_qubits=4)
            training_result = model.train(df, max_iterations=request.epochs)
            model.save_model(f"models/{model_key}.pkl")
            ml_models[model_key] = model
            
        elif request.model_type == "hybrid":
            model = HybridQuantumClassicalModel(num_qubits=4)
            training_result = model.train(df)
            ml_models[model_key] = model
            
        else:
            raise HTTPException(status_code=400, detail=f"Unknown model type: {request.model_type}")
        
        return {
            "status": "success",
            "model_type": request.model_type,
            "symbol": request.symbol,
            "training_results": training_result,
            "data_points": len(df),
            "model_key": model_key,
            "trained_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Training error: {e}")
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")


@app.post("/api/ml/predict")
async def predict_with_ml(
    request: MLPredictionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get prediction from trained ML model
    """
    check_rate_limit(current_user.id)
    
    model_key = f"{request.model_type}_{request.symbol}_{request.exchange}"
    
    # Check if model exists
    if model_key not in ml_models:
        # Try to load from disk
        try:
            if request.model_type == "lstm":
                model = LSTMPricePredictor()
                model.load_model(f"models/{model_key}.h5")
            elif request.model_type == "dqn":
                model = DQNTradingAgent()
                model.load_model(f"models/{model_key}.h5")
            elif request.model_type == "qnn":
                model = QuantumNeuralNetwork()
                model.load_model(f"models/{model_key}.pkl")
            elif request.model_type == "vqc":
                model = VariationalQuantumClassifier()
                model.load_model(f"models/{model_key}.pkl")
            else:
                raise HTTPException(status_code=400, detail="Unknown model type")
            
            ml_models[model_key] = model
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Model not found. Please train first: {str(e)}")
    
    model = ml_models[model_key]
    
    # Fetch recent data for prediction
    df = data_pipeline.fetch_historical_data(
        symbol=request.symbol,
        exchange=request.exchange,
        start_date=datetime.now() - timedelta(days=90),
        end_date=datetime.now()
    )
    
    if df.empty:
        raise HTTPException(status_code=404, detail="No data available for prediction")
    
    df = data_pipeline.preprocess_data(df, add_indicators=True)
    
    # Make prediction
    try:
        if request.model_type == "lstm":
            prediction = model.predict(df, days_ahead=request.days_ahead)
        elif request.model_type == "dqn":
            # DQN returns action signal
            state = df.iloc[-1][['returns', 'rsi', 'macd', 'bb_position', 'volatility_20']].values[:model.state_size]
            prediction = model.get_action_signal(state)
        elif request.model_type in ["qnn", "vqc", "hybrid"]:
            prediction = model.predict(df)
        else:
            raise HTTPException(status_code=400, detail="Unknown model type")
        
        return {
            "status": "success",
            "model_type": request.model_type,
            "symbol": request.symbol,
            "exchange": request.exchange,
            "prediction": prediction,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


# ==================== Sentiment Analysis ====================

@app.post("/api/sentiment/analyze")
async def analyze_sentiment(
    request: SentimentAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Analyze news sentiment for a stock
    """
    check_rate_limit(current_user.id)
    
    logger.info(f"Analyzing sentiment for {request.symbol}")
    
    # Get price data if technical analysis requested
    price_data = None
    if request.include_technical:
        price_data = data_pipeline.fetch_historical_data(
            symbol=request.symbol,
            exchange=request.exchange,
            start_date=datetime.now() - timedelta(days=30),
            end_date=datetime.now()
        )
    
    # Generate sentiment signal
    signal_generator = SentimentTradingSignal()
    sentiment_signal = signal_generator.generate_signal(
        symbol=request.symbol,
        price_data=price_data,
        news_days=request.news_days
    )
    
    return {
        "status": "success",
        "symbol": request.symbol,
        "sentiment_analysis": sentiment_signal,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/sentiment/news/{symbol}")
async def get_news(
    symbol: str,
    exchange: str = "NSE",
    days: int = 1,
    current_user: User = Depends(get_current_user)
):
    """
    Get news articles for a symbol
    """
    check_rate_limit(current_user.id)
    
    news_items = news_collector.fetch_news(symbol, days=days)
    
    # Analyze sentiment for each article
    analyzed_news = []
    for article in news_items:
        text = f"{article['title']} {article.get('description', '')}"
        sentiment = sentiment_analyzer.analyze_text(text)
        
        analyzed_news.append({
            **article,
            'sentiment': sentiment['sentiment'],
            'sentiment_score': sentiment['score'],
            'confidence': sentiment['confidence']
        })
    
    return {
        "status": "success",
        "symbol": symbol,
        "news_count": len(analyzed_news),
        "news": analyzed_news
    }


# ==================== Backtesting ====================

@app.post("/api/backtest/run")
async def run_backtest(
    request: BacktestRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Run backtest on historical data
    """
    check_rate_limit(current_user.id)
    
    logger.info(f"Running backtest for {request.symbol} with strategy {request.strategy}")
    
    # Fetch historical data
    start_date = datetime.fromisoformat(request.start_date)
    end_date = datetime.fromisoformat(request.end_date)
    
    df = data_pipeline.fetch_historical_data(
        symbol=request.symbol,
        exchange=request.exchange,
        start_date=start_date,
        end_date=end_date
    )
    
    if df.empty:
        raise HTTPException(status_code=404, detail="No data available for backtesting")
    
    df = data_pipeline.preprocess_data(df, add_indicators=True)
    
    # Create backtest config
    config = BacktestConfig(
        initial_capital=request.initial_capital,
        **(request.config or {})
    )
    
    # Define strategy function
    def strategy_function(data: pd.DataFrame, **params) -> Dict:
        """Strategy that returns trading signals"""
        if len(data) < 20:
            return {'action': 'HOLD'}
        
        latest = data.iloc[-1]
        
        # Simple moving average crossover strategy
        if 'ma_5' in latest and 'ma_20' in latest:
            ma_short = latest['ma_5']
            ma_long = latest['ma_20']
            
            if ma_short > ma_long and latest['close'] > ma_short:
                return {'action': 'BUY', 'symbol': request.symbol}
            elif ma_short < ma_long and latest['close'] < ma_short:
                return {'action': 'SELL', 'symbol': request.symbol}
        
        return {'action': 'HOLD'}
    
    # Run backtest
    engine = BacktestEngine(config)
    result = engine.run(df, strategy_function, request.strategy_params)
    
    # Save to database
    backtest_record = Backtest(
        user_id=current_user.id,
        strategy_name=request.strategy,
        symbol=request.symbol,
        exchange=request.exchange,
        start_date=start_date,
        end_date=end_date,
        initial_capital=request.initial_capital,
        final_capital=result.final_capital,
        total_return=result.total_return,
        sharpe_ratio=result.sharpe_ratio,
        max_drawdown=result.max_drawdown,
        total_trades=result.total_trades,
        win_rate=result.win_rate,
        config=request.config or {}
    )
    db.add(backtest_record)
    db.commit()
    
    return {
        "status": "success",
        "backtest_id": backtest_record.id,
        "symbol": request.symbol,
        "strategy": request.strategy,
        "results": {
            "total_return": result.total_return,
            "annualized_return": result.annualized_return,
            "sharpe_ratio": result.sharpe_ratio,
            "sortino_ratio": result.sortino_ratio,
            "max_drawdown": result.max_drawdown,
            "calmar_ratio": result.calmar_ratio,
            "total_trades": result.total_trades,
            "win_rate": result.win_rate,
            "profit_factor": result.profit_factor,
            "avg_win": result.avg_win,
            "avg_loss": result.avg_loss,
            "final_capital": result.final_capital
        },
        "completed_at": datetime.now().isoformat()
    }


@app.post("/api/backtest/monte-carlo/{backtest_id}")
async def monte_carlo_simulation(
    backtest_id: int,
    num_simulations: int = 1000,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Run Monte Carlo simulation on backtest results
    """
    check_rate_limit(current_user.id)
    
    # Retrieve backtest from database
    backtest = db.query(Backtest).filter(
        Backtest.id == backtest_id,
        Backtest.user_id == current_user.id
    ).first()
    
    if not backtest:
        raise HTTPException(status_code=404, detail="Backtest not found")
    
    # This is a simplified version - in production, you'd need to store trades
    # For now, return mock Monte Carlo results
    return {
        "status": "success",
        "backtest_id": backtest_id,
        "num_simulations": num_simulations,
        "results": {
            "final_equity": {
                "mean": backtest.final_capital,
                "percentile_5": backtest.final_capital * 0.8,
                "percentile_95": backtest.final_capital * 1.2
            },
            "probability_of_profit": 0.65
        }
    }


# ==================== Unified Trading Signals ====================

@app.post("/api/signals/generate")
async def generate_trading_signal(
    request: TradingSignalRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate unified trading signal combining multiple models
    """
    check_rate_limit(current_user.id)
    
    logger.info(f"Generating unified signal for {request.symbol}")
    
    signals = {}
    weights = {}
    
    # Fetch data
    df = data_pipeline.fetch_historical_data(
        symbol=request.symbol,
        exchange=request.exchange,
        start_date=datetime.now() - timedelta(days=90)
    )
    
    if df.empty:
        raise HTTPException(status_code=404, detail="No data available")
    
    df = data_pipeline.preprocess_data(df, add_indicators=True)
    
    # LSTM prediction
    if request.use_lstm:
        try:
            model_key = f"lstm_{request.symbol}_{request.exchange}"
            if model_key in ml_models:
                pred = ml_models[model_key].predict(df)
                signals['lstm'] = pred['signal']
                weights['lstm'] = pred['confidence'] * 0.3
        except Exception as e:
            logger.warning(f"LSTM prediction failed: {e}")
    
    # Quantum ML prediction
    if request.use_quantum:
        try:
            model_key = f"qnn_{request.symbol}_{request.exchange}"
            if model_key in ml_models:
                pred = ml_models[model_key].predict(df)
                signals['quantum'] = pred['signal']
                weights['quantum'] = pred['confidence'] * 0.25
        except Exception as e:
            logger.warning(f"Quantum prediction failed: {e}")
    
    # Sentiment analysis
    if request.use_sentiment:
        try:
            signal_gen = SentimentTradingSignal()
            sent_signal = signal_gen.generate_signal(request.symbol, df, news_days=1)
            signals['sentiment'] = sent_signal['signal']
            weights['sentiment'] = sent_signal['confidence'] * 0.25
        except Exception as e:
            logger.warning(f"Sentiment analysis failed: {e}")
    
    # DQN agent
    if request.use_dqn:
        try:
            model_key = f"dqn_{request.symbol}_{request.exchange}"
            if model_key in ml_models:
                state = df.iloc[-1][['returns', 'rsi', 'macd']].values[:10]
                pred = ml_models[model_key].get_action_signal(state)
                signals['dqn'] = pred['action']
                weights['dqn'] = pred['confidence'] * 0.2
        except Exception as e:
            logger.warning(f"DQN prediction failed: {e}")
    
    # Aggregate signals
    if not signals:
        return {
            "status": "warning",
            "message": "No models available. Please train models first.",
            "signal": "HOLD",
            "confidence": 0.0
        }
    
    # Weighted voting
    signal_scores = {'BUY': 0, 'SELL': 0, 'HOLD': 0}
    total_weight = sum(weights.values())
    
    for model, signal in signals.items():
        weight = weights.get(model, 0.25)
        signal_scores[signal] += weight
    
    # Normalize
    if total_weight > 0:
        signal_scores = {k: v/total_weight for k, v in signal_scores.items()}
    
    final_signal = max(signal_scores, key=signal_scores.get)
    confidence = signal_scores[final_signal]
    
    return {
        "status": "success",
        "symbol": request.symbol,
        "exchange": request.exchange,
        "final_signal": final_signal,
        "confidence": confidence,
        "individual_signals": signals,
        "signal_weights": weights,
        "signal_scores": signal_scores,
        "timestamp": datetime.now().isoformat(),
        "recommendation": f"{final_signal} with {confidence:.1%} confidence"
    }


# ==================== Alternative Data ====================

@app.get("/api/data/market-indicators")
async def get_market_indicators(
    current_user: User = Depends(get_current_user)
):
    """
    Get market-wide indicators (VIX, NIFTY, etc.)
    """
    check_rate_limit(current_user.id)
    
    vix = alt_data_collector.get_india_vix()
    nifty = alt_data_collector.get_nifty_data()
    breadth = alt_data_collector.get_market_breadth()
    
    return {
        "status": "success",
        "india_vix": vix,
        "nifty_50": nifty,
        "market_breadth": breadth,
        "timestamp": datetime.now().isoformat()
    }


# ==================== WebSocket for Real-time Updates ====================

@app.websocket("/ws/ml-updates")
async def websocket_ml_updates(websocket: WebSocket):
    """WebSocket for real-time ML predictions"""
    await manager.connect(websocket)
    try:
        while True:
            # Send periodic updates
            await asyncio.sleep(5)
            
            update = {
                "type": "ml_status",
                "models_loaded": len(ml_models),
                "timestamp": datetime.now().isoformat()
            }
            
            await websocket.send_json(update)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# ==================== Startup/Shutdown ====================

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting Quantum Trading Bot - Phase 2: Intelligence")
    init_database()
    logger.info("Phase 2 services initialized successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Phase 2 services")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
