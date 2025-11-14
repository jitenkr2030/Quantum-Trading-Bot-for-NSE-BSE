# Phase 1: Foundation - Implementation Guide

## 🎯 Overview

Phase 1 adds enterprise-grade foundation to the Quantum Trading Bot:

✅ **User Authentication** - JWT-based secure authentication  
✅ **PostgreSQL Database** - Persistent data storage  
✅ **Broker Integration** - Live trading with Zerodha/Upstox  
✅ **Advanced Risk Management** - Real-time risk controls & circuit breakers  

---

## 📦 Installation

### 1. Install Dependencies

```bash
cd quantum-trading-bot
pip install -r requirements.txt
```

### 2. Install PostgreSQL

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**macOS:**
```bash
brew install postgresql
brew services start postgresql
```

**Windows:**
Download from [https://www.postgresql.org/download/windows/](https://www.postgresql.org/download/windows/)

---

## 🗄️ Database Setup

### 1. Create Database

```bash
# Login as postgres user
sudo -u postgres psql

# In PostgreSQL console
CREATE USER trading_user WITH PASSWORD 'trading_pass';
CREATE DATABASE quantum_trading_db OWNER trading_user;
GRANT ALL PRIVILEGES ON DATABASE quantum_trading_db TO trading_user;
\q
```

### 2. Set Environment Variable

Add to `~/.bashrc` or `~/.zshrc`:

```bash
export DATABASE_URL="postgresql://trading_user:trading_pass@localhost:5432/quantum_trading_db"
export SECRET_KEY="your-secret-key-here-change-in-production"
```

Then reload:
```bash
source ~/.bashrc  # or source ~/.zshrc
```

### 3. Initialize Database

```bash
cd backend
python setup_database.py
```

This will:
- Create all database tables
- Create an admin user
- Setup initial configuration

---

## 🚀 Running the Application

### Start Backend Server

```bash
cd backend
python main_phase1.py
```

Server will start at: **http://localhost:8000**  
API Documentation: **http://localhost:8000/docs**

---

## 🔐 Authentication Flow

### 1. Register User

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "trader1",
    "email": "trader1@example.com",
    "password": "SecurePass123!",
    "full_name": "John Trader"
  }'
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "trader1",
    "email": "trader1@example.com"
  }
}
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "trader1",
    "password": "SecurePass123!"
  }'
```

### 3. Access Protected Endpoints

Use the `access_token` in Authorization header:

```bash
curl -X GET "http://localhost:8000/api/auth/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 🔌 Broker Integration

### Zerodha Kite API

#### 1. Get API Credentials

