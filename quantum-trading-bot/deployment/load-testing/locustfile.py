# Quantum Trading Bot - Locust Load Testing
# Phase 4: Scale - Performance Testing

import json
import random
from datetime import datetime, timedelta
from locust import HttpUser, task, between

class QuantumTradingBotUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        """Authenticate and get JWT token"""
        self.login()
    
    def login(self):
        """Login to get authentication token"""
        credentials = {
            "username": "test_user",
            "password": "test_password"
        }
        response = self.client.post("/api/v1/auth/login", json=credentials)
        if response.status_code == 200:
            data = response.json()
            self.token = data.get("access_token")
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            print(f"Login failed: {response.status_code}")
            self.headers = {}
    
    @task(3)
    def dashboard_endpoint(self):
        """Test dashboard endpoint"""
        with self.client.get("/api/v1/mobile/dashboard", headers=self.headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(2)
    def market_data_endpoint(self):
        """Test market data endpoint"""
        symbols = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK"]
        symbol = random.choice(symbols)
        
        with self.client.get(f"/api/v1/market/data/{symbol}", headers=self.headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(2)
    def portfolio_endpoint(self):
        """Test portfolio endpoint"""
        with self.client.get("/api/v1/portfolio", headers=self.headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(2)
    def backtest_endpoint(self):
        """Test backtesting endpoint"""
        backtest_data = {
            "strategy": "momentum",
            "symbol": "RELIANCE",
            "start_date": "2024-01-01",
            "end_date": "2024-11-01",
            "initial_capital": 1000000
        }
        
        with self.client.post("/api/v1/backtest", json=backtest_data, headers=self.headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(1)
    def quantum_signals_endpoint(self):
        """Test quantum signals endpoint"""
        symbol = random.choice(["RELIANCE", "TCS", "INFY"])
        
        with self.client.get(f"/api/v1/quantum/signals/{symbol}", headers=self.headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(1)
    def sentiment_analysis_endpoint(self):
        """Test sentiment analysis endpoint"""
        with self.client.get("/api/v1/sentiment/analysis/RELIANCE", headers=self.headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(1)
    def alerts_endpoint(self):
        """Test alerts endpoint"""
        with self.client.get("/api/v1/alerts", headers=self.headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(1)
    def create_alert(self):
        """Test creating an alert"""
        alert_data = {
            "symbol": "RELIANCE",
            "condition": "price_above",
            "value": 2500,
            "alert_type": "PRICE",
            "priority": "MEDIUM"
        }
        
        with self.client.post("/api/v1/alerts", json=alert_data, headers=self.headers, catch_response=True) as response:
            if response.status_code == 201:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(1)
    def performance_report_endpoint(self):
        """Test performance report endpoint"""
        report_params = {
            "start_date": "2024-01-01",
            "end_date": "2024-11-01",
            "report_type": "executive"
        }
        
        with self.client.post("/api/v1/reports/generate", json=report_params, headers=self.headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(1)
    def trading_signals_endpoint(self):
        """Test trading signals endpoint"""
        symbol = random.choice(["RELIANCE", "TCS", "INFY"])
        
        with self.client.get(f"/api/v1/signals/{symbol}", headers=self.headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(1)
    def risk_metrics_endpoint(self):
        """Test risk metrics endpoint"""
        with self.client.get("/api/v1/risk/metrics", headers=self.headers, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status code: {response.status_code}")

class APIStressedUser(HttpUser):
    """Heavy load testing user for API stress testing"""
    wait_time = between(0.1, 0.5)
    
    def on_start(self):
        self.login()
    
    def login(self):
        credentials = {
            "username": "stress_test_user",
            "password": "stress_test_password"
        }
        response = self.client.post("/api/v1/auth/login", json=credentials)
        if response.status_code == 200:
            data = response.json()
            self.token = data.get("access_token")
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            self.headers = {}
    
    @task(5)
    def rapid_dashboard_calls(self):
        """Rapid dashboard calls for stress testing"""
        with self.client.get("/api/v1/mobile/dashboard", headers=self.headers) as response:
            pass
    
    @task(3)
    def rapid_market_data_calls(self):
        """Rapid market data calls for stress testing"""
        symbols = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK", "WIPRO", "WELSPUN", "TECHM"]
        symbol = random.choice(symbols)
        
        with self.client.get(f"/api/v1/market/data/{symbol}", headers=self.headers) as response:
            pass
    
    @task(2)
    def rapid_portfolio_calls(self):
        """Rapid portfolio calls for stress testing"""
        with self.client.get("/api/v1/portfolio", headers=self.headers) as response:
            pass

class WebSocketUser(HttpUser):
    """WebSocket load testing user"""
    wait_time = between(1, 2)
    
    def on_start(self):
        self.login()
        
    def login(self):
        credentials = {
            "username": "websocket_user",
            "password": "websocket_password"
        }
        response = self.client.post("/api/v1/auth/login", json=credentials)
        if response.status_code == 200:
            data = response.json()
            self.token = data.get("access_token")
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            self.headers = {}
    
    @task(1)
    def websocket_market_data(self):
        """Test WebSocket connection for market data"""
        with self.client.get("/ws/market-data", headers=self.headers, stream=True) as response:
            # Just establish the connection
            pass

class TradingVolumeUser(HttpUser):
    """User simulating high trading volume"""
    wait_time = between(0.5, 1)
    
    def on_start(self):
        self.login()
    
    def login(self):
        credentials = {
            "username": "trading_volume_user",
            "password": "trading_volume_password"
        }
        response = self.client.post("/api/v1/auth/login", json=credentials)
        if response.status_code == 200:
            data = response.json()
            self.token = data.get("access_token")
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            self.headers = {}
    
    @task(3)
    def place_order(self):
        """Simulate placing orders"""
        order_data = {
            "symbol": "RELIANCE",
            "quantity": random.randint(10, 1000),
            "order_type": "MARKET",
            "side": random.choice(["BUY", "SELL"])
        }
        
        with self.client.post("/api/v1/trading/orders", json=order_data, headers=self.headers) as response:
            pass
    
    @task(2)
    def get_positions(self):
        """Get trading positions"""
        with self.client.get("/api/v1/trading/positions", headers=self.headers) as response:
            pass
    
    @task(1)
    def get_order_book(self):
        """Get order book"""
        symbol = random.choice(["RELIANCE", "TCS", "INFY"])
        with self.client.get(f"/api/v1/trading/orderbook/{symbol}", headers=self.headers) as response:
            pass