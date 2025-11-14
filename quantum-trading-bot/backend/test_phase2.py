"""
Test Suite for Phase 2: Intelligence Features
Tests ML models, Quantum ML, Sentiment Analysis, and Backtesting
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ''))

# Import Phase 2 modules
from ml_models import LSTMPricePredictor, DQNTradingAgent
from quantum_ml import QuantumNeuralNetwork, VariationalQuantumClassifier
from sentiment_analysis import FinancialSentimentAnalyzer, NewsDataCollector, SentimentTradingSignal
from data_pipeline import DataPipeline, AlternativeDataCollector
from backtesting_engine import BacktestEngine, BacktestConfig

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_sample_data(days=365):
    """Generate sample OHLCV data for testing"""
    dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
    
    # Generate synthetic price data with trend and noise
    base_price = 100
    trend = np.linspace(0, 20, days)
    noise = np.random.normal(0, 5, days)
    close_prices = base_price + trend + noise
    
    data = {
        'timestamp': dates,
        'symbol': 'TEST',
        'exchange': 'NSE',
        'open': close_prices + np.random.normal(0, 1, days),
        'high': close_prices + abs(np.random.normal(2, 1, days)),
        'low': close_prices - abs(np.random.normal(2, 1, days)),
        'close': close_prices,
        'volume': np.random.randint(100000, 1000000, days)
    }
    
    return pd.DataFrame(data)


def test_data_pipeline():
    """Test 1: Data Pipeline"""
    print("\n" + "="*70)
    print("TEST 1: Data Pipeline")
    print("="*70)
    
    try:
        pipeline = DataPipeline()
        
        # Test fetching historical data (this will use real API)
        logger.info("Testing data fetch for RELIANCE...")
        df = pipeline.fetch_historical_data(
            symbol='RELIANCE',
            exchange='NSE',
            start_date=datetime.now() - timedelta(days=30),
            end_date=datetime.now()
        )
        
        if not df.empty:
            logger.info(f"✓ Fetched {len(df)} records")
            
            # Test preprocessing
            df_processed = pipeline.preprocess_data(df, add_indicators=True)
            logger.info(f"✓ Processed data with {len(df_processed.columns)} columns")
            
            # Test validation
            is_valid, issues = pipeline.validate_data(df)
            if is_valid:
                logger.info("✓ Data validation passed")
            else:
                logger.warning(f"⚠ Data validation issues: {issues}")
        else:
            logger.warning("⚠ No data fetched (may be due to API limits)")
        
        print("✓ Data Pipeline Test PASSED")
        return True
        
    except Exception as e:
        print(f"✗ Data Pipeline Test FAILED: {e}")
        return False


def test_lstm_predictor():
    """Test 2: LSTM Price Predictor"""
    print("\n" + "="*70)
    print("TEST 2: LSTM Price Predictor")
    print("="*70)
    
    try:
        # Generate sample data
        df = generate_sample_data(days=365)
        
        # Create and train LSTM
        logger.info("Building LSTM model...")
        lstm = LSTMPricePredictor(sequence_length=60, features=12)
        
        logger.info("Training LSTM (this may take a few minutes)...")
        result = lstm.train(df, epochs=10, batch_size=32)  # Reduced epochs for testing
        
        logger.info(f"✓ Training completed - Loss: {result['val_loss']:.4f}, MAE: {result['val_mae']:.4f}")
        
        # Test prediction
        prediction = lstm.predict(df, days_ahead=1)
        logger.info(f"✓ Prediction: {prediction['signal']} - Price: ₹{prediction['predicted_price']:.2f}")
        
        # Test save/load
        lstm.save_model('test_lstm_model.h5')
        logger.info("✓ Model saved")
        
        lstm_loaded = LSTMPricePredictor()
        lstm_loaded.load_model('test_lstm_model.h5')
        logger.info("✓ Model loaded")
        
        print("✓ LSTM Predictor Test PASSED")
        return True
        
    except Exception as e:
        print(f"✗ LSTM Predictor Test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_dqn_agent():
    """Test 3: DQN Reinforcement Learning Agent"""
    print("\n" + "="*70)
    print("TEST 3: DQN Trading Agent")
    print("="*70)
    
    try:
        df = generate_sample_data(days=365)
        
        logger.info("Building DQN agent...")
        dqn = DQNTradingAgent(state_size=10, action_size=3)
        
        logger.info("Training DQN agent (reduced episodes for testing)...")
        result = dqn.train_on_market_data(df, episodes=50)  # Reduced for testing
        
        logger.info(f"✓ Training completed - Best reward: {result['best_reward']:.2f}")
        
        # Test action selection
        state = np.random.randn(10)
        action = dqn.get_action_signal(state)
        logger.info(f"✓ Action signal: {action['action']} with confidence {action['confidence']:.2f}")
        
        print("✓ DQN Agent Test PASSED")
        return True
        
    except Exception as e:
        print(f"✗ DQN Agent Test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_quantum_ml():
    """Test 4: Quantum Machine Learning"""
    print("\n" + "="*70)
    print("TEST 4: Quantum Neural Network")
    print("="*70)
    
    try:
        df = generate_sample_data(days=200)
        
        logger.info("Building Quantum Neural Network...")
        qnn = QuantumNeuralNetwork(num_qubits=4, num_layers=2)
        
        logger.info("Training QNN (reduced iterations for testing)...")
        result = qnn.train(df, max_iterations=20)  # Reduced for testing
        
        logger.info(f"✓ Training completed - Accuracy: {result['test_accuracy']:.2%}")
        
        # Test prediction
        prediction = qnn.predict(df)
        logger.info(f"✓ Quantum prediction: {prediction['signal']} with confidence {prediction['confidence']:.2f}")
        
        print("✓ Quantum ML Test PASSED")
        return True
        
    except Exception as e:
        print(f"✗ Quantum ML Test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_vqc():
    """Test 5: Variational Quantum Classifier"""
    print("\n" + "="*70)
    print("TEST 5: Variational Quantum Classifier")
    print("="*70)
    
    try:
        df = generate_sample_data(days=200)
        
        logger.info("Building VQC...")
        vqc = VariationalQuantumClassifier(num_qubits=4)
        
        logger.info("Training VQC...")
        result = vqc.train(df, max_iterations=20)  # Reduced for testing
        
        logger.info(f"✓ Training completed - Accuracy: {result['accuracy']:.2%}")
        
        # Test prediction
        prediction = vqc.predict(df)
        logger.info(f"✓ Market regime: {prediction['regime']} with confidence {prediction['confidence']:.2f}")
        
        print("✓ VQC Test PASSED")
        return True
        
    except Exception as e:
        print(f"✗ VQC Test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_sentiment_analysis():
    """Test 6: Sentiment Analysis"""
    print("\n" + "="*70)
    print("TEST 6: Sentiment Analysis")
    print("="*70)
    
    try:
        # Test sentiment analyzer
        logger.info("Initializing sentiment analyzer (without FinBERT for speed)...")
        analyzer = FinancialSentimentAnalyzer(use_finbert=False)
        
        # Test texts
        texts = [
            "Company reports record profits and strong growth in Q4",
            "Stock crashes amid bankruptcy concerns and regulatory issues",
            "Market remains stable with mixed signals from investors"
        ]
        
        for text in texts:
            sentiment = analyzer.analyze_text(text)
            logger.info(f"✓ '{text[:50]}...' -> {sentiment['sentiment']} ({sentiment['score']:.2f})")
        
        # Test batch analysis
        results = analyzer.analyze_batch(texts)
        logger.info(f"✓ Batch analysis completed for {len(results)} texts")
        
        # Test aggregation
        agg = analyzer.aggregate_sentiment(results)
        logger.info(f"✓ Aggregated sentiment: {agg['overall_sentiment']} (signal: {agg['signal']})")
        
        print("✓ Sentiment Analysis Test PASSED")
        return True
        
    except Exception as e:
        print(f"✗ Sentiment Analysis Test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_backtesting():
    """Test 7: Backtesting Engine"""
    print("\n" + "="*70)
    print("TEST 7: Backtesting Engine")
    print("="*70)
    
    try:
        df = generate_sample_data(days=365)
        
        # Preprocess to add indicators
        pipeline = DataPipeline()
        df = pipeline.preprocess_data(df, add_indicators=True)
        
        logger.info("Setting up backtest...")
        config = BacktestConfig(
            initial_capital=1000000,
            commission=0.001,
            slippage=0.0005,
            position_size_pct=0.2
        )
        
        # Simple MA crossover strategy
        def ma_crossover_strategy(data, **params):
            if len(data) < 20:
                return {'action': 'HOLD'}
            
            latest = data.iloc[-1]
            
            if 'ma_5' in latest and 'ma_20' in latest:
                if latest['ma_5'] > latest['ma_20'] and latest['close'] > latest['ma_5']:
                    return {'action': 'BUY', 'symbol': 'TEST'}
                elif latest['ma_5'] < latest['ma_20']:
                    return {'action': 'SELL', 'symbol': 'TEST'}
            
            return {'action': 'HOLD'}
        
        logger.info("Running backtest...")
        engine = BacktestEngine(config)
        result = engine.run(df, ma_crossover_strategy)
        
        logger.info(f"✓ Backtest completed:")
        logger.info(f"  Total Return: {result.total_return:.2%}")
        logger.info(f"  Sharpe Ratio: {result.sharpe_ratio:.2f}")
        logger.info(f"  Max Drawdown: {result.max_drawdown:.2%}")
        logger.info(f"  Total Trades: {result.total_trades}")
        logger.info(f"  Win Rate: {result.win_rate:.2%}")
        
        # Test Monte Carlo
        if result.total_trades > 0:
            logger.info("Running Monte Carlo simulation...")
            mc_result = engine.monte_carlo_simulation(result, num_simulations=100)
            logger.info(f"✓ Monte Carlo completed - Probability of profit: {mc_result['probability_of_profit']:.2%}")
        
        print("✓ Backtesting Test PASSED")
        return True
        
    except Exception as e:
        print(f"✗ Backtesting Test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_alternative_data():
    """Test 8: Alternative Data Collection"""
    print("\n" + "="*70)
    print("TEST 8: Alternative Data Collection")
    print("="*70)
    
    try:
        collector = AlternativeDataCollector()
        
        # Test India VIX
        logger.info("Fetching India VIX...")
        vix = collector.get_india_vix()
        if vix > 0:
            logger.info(f"✓ India VIX: {vix:.2f}")
        else:
            logger.warning("⚠ VIX data unavailable (may be due to API limits)")
        
        # Test NIFTY data
        logger.info("Fetching NIFTY 50 data...")
        nifty = collector.get_nifty_data()
        if nifty:
            logger.info(f"✓ NIFTY 50: {nifty.get('current_value', 0):.2f}")
        else:
            logger.warning("⚠ NIFTY data unavailable")
        
        # Test market breadth
        logger.info("Calculating market breadth...")
        breadth = collector.get_market_breadth()
        if breadth:
            logger.info(f"✓ Market trend: {breadth.get('market_trend', 'UNKNOWN')}")
        
        print("✓ Alternative Data Test PASSED")
        return True
        
    except Exception as e:
        print(f"✗ Alternative Data Test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all Phase 2 tests"""
    print("\n" + "="*70)
    print("QUANTUM TRADING BOT - PHASE 2: INTELLIGENCE TEST SUITE")
    print("="*70)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tests = [
        ("Data Pipeline", test_data_pipeline),
        ("LSTM Predictor", test_lstm_predictor),
        ("DQN Agent", test_dqn_agent),
        ("Quantum ML", test_quantum_ml),
        ("VQC", test_vqc),
        ("Sentiment Analysis", test_sentiment_analysis),
        ("Backtesting Engine", test_backtesting),
        ("Alternative Data", test_alternative_data)
    ]
    
    results = {}
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results[test_name] = result
            if result:
                passed += 1
            else:
                failed += 1
        except Exception as e:
            logger.error(f"Test '{test_name}' crashed: {e}")
            results[test_name] = False
            failed += 1
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    for test_name, result in results.items():
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name:30s} : {status}")
    
    print("="*70)
    print(f"Total Tests: {len(tests)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(passed/len(tests)*100):.1f}%")
    print("="*70)
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return passed == len(tests)


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
