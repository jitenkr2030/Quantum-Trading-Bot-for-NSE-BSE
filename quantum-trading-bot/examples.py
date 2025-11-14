"""
Quantum Trading Bot - Example Usage Scripts
Demonstrates how to use the quantum trading engine
Author: MiniMax Agent
"""

import asyncio
import sys
sys.path.append('/workspace/quantum-trading-bot/backend')

from quantum_engine import QuantumPortfolioOptimizer, QuantumRiskAnalyzer, QuantumMonteCarloSimulator
from strategy_engine import BacktestEngine, QuantumStrategyGenerator


async def example_portfolio_optimization():
    """
    Example 1: Quantum Portfolio Optimization
    """
    print("\n" + "="*60)
    print("EXAMPLE 1: Quantum Portfolio Optimization")
    print("="*60 + "\n")
    
    # Indian stocks to optimize
    symbols = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS"]
    
    optimizer = QuantumPortfolioOptimizer()
    
    print(f"Optimizing portfolio for: {', '.join(symbols)}")
    print("Using QAOA quantum algorithm...")
    print("This may take a moment...\n")
    
    result = await optimizer.optimize(
        symbols=symbols,
        risk_factor=0.5,
        budget=3,
        capital=100000.0,
        use_quantum=True  # Use quantum QAOA
    )
    
    if result['success']:
        print(f"✓ Optimization Method: {result['optimization_method']}")
        print(f"✓ Selected Stocks: {', '.join(result['selected_stocks'])}")
        print(f"\nPortfolio Metrics:")
        print(f"  Expected Return:  {result['metrics']['expected_return']:.2f}%")
        print(f"  Volatility:       {result['metrics']['volatility']:.2f}%")
        print(f"  Sharpe Ratio:     {result['metrics']['sharpe_ratio']:.2f}")
        
        print(f"\nStock Allocations (Total: ₹{100000:,.2f}):")
        for stock, data in result['allocations'].items():
            print(f"  {stock:15s} - {data['percentage']:.1f}% (₹{data['allocation']:,.2f})")
    
    return result


async def example_risk_analysis():
    """
    Example 2: Quantum Risk Analysis
    """
    print("\n" + "="*60)
    print("EXAMPLE 2: Quantum Risk Analysis")
    print("="*60 + "\n")
    
    symbols = ["TCS.NS", "INFY.NS", "WIPRO.NS"]
    
    analyzer = QuantumRiskAnalyzer()
    
    print(f"Analyzing risk for: {', '.join(symbols)}")
    print("Computing VaR, CVaR, and Quantum Risk Score...\n")
    
    result = await analyzer.analyze_risk(symbols, confidence_level=0.95, horizon_days=10)
    
    if result['success']:
        print(f"Risk Analysis Results (95% confidence, 10-day horizon):\n")
        print(f"Portfolio Metrics:")
        print(f"  Value at Risk (VaR):     {result['portfolio']['var']:.2f}%")
        print(f"  Conditional VaR (CVaR):  {result['portfolio']['cvar']:.2f}%")
        print(f"  Quantum Risk Score:      {result['portfolio']['quantum_risk_score']:.1f}/100")
        print(f"  Volatility:              {result['portfolio']['volatility']:.2f}%")
        print(f"  Risk Level:              {result['interpretation']}")
        
        print(f"\nIndividual Stock VaR:")
        for symbol, var in result['individual_stocks']['var'].items():
            print(f"  {symbol:15s} - {var:.2f}%")
    
    return result


async def example_monte_carlo_simulation():
    """
    Example 3: Quantum Monte Carlo Price Simulation
    """
    print("\n" + "="*60)
    print("EXAMPLE 3: Quantum Monte Carlo Simulation")
    print("="*60 + "\n")
    
    symbol = "RELIANCE.NS"
    
    simulator = QuantumMonteCarloSimulator()
    
    print(f"Simulating price paths for: {symbol}")
    print("Running 1000 quantum-enhanced simulations...\n")
    
    result = await simulator.simulate_price_paths(
        symbol=symbol,
        days=30,
        num_simulations=1000
    )
    
    if result['success']:
        print(f"Simulation Results (30 days, 1000 paths):\n")
        print(f"Current Price: ₹{result['current_price']:.2f}")
        print(f"\nExpected Price (30 days):")
        print(f"  Mean:    ₹{result['expected_price']['mean']:.2f}")
        print(f"  Std Dev: ₹{result['expected_price']['std']:.2f}")
        print(f"  Min:     ₹{result['expected_price']['min']:.2f}")
        print(f"  Max:     ₹{result['expected_price']['max']:.2f}")
        
        print(f"\nConfidence Intervals (Day 30):")
        ci = result['confidence_intervals'][30]
        print(f"  5th percentile:   ₹{ci['p5']:.2f}")
        print(f"  25th percentile:  ₹{ci['p25']:.2f}")
        print(f"  50th percentile:  ₹{ci['p50']:.2f}")
        print(f"  75th percentile:  ₹{ci['p75']:.2f}")
        print(f"  95th percentile:  ₹{ci['p95']:.2f}")
    
    return result


