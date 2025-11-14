# Quantum Trading Bot - Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Installation

```bash
# Navigate to the project directory
cd /workspace/quantum-trading-bot

# Install dependencies (already installed in this environment)
pip install -r requirements.txt
```

### Step 2: Start the Backend

```bash
cd backend
python main.py
```

The API server will start on `http://localhost:8000`

### Step 3: Open the Dashboard

Open `frontend/index.html` in your browser or serve it:

```bash
cd frontend
python -m http.server 8080
```

Access the dashboard at `http://localhost:8080`

### Step 4: Run Examples

```bash
# From the project root
python examples.py
```

## 📊 Quick API Examples

### Portfolio Optimization

```python
import requests

response = requests.post('http://localhost:8000/api/quantum/portfolio-optimization', json={
    "symbols": ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS"],
    "risk_factor": 0.5,
    "budget": 3,
    "capital": 100000.0
})

print(response.json())
```

### Risk Analysis

```python
response = requests.post('http://localhost:8000/api/quantum/risk-analysis', json=[
    "TCS.NS", "INFY.NS", "WIPRO.NS"
])

print(response.json())
```

### Backtest Strategy

```python
response = requests.post('http://localhost:8000/api/strategies/backtest', json={
    "strategy": "momentum",
    "symbols": ["TCS.NS", "INFY.NS"],
    "start_date": "2023-01-01",
    "end_date": "2024-11-14",
    "initial_capital": 100000.0
})

print(response.json())
```

## 🎯 Dashboard Features

### 1. Portfolio Optimizer
- Select up to 10 NSE/BSE stocks
- Adjust risk factor (0 = conservative, 1 = aggressive)
- Set budget (number of stocks to select)
- View optimized allocations and expected returns

### 2. Strategy Backtester
- Choose strategy: Momentum, Mean Reversion, Breakout, or Quantum
- Set initial capital
- View performance metrics and equity curve

### 3. Risk Analyzer
- Calculate VaR and CVaR
- Quantum risk score (0-100)
- Individual stock risk metrics

### 4. Market Monitor
- Real-time NIFTY 50 and SENSEX
- Market status (open/closed)
- Live updates via WebSocket

## 🔬 Understanding Quantum Features

### QAOA Portfolio Optimization

The system uses the Quantum Approximate Optimization Algorithm (QAOA) to find optimal portfolio allocations:

```python
# Traditional approach: Try all combinations (exponential)
# Quantum approach: QAOA explores solution space efficiently

from qiskit_algorithms import QAOA
from qiskit.primitives import Sampler

qaoa = QAOA(sampler=Sampler(), reps=3)
# Automatically finds near-optimal solution
```

**Benefits:**
- Handles larger portfolios efficiently
- Better risk-return tradeoff
- Accounts for correlations between assets

### Quantum Risk Analysis

Uses quantum amplitude estimation for more accurate risk metrics:

```python
# Traditional Monte Carlo: 10,000 simulations
# Quantum Amplitude Estimation: Fewer iterations, higher accuracy
```

**Advantages:**
- More accurate tail risk estimation
- Faster computation for complex portfolios
- Better handling of rare events

## 📈 Trading Strategies Explained

### 1. Momentum Strategy
- **Entry**: Buy when stock shows strong positive momentum (>5% gain over lookback period)
- **Exit**: Sell on momentum reversal (<-2%) or take profit (>15%)
- **Best for**: Trending markets, tech stocks

### 2. Mean Reversion
- **Entry**: Buy when price is 5% below moving average
- **Exit**: Sell when price returns to or exceeds moving average
- **Best for**: Range-bound markets, large-cap stocks

### 3. Breakout Strategy
- **Entry**: Buy on breakout above resistance
- **Exit**: Sell on breakdown or target reached
- **Best for**: Volatile stocks, news-driven moves

### 4. Quantum Optimized
- **Dynamic**: Uses QAOA to rebalance portfolio weekly
- **Adaptive**: Adjusts to market conditions
- **Best for**: Long-term investors, diversified portfolios

## 🎨 Dashboard Tips

1. **Select Multiple Stocks**: Hold Ctrl (Windows) or Cmd (Mac) to select multiple stocks
2. **Monitor Risk**: Keep Quantum Risk Score below 60 for moderate risk
3. **Backtest First**: Always backtest strategies before live trading
4. **Diversify**: Use 5-10 stocks for optimal diversification
5. **Regular Rebalancing**: Run optimization weekly for best results

## 🛡️ Risk Management Best Practices

1. **Position Sizing**: Never allocate more than 20% to a single stock
2. **Stop Losses**: Set stop losses at 2-3% below entry
3. **Diversification**: Include stocks from different sectors
4. **Capital Preservation**: Start with paper trading
5. **Monitor Daily**: Check quantum risk score daily

## 📊 Sample Portfolios

### Conservative (Risk Score < 40)
```python
symbols = ["HDFCBANK.NS", "TCS.NS", "HINDUNILVR.NS", "ITC.NS"]
risk_factor = 0.3
```

### Moderate (Risk Score 40-60)
```python
symbols = ["RELIANCE.NS", "INFY.NS", "ICICIBANK.NS", "MARUTI.NS", "SBIN.NS"]
risk_factor = 0.5
```

### Aggressive (Risk Score > 60)
```python
symbols = ["ADANIENT.NS", "ZOMATO.NS", "PAYTM.NS", "NYKAA.NS"]
risk_factor = 0.8
```

## 🔧 Troubleshooting

### Issue: "Module not found"
```bash
pip install qiskit qiskit-finance qiskit-algorithms qiskit-optimization
```

### Issue: "Market data not loading"
Check internet connection - yfinance needs internet to fetch data

### Issue: "Optimization taking too long"
- Reduce number of stocks
- Decrease QAOA repetitions in quantum_engine.py

### Issue: "WebSocket connection failed"
Ensure backend is running on port 8000

## 📚 Next Steps

1. **Explore Examples**: Run `python examples.py` to see all features
2. **Read Documentation**: Check README.md for detailed information
3. **Customize Strategies**: Modify strategy_engine.py for your needs
4. **Add More Stocks**: Update NSE stock list in main.py
5. **Deploy to Production**: Follow deployment guide for live trading

## 🔗 Useful Links

- **API Documentation**: http://localhost:8000/docs (when server is running)
- **Qiskit Finance**: https://qiskit-community.github.io/qiskit-finance/
- **NSE India**: https://www.nseindia.com/
- **SEBI Guidelines**: https://www.sebi.gov.in/

## ⚠️ Important Notes

1. **Paper Trading First**: Test thoroughly before real money
2. **SEBI Compliance**: Ensure compliance with Indian regulations
3. **Tax Implications**: Consult tax advisor for trading profits
4. **Broker Integration**: Connect to Zerodha/Angel API for live trading
5. **Risk Disclaimer**: Past performance ≠ future results

---

**Happy Quantum Trading! 🚀📈**
