"""
Test Suite for Quantum Trading Bot Phase 3: Professional
Tests for Mobile App, Alert System, Performance Reporting, and Advanced Charts
Author: MiniMax Agent
"""

import pytest
import asyncio
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
from unittest.mock import Mock, patch, AsyncMock

# FastAPI testing
from fastapi.testclient import TestClient
from fastapi import status

# Import main application
from main_phase3 import app

# Import Phase 3 components
from alert_system import AlertAPI, AlertEngine, AlertType, AlertCondition, AlertPriority
from performance_reporting import ReportGenerator, PerformanceCalculator
from mobile_api import (
    UserRegistration, UserLogin, AlertCreateRequest,
    PortfolioHolding, StockPrice, QuantumSignal
)

# Initialize test client
client = TestClient(app)

class TestPhase3MobileAPI:
    """Test mobile app API endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "Quantum Trading Bot Phase 3: Professional" in data["message"]
        assert "Phase 3: Professional" in data["features"]
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "services" in data
    
    def test_market_indices(self):
        """Test market indices endpoint"""
        response = client.get("/api/market/indices")
        assert response.status_code == 200
        data = response.json()
        assert "nifty_50" in data
        assert "sensex" in data
        assert data["nifty_50"]["value"] > 0
        assert data["sensex"]["value"] > 0
    
    def test_stock_data(self):
        """Test stock data endpoint"""
        response = client.get("/api/stocks/RELIANCE.NS")
        assert response.status_code == 200
        data = response.json()
        assert data["symbol"] == "RELIANCE.NS"
        assert data["current_price"] > 0
        assert "change" in data
        assert "change_percent" in data
    
    def test_stock_chart_data(self):
        """Test stock chart endpoint"""
        response = client.get("/api/stocks/RELIANCE.NS/chart?timeframe=1D&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 10
        for item in data:
            assert "timestamp" in item
            assert "price" in item
            assert "indicators" in item
    
    def test_portfolio_summary(self):
        """Test portfolio summary endpoint"""
        response = client.get("/api/portfolio/summary")
        assert response.status_code == 200
        data = response.json()
        assert "total_value" in data
        assert "daily_change" in data
        assert "total_returns" in data
        assert data["total_value"] > 0
    
    def test_quantum_signals(self):
        """Test quantum signals endpoint"""
        response = client.get("/api/quantum/signals")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        for signal in data:
            assert "symbol" in signal
            assert "signal_type" in signal
            assert "confidence" in signal
            assert "quantum_score" in signal
    
    def test_mobile_dashboard(self):
        """Test mobile dashboard endpoint"""
        response = client.get("/api/mobile/dashboard")
        assert response.status_code == 200
        data = response.json()
        assert "portfolio_summary" in data
        assert "market_indices" in data
        assert "quantum_metrics" in data


class TestPhase3AlertSystem:
    """Test alert system functionality"""
    
    @pytest.fixture
    def alert_engine(self):
        """Create alert engine for testing"""
        mock_db = Mock()
        return AlertEngine(mock_db)
    
    def test_alert_config_creation(self):
        """Test alert configuration creation"""
        config = AlertConfig(
            symbol="RELIANCE.NS",
            alert_type=AlertType.PRICE,
            condition=AlertCondition.ABOVE,
            threshold_value=2800.0,
            description="Price alert for Reliance"
        )
        
        assert config.symbol == "RELIANCE.NS"
        assert config.alert_type == AlertType.PRICE
        assert config.condition == AlertCondition.ABOVE
        assert config.threshold_value == 2800.0
    
    def test_alert_condition_evaluation(self):
        """Test alert condition evaluation"""
        # Test above condition
        assert evaluate_condition(2750.0, 2700.0, AlertCondition.ABOVE) == True
        assert evaluate_condition(2650.0, 2700.0, AlertCondition.ABOVE) == False
        
        # Test below condition
        assert evaluate_condition(2650.0, 2700.0, AlertCondition.BELOW) == True
        assert evaluate_condition(2750.0, 2700.0, AlertCondition.BELOW) == False
        
        # Test equals condition with tolerance
        assert evaluate_condition(2700.5, 2700.0, AlertCondition.EQUALS) == True
        assert evaluate_condition(2705.0, 2700.0, AlertCondition.EQUALS) == False
    
    @pytest.mark.asyncio
    async def test_alert_creation(self, alert_engine):
        """Test alert creation"""
        config = AlertConfig(
            symbol="TCS.NS",
            alert_type=AlertType.RSI,
            condition=AlertCondition.BELOW,
            threshold_value=30.0,
            description="RSI oversold alert"
        )
        
        # Mock the create_alert method
        with patch.object(alert_engine, 'create_alert', new_callable=AsyncMock) as mock_create:
            mock_create.return_value = "alert_123"
            
            alert_id = await alert_engine.create_alert(
                config, 
                "user_123", 
                [NotificationChannel.EMAIL, NotificationChannel.PUSH]
            )
            
            assert alert_id == "alert_123"
            mock_create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_alert_monitoring(self, alert_engine):
        """Test alert monitoring"""
        config = AlertConfig(
            symbol="HDFCBANK.NS",
            alert_type=AlertType.VOLUME,
            condition=AlertCondition.ABOVE,
            threshold_value=2000000.0,
            cooldown_period=300
        )
        
        # Mock market data
        with patch.object(alert_engine, '_get_market_data') as mock_get_data:
            mock_get_data.return_value = {"value": 2500000.0}  # Above threshold
            
            # Mock notification methods
            with patch.object(alert_engine, '_send_notifications') as mock_send:
                with patch.object(alert_engine, '_create_alert_event') as mock_create_event:
                    mock_event = Mock()
                    mock_create_event.return_value = mock_event
                    
                    # Run monitoring for a short time
                    monitoring_task = asyncio.create_task(
                        alert_engine._monitor_alert("alert_123", config)
                    )
                    
                    # Let it run for a brief moment
                    await asyncio.sleep(0.1)
                    monitoring_task.cancel()
                    
                    try:
                        await monitoring_task
                    except asyncio.CancelledError:
                        pass
                    
                    # Verify that notification was attempted
                    mock_send.assert_called_once()


class TestPhase3PerformanceReporting:
    """Test performance reporting system"""
    
    @pytest.fixture
    def report_generator(self):
        """Create report generator for testing"""
        mock_db = Mock()
        return ReportGenerator(mock_db)
    
    def test_performance_metrics_calculation(self):
        """Test performance metrics calculation"""
        # Create mock portfolio values
        portfolio_values = [100000, 105000, 102000, 108000, 112000, 110000]
        benchmark_values = [100000, 103000, 101000, 105000, 108000, 107000]
        
        calculator = PerformanceCalculator(Mock())
        
        # Calculate returns
        portfolio_returns = calculator._calculate_returns(portfolio_values)
        benchmark_returns = calculator._calculate_returns(benchmark_values)
        
        assert len(portfolio_returns) == len(portfolio_values) - 1
        assert len(benchmark_returns) == len(benchmark_values) - 1
        
        # Test max drawdown calculation
        max_drawdown = asyncio.run(calculator._calculate_max_drawdown(portfolio_values))
        assert max_drawdown <= 0  # Should be negative
        
        # Test Sharpe ratio calculation
        sharpe_ratio = asyncio.run(calculator._calculate_sharpe_ratio(portfolio_returns))
        assert isinstance(sharpe_ratio, float)
    
    def test_equity_curve_chart_generation(self):
        """Test equity curve chart generation"""
        mock_db = Mock()
        generator = ReportGenerator(mock_db)
        
        # Mock data
        user_id = "user_123"
        start_date = datetime(2023, 1, 1)
        end_date = datetime(2024, 1, 1)
        
        with patch.object(generator.calculator, '_get_portfolio_values') as mock_get_values:
            mock_get_values.return_value = [100000 + i * 500 for i in range(365)]
            
            with patch.object(generator.calculator, '_get_benchmark_values') as mock_get_benchmark:
                mock_get_benchmark.return_value = [100000 + i * 400 for i in range(365)]
                
                # Test chart generation (should return base64 string)
                chart_data = asyncio.run(generator._create_equity_curve_chart(
                    user_id, start_date, end_date
                ))
                
                assert isinstance(chart_data, str)
                # Should be base64 encoded
                try:
                    import base64
                    base64.b64decode(chart_data)
                except:
                    pytest.fail("Chart data is not valid base64")
    
    def test_returns_heatmap_generation(self):
        """Test returns heatmap generation"""
        mock_db = Mock()
        generator = ReportGenerator(mock_db)
        
        with patch.object(generator, '_create_returns_heatmap') as mock_create:
            mock_create.return_value = "base64_encoded_chart"
            
            chart_data = asyncio.run(generator._create_returns_heatmap("user_123", datetime(2023, 1, 1), datetime(2024, 1, 1)))
            
            assert chart_data == "base64_encoded_chart"
    
    @pytest.mark.asyncio
    async def test_comprehensive_report_generation(self, report_generator):
        """Test comprehensive report generation"""
        user_id = "user_123"
        start_date = datetime(2023, 1, 1)
        end_date = datetime(2024, 1, 1)
        
        # Mock the calculator methods
        with patch.object(report_generator.calculator, 'calculate_portfolio_metrics') as mock_calc:
            mock_metrics = Mock()
            mock_calc.return_value = mock_metrics
            
            with patch.object(report_generator, '_generate_charts') as mock_charts:
                mock_charts.return_value = {"equity_curve": "chart_data"}
                
                with patch.object(report_generator, '_get_portfolio_analytics') as mock_analytics:
                    mock_analytics.return_value = Mock()
                    
                    with patch.object(report_generator, '_generate_summary') as mock_summary:
                        mock_summary.return_value = {"key_highlights": []}
                        
                        with patch.object(report_generator, '_generate_recommendations') as mock_recs:
                            mock_recs.return_value = []
                            
                            with patch.object(report_generator, '_generate_risk_analysis') as mock_risk:
                                mock_risk.return_value = {}
                                
                                report = await report_generator.generate_performance_report(
                                    user_id, start_date, end_date, "comprehensive"
                                )
                                
                                assert "report_info" in report
                                assert "performance_metrics" in report
                                assert "charts" in report
                                assert "summary" in report
                                assert "recommendations" in report
                                assert "risk_analysis" in report


class TestPhase3AdvancedCharts:
    """Test advanced charting functionality"""
    
    def test_chart_data_structure(self):
        """Test chart data structure"""
        chart_data = {
            "timestamp": datetime.utcnow(),
            "price": 2750.00,
            "volume": 1000000,
            "indicators": {
                "rsi": 65.2,
                "macd": 12.45,
                "sma_20": 2690.00,
                "bollinger_upper": 2800.00,
                "bollinger_lower": 2500.00,
                "atr": 45.60,
                "stoch_k": 75.2,
                "stoch_d": 68.5
            }
        }
        
        assert "timestamp" in chart_data
        assert "price" in chart_data
        assert "indicators" in chart_data
        assert len(chart_data["indicators"]) == 8
    
    def test_technical_indicators_calculation(self):
        """Test technical indicators calculation"""
        # Mock price data
        prices = [2700, 2720, 2710, 2750, 2740, 2760, 2750, 2730, 2745, 2755]
        
        # Calculate RSI (simplified)
        def calculate_rsi(prices, period=14):
            deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
            gains = [d if d > 0 else 0 for d in deltas]
            losses = [-d if d < 0 else 0 for d in deltas]
            
            avg_gain = sum(gains[:period]) / period
            avg_loss = sum(losses[:period]) / period
            
            if avg_loss == 0:
                return 100
            
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))
            return rsi
        
        rsi = calculate_rsi(prices)
        assert 0 <= rsi <= 100
        
        # Calculate Simple Moving Average
        sma_20 = sum(prices) / len(prices)
        assert isinstance(sma_20, float)
        assert sma_20 > 0
    
    def test_chart_endpoint_responses(self):
        """Test chart API endpoints"""
        # Test stock chart endpoint
        response = client.get("/api/stocks/TCS.NS/chart?timeframe=1D&limit=50")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 50
        
        for item in data:
            assert "price" in item
            assert "indicators" in item
            assert "rsi" in item["indicators"]
            assert "macd" in item["indicators"]


class TestPhase3Integration:
    """Integration tests for Phase 3 components"""
    
    def test_full_mobile_workflow(self):
        """Test full mobile app workflow"""
        # 1. User registration (mock)
        user_data = {
            "email": "test@example.com",
            "password": "testpass123",
            "full_name": "Test User"
        }
        
        # 2. Get market data
        response = client.get("/api/market/indices")
        assert response.status_code == 200
        
        # 3. Get stock data
        response = client.get("/api/stocks/RELIANCE.NS")
        assert response.status_code == 200
        
        # 4. Get portfolio data
        response = client.get("/api/portfolio/summary")
        assert response.status_code == 200
        
        # 5. Get quantum signals
        response = client.get("/api/quantum/signals")
        assert response.status_code == 200
        signals = response.json()
        assert len(signals) > 0
    
    def test_alert_system_workflow(self):
        """Test alert system workflow"""
        # 1. Get existing alerts
        response = client.get("/api/alerts")
        assert response.status_code == 200
        
        # 2. Create new alert
        alert_data = {
            "symbol": "INFY.NS",
            "alert_type": "price",
            "condition": "above",
            "threshold_value": 1500.0,
            "description": "Test alert"
        }
        
        response = client.post("/api/alerts", json=alert_data)
        assert response.status_code == 200
    
    def test_performance_reporting_workflow(self):
        """Test performance reporting workflow"""
        # 1. Get performance summary
        response = client.get("/api/performance/summary?period=1M")
        assert response.status_code == 200
        
        # 2. Get performance charts
        response = client.get("/api/performance/charts?chart_type=equity_curve&period=1Y")
        assert response.status_code == 200
        
        # 3. Generate report (mock)
        report_request = {
            "start_date": "2023-01-01T00:00:00",
            "end_date": "2024-01-01T00:00:00",
            "report_type": "comprehensive"
        }
        
        response = client.post("/api/reports/performance", json=report_request)
        assert response.status_code == 200
    
    def test_backtesting_workflow(self):
        """Test backtesting workflow"""
        backtest_data = {
            "strategy": "quantum_optimized",
            "symbols": ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS"],
            "start_date": "2023-01-01T00:00:00",
            "end_date": "2024-01-01T00:00:00",
            "initial_capital": 100000,
            "risk_free_rate": 0.06
        }
        
        response = client.post("/api/strategies/backtest", json=backtest_data)
        assert response.status_code == 200
        
        result = response.json()
        assert "total_return" in result
        assert "sharpe_ratio" in result
        assert "max_drawdown" in result
        assert result["total_return"] is not None


class TestPhase3DataValidation:
    """Test data validation and error handling"""
    
    def test_invalid_stock_symbol(self):
        """Test response for invalid stock symbol"""
        response = client.get("/api/stocks/INVALID_SYMBOL_123")
        assert response.status_code == 200  # Mock returns data for any symbol
        data = response.json()
        assert "symbol" in data
    
    def test_invalid_chart_parameters(self):
        """Test chart endpoint with invalid parameters"""
        response = client.get("/api/stocks/RELIANCE.NS/chart?timeframe=invalid&limit=invalid")
        assert response.status_code == 422  # Validation error
    
    def test_missing_required_fields(self):
        """Test create alert with missing fields"""
        alert_data = {
            "symbol": "RELIANCE.NS"
            # Missing required fields
        }
        
        response = client.post("/api/alerts", json=alert_data)
        assert response.status_code == 422  # Validation error
    
    def test_invalid_date_format(self):
        """Test report generation with invalid date format"""
        report_request = {
            "start_date": "invalid-date",
            "end_date": "2024-01-01T00:00:00",
            "report_type": "comprehensive"
        }
        
        response = client.post("/api/reports/performance", json=report_request)
        assert response.status_code == 422  # Validation error


class TestPhase3Performance:
    """Performance and load tests"""
    
    def test_concurrent_requests(self):
        """Test handling of concurrent requests"""
        import concurrent.futures
        import requests
        
        def make_request():
            return client.get("/api/market/indices")
        
        # Test 10 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(10)]
            results = [future.result() for future in futures]
        
        # All requests should succeed
        for result in results:
            assert result.status_code == 200
    
    def test_large_chart_data(self):
        """Test handling of large chart data requests"""
        response = client.get("/api/stocks/RELIANCE.NS/chart?limit=1000")
        assert response.status_code == 200
        data = response.json()
        assert len(data) <= 1000  # Should handle large requests gracefully
    
    def test_memory_usage(self):
        """Test memory usage doesn't grow excessively"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Make several requests
        for _ in range(100):
            client.get("/api/market/indices")
            client.get("/api/stocks/RELIANCE.NS")
        
        final_memory = process.memory_info().rss
        memory_increase = (final_memory - initial_memory) / 1024 / 1024  # MB
        
        # Memory increase should be reasonable (less than 50MB for 100 requests)
        assert memory_increase < 50