1. Visit [https://kite.trade/](https://kite.trade/)
2. Create a publisher account
3. Create an app to get `api_key` and `api_secret`

#### 2. Generate Request Token

Redirect user to Zerodha login:
```
https://kite.zerodha.com/connect/login?api_key=YOUR_API_KEY&v=3
```

After login, you'll receive `request_token` in redirect URL.

#### 3. Connect Broker

```bash
curl -X POST "http://localhost:8000/api/brokers/connect" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "broker_name": "zerodha",
    "api_key": "YOUR_API_KEY",
    "api_secret": "YOUR_API_SECRET",
    "request_token": "REQUEST_TOKEN_FROM_REDIRECT"
  }'
```

### Upstox API

#### 1. Get API Credentials

1. Visit [https://upstox.com/developer/](https://upstox.com/developer/)
2. Create an app to get `api_key` and `api_secret`

#### 2. Generate Authorization Code

Redirect user to:
```
https://api.upstox.com/v2/login/authorization/dialog?client_id=YOUR_API_KEY&redirect_uri=YOUR_REDIRECT_URI&response_type=code
```

#### 3. Connect Broker

```bash
curl -X POST "http://localhost:8000/api/brokers/connect" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "broker_name": "upstox",
    "api_key": "YOUR_API_KEY",
    "api_secret": "YOUR_API_SECRET",
    "authorization_code": "CODE_FROM_REDIRECT"
  }'
```

---

## 💼 Portfolio Management

### 1. Create Portfolio

```bash
curl -X POST "http://localhost:8000/api/portfolios/create" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Quantum Portfolio",
    "description": "Main trading portfolio",
    "initial_capital": 100000
  }'
```

### 2. Get Portfolios

```bash
curl -X GET "http://localhost:8000/api/portfolios" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 3. Get Portfolio Positions

```bash
curl -X GET "http://localhost:8000/api/portfolios/1/positions" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 🛡️ Risk Management

### 1. Create Risk Profile

```bash
curl -X POST "http://localhost:8000/api/risk/profile/create" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "portfolio_id": 1,
    "max_position_size": 50000,
    "max_positions": 15,
    "max_sector_exposure": 0.25,
    "max_daily_loss": 10000,
    "max_portfolio_loss": 0.15,
    "max_leverage": 1.0,
    "var_confidence_level": 0.95,
    "max_var": 20000,
    "enable_kill_switch": true,
    "enable_risk_alerts": true
  }'
```

### 2. Get Risk Metrics

```bash
curl -X GET "http://localhost:8000/api/risk/metrics/1" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

Response:
```json
{
  "portfolio_value": 100000,
  "cash_balance": 50000,
  "invested_amount": 50000,
  "total_pnl": 5000,
  "daily_pnl": 1200,
  "portfolio_var": 3500,
  "portfolio_cvar": 4900,
  "max_drawdown": 0.08,
  "leverage": 0.5,
  "position_count": 8,
  "largest_position_pct": 15.5,
  "sector_exposures": {
    "Technology": 0.35,
    "Finance": 0.25,
    "Healthcare": 0.20
  },
  "risk_score": 42.5
}
```

### 3. Deactivate Kill Switch

```bash
curl -X POST "http://localhost:8000/api/risk/killswitch/deactivate/1" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 4. Get Risk Events

```bash
curl -X GET "http://localhost:8000/api/risk/events?portfolio_id=1&limit=50" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 📈 Order Execution

### Place Order (with automatic risk checks)

```bash
curl -X POST "http://localhost:8000/api/orders/place" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "portfolio_id": 1,
    "symbol": "RELIANCE",
    "exchange": "NSE",
    "transaction_type": "BUY",
    "order_type": "LIMIT",
    "quantity": 10,
    "price": 2450.50,
    "product": "CNC"
  }'
```

**Order Types:**
- `MARKET` - Market order (immediate execution at current price)
- `LIMIT` - Limit order (execute only at specified price or better)
- `SL` - Stop Loss (trigger at stop price, execute at limit price)
- `SL-M` - Stop Loss Market (trigger at stop price, execute at market)

**Product Types:**
- `CNC` - Cash and Carry (delivery)
- `MIS` - Margin Intraday Square off
- `NRML` - Normal (F&O)

**Automatic Risk Checks:**
- ✅ Kill switch status
- ✅ Position size limit
- ✅ Maximum positions limit
- ✅ Sufficient balance
- ✅ Leverage limit
- ✅ Sector exposure

### Get Order History

```bash
curl -X GET "http://localhost:8000/api/orders/history?portfolio_id=1" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 🌐 WebSocket for Real-time Updates

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/portfolio/1');

ws.onmessage = function(event) {
  const data = JSON.parse(event.data);
  console.log('Portfolio Update:', data);
};

ws.onopen = function() {
  console.log('WebSocket connected');
};
```

---

## 🗃️ Database Schema

### Core Tables

1. **users** - User accounts
2. **broker_accounts** - Broker API credentials
3. **portfolios** - User portfolios
4. **positions** - Current holdings
5. **trades** - Order execution history
6. **risk_profiles** - Risk management settings
7. **risk_events** - Risk violation logs
8. **market_data** - Historical market data cache
9. **strategy_backtests** - Backtest results

---

## 🔒 Security Best Practices

### 1. Environment Variables

**NEVER** commit sensitive data to git. Use environment variables:

```bash
# .env file (add to .gitignore)
DATABASE_URL=postgresql://user:pass@localhost:5432/dbname
SECRET_KEY=your-very-long-secret-key-here
ZERODHA_API_KEY=your_zerodha_key
ZERODHA_API_SECRET=your_zerodha_secret
```

### 2. Password Requirements

Implement strong password policy:
- Minimum 8 characters
- Mix of uppercase, lowercase, numbers, symbols

### 3. API Key Encryption

**IMPORTANT:** Current implementation stores API keys in plain text. In production:

```python
from cryptography.fernet import Fernet

# Generate key (do once, store securely)
key = Fernet.generate_key()
cipher = Fernet(key)

# Encrypt
encrypted = cipher.encrypt(api_key.encode())

# Decrypt
decrypted = cipher.decrypt(encrypted).decode()
```

### 4. Rate Limiting

Implement rate limiting for API endpoints:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.get("/api/orders/place")
@limiter.limit("10/minute")
async def place_order(...):
    ...
```

---

## 📊 API Endpoints Summary

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user info

### Brokers
- `POST /api/brokers/connect` - Connect broker account
- `GET /api/brokers/accounts` - Get broker accounts

### Portfolios
- `POST /api/portfolios/create` - Create portfolio
- `GET /api/portfolios` - Get all portfolios
- `GET /api/portfolios/{id}/positions` - Get portfolio positions

### Orders
- `POST /api/orders/place` - Place order (with risk checks)
- `GET /api/orders/history` - Get order history

### Risk Management
- `POST /api/risk/profile/create` - Create risk profile
- `GET /api/risk/metrics/{portfolio_id}` - Get risk metrics
- `POST /api/risk/killswitch/deactivate/{portfolio_id}` - Deactivate kill switch
- `GET /api/risk/events` - Get risk events log

### Admin (requires admin privileges)
- `GET /api/admin/users` - Get all users

### WebSocket
- `WS /ws/portfolio/{portfolio_id}` - Real-time portfolio updates

---

## 🧪 Testing

### Manual Testing with cURL

```bash
# 1. Register
TOKEN=$(curl -s -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@test.com","password":"Test123!"}' \
  | jq -r '.access_token')

# 2. Create portfolio
curl -X POST "http://localhost:8000/api/portfolios/create" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Portfolio","initial_capital":100000}'

# 3. Check risk metrics
curl -X GET "http://localhost:8000/api/risk/metrics/1" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 🐛 Troubleshooting

### Database Connection Error

```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Solution:**
1. Check PostgreSQL is running: `sudo systemctl status postgresql`
2. Verify DATABASE_URL is set: `echo $DATABASE_URL`
3. Test connection: `psql $DATABASE_URL`

### Import Errors

```
ModuleNotFoundError: No module named 'sqlalchemy'
```

**Solution:**
```bash
pip install -r requirements.txt
```

### Broker Authentication Failed

**Zerodha:**
- Request token expires in a few minutes - generate new one
- Check API key/secret are correct
- Ensure app is activated in Kite developer portal

**Upstox:**
- Authorization code expires in 5 minutes
- Check redirect URI matches exactly
- Verify API access is enabled

---

## 📈 Performance Optimization

### Database Indexing

Already implemented indexes on:
- `users.username`, `users.email`
- `trades.symbol`, `trades.created_at`
- `positions.portfolio_id`, `positions.symbol`

### Connection Pooling

Configure SQLAlchemy pool:

```python
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)
```

---

## 🚀 Next Steps

After Phase 1 is working:

1. **Phase 2: Intelligence** (Weeks 5-8)
   - Machine learning strategies
   - Quantum ML models
   - Alternative data integration

2. **Phase 3: Professional** (Weeks 9-12)
   - Mobile app
   - Advanced charting
   - Alert system

3. **Phase 4: Scale** (Weeks 13-16)
   - Cloud deployment
   - Monitoring
   - Load balancing

---

## 📞 Support

For issues or questions:
1. Check API documentation: http://localhost:8000/docs
2. Review logs in console
3. Check database with: `psql $DATABASE_URL`

---

**Phase 1 Complete! 🎉**

You now have a production-ready foundation with authentication, database, broker integration, and advanced risk management!
