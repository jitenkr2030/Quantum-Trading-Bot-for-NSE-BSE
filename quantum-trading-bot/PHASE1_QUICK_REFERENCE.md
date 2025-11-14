# 📋 Phase 1 Quick Reference Card

## 🚀 Quick Start (5 Minutes)

```bash
# 1. Install dependencies
cd quantum-trading-bot
pip install -r requirements.txt

# 2. Setup PostgreSQL
export DATABASE_URL="postgresql://trading_user:trading_pass@localhost:5432/quantum_trading_db"
python backend/setup_database.py

# 3. Start server
python backend/main_phase1.py

# 4. Test
python backend/test_phase1.py
```

**Server:** http://localhost:8000  
**API Docs:** http://localhost:8000/docs

---

## 📁 File Structure

```
quantum-trading-bot/
├── backend/
│   ├── main_phase1.py          ⭐ NEW (808 lines) - Enhanced API server
│   ├── database.py              ⭐ NEW (283 lines) - PostgreSQL models
│   ├── auth.py                  ⭐ NEW (334 lines) - JWT authentication
│   ├── brokers.py               ⭐ NEW (583 lines) - Zerodha/Upstox
│   ├── risk_manager.py          ⭐ NEW (536 lines) - Risk controls
│   ├── setup_database.py        ⭐ NEW (154 lines) - DB setup wizard
│   ├── test_phase1.py           ⭐ NEW (383 lines) - Test suite
│   ├── main.py                  (Original quantum features)
│   ├── quantum_engine.py        (Quantum algorithms)
│   └── strategy_engine.py       (Trading strategies)
│
├── PHASE1_GUIDE.md              ⭐ NEW (604 lines) - Complete guide
├── PHASE1_README.md             ⭐ NEW (518 lines) - Quick start
├── PHASE1_IMPLEMENTATION_SUMMARY.md ⭐ NEW (632 lines) - Summary
└── requirements.txt             📝 Updated
```

---

## 🔑 Core APIs

### Authentication
```bash
# Register
POST /api/auth/register
{
  "username": "trader1",
  "email": "trader1@example.com",
  "password": "SecurePass123!"
}

# Login (get token)
POST /api/auth/login
{
  "username": "trader1",
  "password": "SecurePass123!"
}
→ Returns: {"access_token": "eyJ...", "refresh_token": "eyJ..."}

# Use token
curl -H "Authorization: Bearer TOKEN" http://localhost:8000/api/auth/me
```

### Portfolio
```bash
# Create portfolio
POST /api/portfolios/create
{
  "name": "My Portfolio",
  "initial_capital": 100000
}

# List portfolios
GET /api/portfolios

# Get positions
GET /api/portfolios/1/positions
```

### Risk Management
```bash
# Setup risk limits
POST /api/risk/profile/create
{
  "portfolio_id": 1,
  "max_position_size": 50000,
  "max_daily_loss": 10000,
  "enable_kill_switch": true
}

# Get risk metrics
GET /api/risk/metrics/1
→ Returns: VaR, CVaR, risk score, leverage, etc.

# Deactivate kill switch
POST /api/risk/killswitch/deactivate/1
```

### Brokers
```bash
# Connect Zerodha
POST /api/brokers/connect
{
  "broker_name": "zerodha",
  "api_key": "your_key",
  "api_secret": "your_secret",
  "request_token": "token_from_zerodha"
}

# List broker accounts
GET /api/brokers/accounts
```

### Orders
```bash
# Place order (with automatic risk checks)
POST /api/orders/place
{
  "portfolio_id": 1,
  "symbol": "RELIANCE",
  "exchange": "NSE",
  "transaction_type": "BUY",
  "order_type": "LIMIT",
  "quantity": 10,
  "price": 2450.50,
  "product": "CNC"
}

# Get order history
GET /api/orders/history?portfolio_id=1
```

---

## 🗄️ Database Tables

| Table | Records | Purpose |
|-------|---------|---------|
| users | User accounts | Authentication & profiles |
| broker_accounts | API credentials | Broker connections |
| portfolios | User portfolios | Portfolio tracking |
| positions | Current holdings | Position management |
| trades | Order history | Execution records |
| risk_profiles | Risk settings | Risk limits |
| risk_events | Violations log | Risk monitoring |
| market_data | Price cache | Historical data |
| strategy_backtests | Backtest results | Strategy testing |

**Connect to DB:**
```bash
psql postgresql://trading_user:trading_pass@localhost:5432/quantum_trading_db
```

---

## 🛡️ Risk Checks (Automatic)

Every order is validated against:

| Check | Limit | Action on Breach |
|-------|-------|------------------|
| Kill Switch | ON/OFF | Block all orders |
| Position Size | e.g., ₹50,000 | Reject order |
| Max Positions | e.g., 15 stocks | Reject new position |
| Daily Loss | e.g., ₹10,000 | Activate kill switch |
| Portfolio Loss | e.g., 15% | Trading halt |
| Sector Exposure | e.g., 25% | Warning/rejection |
| Leverage | e.g., 1.0x | Block leveraged orders |
| VaR Limit | e.g., ₹20,000 | Risk alert |