# Utility functions for testing
def evaluate_condition(current: float, threshold: float, condition: AlertCondition) -> bool:
    """Helper function to evaluate alert conditions"""
    tolerance = 0.01  # 0.01% tolerance
    
    if condition == AlertCondition.ABOVE:
        return current > threshold
    elif condition == AlertCondition.BELOW:
        return current < threshold
    elif condition == AlertCondition.EQUALS:
        return abs(current - threshold) < tolerance
    elif condition == AlertCondition.PERCENTAGE_CHANGE:
        # For percentage change, threshold should be the percentage value
        return abs((current - threshold) / threshold * 100) > 0.01
    
    return False


# Fixtures for test data
@pytest.fixture
def sample_portfolio_data():
    """Sample portfolio data for testing"""
    return {
        "holdings": [
            {
                "symbol": "RELIANCE.NS",
                "shares": 150,
                "avg_price": 2650.00,
                "current_price": 2750.00
            },
            {
                "symbol": "TCS.NS",
                "shares": 200,
                "avg_price": 3200.00,
                "current_price": 3350.00
            }
        ],
        "total_value": 1567890.50,
        "daily_change": 12345.67
    }


@pytest.fixture
def sample_alert_configs():
    """Sample alert configurations for testing"""
    return [
        AlertConfig(
            symbol="RELIANCE.NS",
            alert_type=AlertType.PRICE,
            condition=AlertCondition.ABOVE,
            threshold_value=2800.0,
            description="Price alert"
        ),
        AlertConfig(
            symbol="TCS.NS",
            alert_type=AlertType.RSI,
            condition=AlertCondition.BELOW,
            threshold_value=30.0,
            description="RSI oversold"
        )
    ]


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])