async def example_backtesting():
    """
    Example 4: Strategy Backtesting
    """
    print("\n" + "="*60)
    print("EXAMPLE 4: Momentum Strategy Backtesting")
    print("="*60 + "\n")
    
    symbols = ["TCS.NS", "INFY.NS", "HDFCBANK.NS"]
    
    engine = BacktestEngine()
    
    print(f"Backtesting momentum strategy")
    print(f"Stocks: {', '.join(symbols)}")
    print(f"Initial Capital: ₹1,00,000")
    print("Running backtest (this may take a minute)...\n")
    
    result = await engine.run_backtest(
        strategy="momentum",
        symbols=symbols,
        start_date="2023-01-01",
        end_date="2024-11-14",
        initial_capital=100000.0
    )
    
    if result['success']:
        print(f"Backtest Results:\n")
        print(f"Strategy:        {result['strategy']}")
        print(f"Initial Capital: ₹{result['initial_capital']:,.2f}")
        print(f"Final Capital:   ₹{result['final_capital']:,.2f}")
        print(f"Total Return:    {result['total_return']:.2f}%")
        print(f"Total Trades:    {result['total_trades']}")
        print(f"Winning Trades:  {result['winning_trades']}")
        print(f"Losing Trades:   {result['losing_trades']}")
        
        if 'metrics' in result:
            print(f"\nRisk Metrics:")
            print(f"  Sharpe Ratio:   {result['metrics'].get('sharpe_ratio', 'N/A')}")
            print(f"  Max Drawdown:   {result['metrics'].get('max_drawdown', 'N/A')}%")
        
        if result.get('trades'):
            print(f"\nRecent Trades (last 5):")
            for trade in result['trades'][-5:]:
                action = trade['action']
                color = '\033[92m' if action == 'BUY' else '\033[91m'
                reset = '\033[0m'
                print(f"  {color}{action:4s}{reset} {trade['symbol']:15s} @ ₹{trade['price']:.2f} x {trade['shares']} shares")
    
    return result


async def example_strategy_generation():
    """
    Example 5: Quantum Strategy Generation
    """
    print("\n" + "="*60)
    print("EXAMPLE 5: Quantum Strategy Generation")
    print("="*60 + "\n")
    
    symbols = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS"]
    
    generator = QuantumStrategyGenerator()
    
    print("Generating quantum-optimized strategy...")
    print(f"Universe: {', '.join(symbols)}\n")
    
    strategy = await generator.generate(
        strategy_type="quantum_optimized",
        symbols=symbols,
        parameters={"risk_tolerance": "moderate"}
    )
    
    if strategy['success']:
        print(f"Generated Strategy:\n")
        print(f"Type:        {strategy['strategy_type']}")
        print(f"Algorithm:   {strategy['quantum_algorithm']}")
        print(f"Description: {strategy['description']}")
        
        print(f"\nQuantum Weights:")
        for idx, weight in strategy['quantum_weights'].items():
            symbol = symbols[idx] if idx < len(symbols) else f"Asset {idx}"
            print(f"  {symbol:15s} - {weight*100:.2f}%")
        
        print(f"\nRebalancing:")
        print(f"  Frequency: {strategy['rebalancing']['frequency']}")
        print(f"  Method:    {strategy['rebalancing']['method']}")
    
    return strategy


async def run_all_examples():
    """
    Run all example demonstrations
    """
    print("\n" + "="*70)
    print(" " * 10 + "QUANTUM TRADING BOT - DEMO EXAMPLES")
    print(" " * 15 + "NSE/BSE Quantum Trading System")
    print("="*70)
    
    examples = [
        example_portfolio_optimization,
        example_risk_analysis,
        example_monte_carlo_simulation,
        example_backtesting,
        example_strategy_generation
    ]
    
    for example_func in examples:
        try:
            await example_func()
            await asyncio.sleep(1)  # Pause between examples
        except Exception as e:
            print(f"\n⚠ Error in {example_func.__name__}: {str(e)}")
    
    print("\n" + "="*70)
    print(" " * 20 + "ALL EXAMPLES COMPLETED!")
    print("="*70 + "\n")


if __name__ == "__main__":
    # Run examples
    print("Initializing Quantum Trading Bot examples...")
    print("Note: First run may take longer as data is fetched from yfinance\n")
    
    asyncio.run(run_all_examples())
