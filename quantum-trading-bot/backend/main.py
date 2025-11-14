"""
Quantum Trading Bot for NSE/BSE - Main FastAPI Backend
Author: MiniMax Agent
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Dict, Optional
import json
import asyncio
from datetime import datetime

app = FastAPI(
    title="Quantum Trading Bot - NSE/BSE",
    description="AI-Powered Quantum Trading System for Indian Stock Markets",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data Models
class StockQuery(BaseModel):
    symbols: List[str]
    start_date: str
    end_date: str

class PortfolioOptimizationRequest(BaseModel):
    symbols: List[str]
    risk_factor: float = 0.5
    budget: int = 10
    capital: float = 100000.0

class StrategyRequest(BaseModel):
    strategy_type: str  # momentum, mean_reversion, breakout, quantum_optimized
    symbols: List[str]
    parameters: Dict

class BacktestRequest(BaseModel):
    strategy: str
    symbols: List[str]
    start_date: str
    end_date: str
    initial_capital: float = 100000.0

# Active WebSocket connections
active_connections: List[WebSocket] = []

@app.get("/")
async def root():
    return {"message": "Quantum Trading Bot API - NSE/BSE", "status": "active"}

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "quantum_engine": "qiskit-finance",
        "version": "1.0.0"
    }

@app.get("/api/markets/status")
async def market_status():
    """Get NSE/BSE market status"""
    now = datetime.now()
    hour = now.hour
    
    # Simple market hours check (9:15 AM to 3:30 PM IST)
    is_open = 9 <= hour < 15 or (hour == 15 and now.minute <= 30)
    
    return {
        "nse": {
            "is_open": is_open,
            "name": "National Stock Exchange",
            "trading_hours": "09:15 - 15:30 IST"
        },
        "bse": {
            "is_open": is_open,
            "name": "Bombay Stock Exchange",
            "trading_hours": "09:15 - 15:30 IST"
        },
        "current_time": now.isoformat()
    }

# WebSocket for real-time updates
@app.websocket("/ws/market-data")
async def websocket_market_data(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Send simulated real-time data
            data = {
                "timestamp": datetime.now().isoformat(),
                "type": "market_update",
                "data": {
                    "NIFTY50": 19500 + (hash(str(datetime.now())) % 100),
                    "SENSEX": 65000 + (hash(str(datetime.now())) % 200)
                }
            }
            await websocket.send_json(data)
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        active_connections.remove(websocket)

@app.post("/api/quantum/portfolio-optimization")
async def quantum_portfolio_optimization(request: PortfolioOptimizationRequest):
    """
    Quantum-enhanced portfolio optimization using Qiskit Finance
    """
    from quantum_engine import QuantumPortfolioOptimizer
    
    optimizer = QuantumPortfolioOptimizer()
    result = await optimizer.optimize(
        symbols=request.symbols,
        risk_factor=request.risk_factor,
        budget=request.budget,
        capital=request.capital
    )
    
    return result

@app.post("/api/quantum/risk-analysis")
async def quantum_risk_analysis(symbols: List[str]):
    """
    Quantum VaR and CVaR calculation
    """
    from quantum_engine import QuantumRiskAnalyzer
    
    analyzer = QuantumRiskAnalyzer()
    result = await analyzer.analyze_risk(symbols)
    
    return result

@app.post("/api/strategies/backtest")
async def backtest_strategy(request: BacktestRequest):
    """
    Backtest trading strategies
    """
    from strategy_engine import BacktestEngine
    
    engine = BacktestEngine()
    result = await engine.run_backtest(
        strategy=request.strategy,
        symbols=request.symbols,
        start_date=request.start_date,
        end_date=request.end_date,
        initial_capital=request.initial_capital
    )
    
    return result

@app.post("/api/strategies/generate")
async def generate_quantum_strategy(request: StrategyRequest):
    """
    Generate quantum-optimized trading strategy
    """
    from strategy_engine import QuantumStrategyGenerator
    
    generator = QuantumStrategyGenerator()
    strategy = await generator.generate(
        strategy_type=request.strategy_type,
        symbols=request.symbols,
        parameters=request.parameters
    )
    
    return strategy

@app.get("/api/data/nse-stocks")
async def get_nse_stocks():
    """Get NSE stock list"""
    # Top NSE stocks
    stocks = [
        {"symbol": "RELIANCE.NS", "name": "Reliance Industries Ltd", "sector": "Energy"},
        {"symbol": "TCS.NS", "name": "Tata Consultancy Services", "sector": "IT"},
        {"symbol": "HDFCBANK.NS", "name": "HDFC Bank Ltd", "sector": "Banking"},
        {"symbol": "INFY.NS", "name": "Infosys Ltd", "sector": "IT"},
        {"symbol": "ICICIBANK.NS", "name": "ICICI Bank Ltd", "sector": "Banking"},
        {"symbol": "HINDUNILVR.NS", "name": "Hindustan Unilever", "sector": "FMCG"},
        {"symbol": "ITC.NS", "name": "ITC Ltd", "sector": "FMCG"},
        {"symbol": "SBIN.NS", "name": "State Bank of India", "sector": "Banking"},
        {"symbol": "BHARTIARTL.NS", "name": "Bharti Airtel Ltd", "sector": "Telecom"},
        {"symbol": "KOTAKBANK.NS", "name": "Kotak Mahindra Bank", "sector": "Banking"},
        {"symbol": "LT.NS", "name": "Larsen & Toubro Ltd", "sector": "Infrastructure"},
        {"symbol": "AXISBANK.NS", "name": "Axis Bank Ltd", "sector": "Banking"},
        {"symbol": "ASIANPAINT.NS", "name": "Asian Paints Ltd", "sector": "Paints"},
        {"symbol": "MARUTI.NS", "name": "Maruti Suzuki India", "sector": "Auto"},
        {"symbol": "TITAN.NS", "name": "Titan Company Ltd", "sector": "Retail"},
    ]
    
    return {"stocks": stocks, "count": len(stocks)}

@app.get("/api/data/market-indices")
async def get_market_indices():
    """Get major Indian market indices"""
    indices = [
        {"symbol": "^NSEI", "name": "NIFTY 50", "exchange": "NSE"},
        {"symbol": "^NSEBANK", "name": "NIFTY BANK", "exchange": "NSE"},
        {"symbol": "^BSESN", "name": "SENSEX", "exchange": "BSE"},
        {"symbol": "NIFTYJR", "name": "NIFTY Next 50", "exchange": "NSE"},
    ]
    
    return {"indices": indices}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