---

## 🔌 Broker Integration

### Zerodha
1. **Get credentials:** https://kite.trade/
2. **Redirect user:** `https://kite.zerodha.com/connect/login?api_key=YOUR_KEY`
3. **Get request_token** from redirect
4. **Connect:** `POST /api/brokers/connect`

### Upstox
1. **Get credentials:** https://upstox.com/developer/
2. **Redirect user:** `https://api.upstox.com/v2/login/authorization/dialog?client_id=YOUR_KEY`
3. **Get authorization_code** from redirect
4. **Connect:** `POST /api/brokers/connect`

---

## 📊 Risk Metrics Explained

```python
{
  "portfolio_value": 150000,      # Total value
  "cash_balance": 50000,          # Available cash
  "invested_amount": 100000,      # In stocks
  "daily_pnl": 2500,              # Today's profit/loss
  "total_pnl": 50000,             # All-time P&L
  "portfolio_var": 3500,          # VaR @ 95% confidence
  "portfolio_cvar": 4900,         # Expected loss beyond VaR
  "max_drawdown": 0.08,           # 8% max historical loss
  "leverage": 0.67,               # 0.67x leverage
  "position_count": 12,           # 12 stocks
  "largest_position_pct": 15.5,   # Biggest holding: 15.5%
  "risk_score": 42.5              # Risk score: 42.5/100
}
```

**Risk Score Guide:**
- **0-25:** Low risk (conservative)
- **26-50:** Medium risk (balanced)
- **51-75:** High risk (aggressive)
- **76-100:** Critical risk (dangerous)

---

## 🧪 Testing

```bash
# Run comprehensive test suite
python backend/test_phase1.py

# Tests included:
# 1. ✅ API health check
# 2. ✅ User registration
# 3. ✅ User login
# 4. ✅ Get current user
# 5. ✅ Create portfolio
# 6. ✅ Get portfolios
# 7. ✅ Create risk profile
# 8. ✅ Get risk metrics
# 9. ✅ Broker integration demo
# 10. ✅ Order placement demo
```

---

## 🔧 Environment Variables

```bash
# Required
export DATABASE_URL="postgresql://user:pass@localhost:5432/dbname"
export SECRET_KEY="your-secret-key-min-32-characters"

# Optional (for broker testing)
export ZERODHA_API_KEY="your_zerodha_key"
export ZERODHA_API_SECRET="your_zerodha_secret"
export UPSTOX_API_KEY="your_upstox_key"
export UPSTOX_API_SECRET="your_upstox_secret"
```

---

## 🐛 Troubleshooting

### Database Connection Error
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Test connection
psql $DATABASE_URL

# Restart PostgreSQL
sudo systemctl restart postgresql
```

### Import Errors
```bash
pip install -r requirements.txt
```

### Token Expired
```bash
# Tokens expire after 60 minutes
# Login again to get new token
POST /api/auth/login
```

### Broker Authentication Failed
- **Zerodha:** Request token expires in 2-3 minutes - generate new one
- **Upstox:** Authorization code expires in 5 minutes - get new code

---

## 📚 Documentation

| Document | Lines | Purpose |
|----------|-------|---------|
| PHASE1_GUIDE.md | 604 | Complete implementation guide |
| PHASE1_README.md | 518 | Quick start guide |
| PHASE1_IMPLEMENTATION_SUMMARY.md | 632 | Technical summary |
| API Docs | Auto | http://localhost:8000/docs |

---

## 🎯 Key Features

✅ **User Authentication** - JWT tokens, bcrypt passwords  
✅ **PostgreSQL Database** - 9 tables, full ORM  
✅ **Broker Integration** - Zerodha + Upstox  
✅ **Risk Management** - 8+ metrics, kill switch  
✅ **Order Execution** - All order types supported  
✅ **Real-time Updates** - WebSocket support  
✅ **API Documentation** - Swagger UI included  
✅ **Testing Suite** - 10 automated tests  

---

## 🚀 Next Steps

1. **Get Broker Credentials**
   - Zerodha: https://kite.trade/
   - Upstox: https://upstox.com/developer/

2. **Test the System**
   ```bash
   python backend/test_phase1.py
   ```

3. **Connect Real Broker**
   ```bash
   POST /api/brokers/connect
   ```

4. **Start Trading!**
   ```bash
   POST /api/orders/place
   ```

---

## 📞 Quick Help

**Server not starting?**
→ Check PostgreSQL is running

**Database errors?**
→ Run `python backend/setup_database.py`

**Authentication failing?**
→ Check SECRET_KEY is set

**Broker connection failing?**
→ Verify API credentials are correct

**Need API documentation?**
→ Visit http://localhost:8000/docs

---

## 🎉 Success Indicators

You know Phase 1 is working when:

✅ Server starts without errors  
✅ Can register and login  
✅ Can create portfolio  
✅ Can setup risk profile  
✅ Risk metrics are calculated  
✅ Test suite passes all 10 tests  
✅ API docs are accessible  

---

**Phase 1 Complete!** 🎯  
**Ready for live trading with NSE/BSE!**

---

*Built by MiniMax Agent | November 2025*
