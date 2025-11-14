"""
Advanced Backtesting Engine for Trading Strategies
Supports walk-forward analysis, Monte Carlo simulation, and detailed performance metrics
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Optional, Callable, Tuple
import logging
from datetime import datetime, timedelta
from dataclasses import dataclass, field
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class BacktestConfig:
    """Configuration for backtest"""
    initial_capital: float = 1000000.0  # 10 lakhs
    commission: float = 0.001  # 0.1%
    slippage: float = 0.0005  # 0.05%
    position_size_pct: float = 0.1  # 10% of capital per trade
    max_positions: int = 5  # Maximum concurrent positions
    stop_loss_pct: float = 0.05  # 5% stop loss
    take_profit_pct: float = 0.10  # 10% take profit
    risk_per_trade: float = 0.02  # 2% risk per trade
    margin_required: float = 0.2  # 20% margin
    enable_shorting: bool = False
    

@dataclass
class Trade:
    """Individual trade record"""
    entry_date: datetime
    exit_date: Optional[datetime] = None
    symbol: str = ""
    direction: str = "LONG"  # LONG or SHORT
    entry_price: float = 0.0
    exit_price: float = 0.0
    quantity: int = 0
    pnl: float = 0.0
    pnl_pct: float = 0.0
    commission: float = 0.0
    status: str = "OPEN"  # OPEN, CLOSED, STOPPED
    exit_reason: str = ""  # signal, stop_loss, take_profit, time_exit
    

@dataclass
class BacktestResult:
    """Backtest results and performance metrics"""
    config: BacktestConfig
    trades: List[Trade] = field(default_factory=list)
    equity_curve: pd.DataFrame = field(default_factory=pd.DataFrame)
    
    # Performance metrics
    total_return: float = 0.0
    annualized_return: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    max_drawdown: float = 0.0
    max_drawdown_duration: int = 0
    calmar_ratio: float = 0.0
    
    # Trade statistics
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: float = 0.0
    avg_win: float = 0.0
    avg_loss: float = 0.0
    profit_factor: float = 0.0
    expectancy: float = 0.0
    
    # Risk metrics
    var_95: float = 0.0  # Value at Risk (95%)
    cvar_95: float = 0.0  # Conditional VaR (95%)
    max_consecutive_losses: int = 0
    avg_holding_period: float = 0.0
    
    # Additional stats
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    duration_days: int = 0
    final_capital: float = 0.0
    

class BacktestEngine:
    """
    Advanced backtesting engine for strategy evaluation
    Supports multiple strategies and realistic market conditions
    """
    
    def __init__(self, config: Optional[BacktestConfig] = None):
        """
        Initialize backtest engine
        
        Args:
            config: Backtest configuration
        """
        self.config = config or BacktestConfig()
        self.equity_curve = []
        self.trades = []
        self.positions = {}  # Current open positions
        self.capital = self.config.initial_capital
        self.peak_capital = self.config.initial_capital
        
    def run(self, data: pd.DataFrame, strategy_func: Callable, 
            strategy_params: Optional[Dict] = None) -> BacktestResult:
        """
        Run backtest on historical data
        
        Args:
            data: DataFrame with OHLCV data and indicators
            strategy_func: Strategy function that returns signals
            strategy_params: Parameters for strategy function
            
        Returns:
            BacktestResult with performance metrics
        """
        logger.info(f"Starting backtest with {len(data)} data points")
        logger.info(f"Initial capital: ₹{self.capital:,.2f}")
        
        # Reset state
        self.equity_curve = []
        self.trades = []
        self.positions = {}
        self.capital = self.config.initial_capital
        self.peak_capital = self.config.initial_capital
        
        if strategy_params is None:
            strategy_params = {}
        
        # Run through historical data
        for i in range(len(data)):
            current_date = data.iloc[i]['timestamp']
            current_data = data.iloc[:i+1]
            
            # Update open positions (check stop loss, take profit)
            self._update_positions(data.iloc[i])
            
            # Get strategy signal
            try:
                signal = strategy_func(current_data, **strategy_params)
            except Exception as e:
                logger.error(f"Strategy error at index {i}: {e}")
                signal = {'action': 'HOLD'}
            
            # Execute trades based on signal
            if signal.get('action') == 'BUY':
                self._execute_buy(data.iloc[i], signal.get('symbol', data.iloc[i].get('symbol', 'UNKNOWN')))
            elif signal.get('action') == 'SELL':
                self._execute_sell(data.iloc[i], signal.get('symbol', data.iloc[i].get('symbol', 'UNKNOWN')))
            
            # Record equity
            equity = self._calculate_equity(data.iloc[i])
            self.equity_curve.append({
                'timestamp': current_date,
                'equity': equity,
                'cash': self.capital,
                'positions_value': equity - self.capital,
                'num_positions': len(self.positions)
            })
        
        # Close all remaining positions
        self._close_all_positions(data.iloc[-1])
        
        # Calculate performance metrics
        result = self._calculate_performance()
        
        logger.info(f"Backtest completed. Total return: {result.total_return:.2%}")
        logger.info(f"Sharpe ratio: {result.sharpe_ratio:.2f}")
        logger.info(f"Max drawdown: {result.max_drawdown:.2%}")
        logger.info(f"Win rate: {result.win_rate:.2%}")
        
        return result
        
    def _execute_buy(self, bar: pd.Series, symbol: str) -> None:
        """Execute buy order"""
        # Check if we already have position
        if symbol in self.positions:
            return
        
        # Check if we can open new position
        if len(self.positions) >= self.config.max_positions:
            return
        
        # Calculate position size
        position_value = self.capital * self.config.position_size_pct
        entry_price = bar['close'] * (1 + self.config.slippage)  # Slippage
        quantity = int(position_value / entry_price)
        
        if quantity <= 0:
            return
        
        # Calculate cost with commission
        cost = quantity * entry_price
        commission = cost * self.config.commission
        total_cost = cost + commission
        
        # Check if we have enough capital
        if total_cost > self.capital:
            return
        
        # Open position
        self.capital -= total_cost
        
        trade = Trade(
            entry_date=bar['timestamp'],
            symbol=symbol,
            direction='LONG',
            entry_price=entry_price,
            quantity=quantity,
            commission=commission,
            status='OPEN'
        )
        
        self.positions[symbol] = trade
        logger.debug(f"BUY: {quantity} shares of {symbol} at ₹{entry_price:.2f}")
        
    def _execute_sell(self, bar: pd.Series, symbol: str) -> None:
        """Execute sell order"""
        if symbol not in self.positions:
            return
        
        position = self.positions[symbol]
        
        # Close position
        exit_price = bar['close'] * (1 - self.config.slippage)  # Slippage
        proceeds = position.quantity * exit_price
        commission = proceeds * self.config.commission
        net_proceeds = proceeds - commission
        
        # Calculate P&L
        total_cost = position.quantity * position.entry_price + position.commission
        pnl = net_proceeds - total_cost
        pnl_pct = pnl / total_cost
        
        # Update capital
        self.capital += net_proceeds
        
        # Record trade
        position.exit_date = bar['timestamp']
        position.exit_price = exit_price
        position.pnl = pnl
        position.pnl_pct = pnl_pct
        position.commission += commission
        position.status = 'CLOSED'
        position.exit_reason = 'signal'
        
        self.trades.append(position)
        del self.positions[symbol]
        
        logger.debug(f"SELL: {position.quantity} shares of {symbol} at ₹{exit_price:.2f}, P&L: ₹{pnl:.2f}")
        
    def _update_positions(self, bar: pd.Series) -> None:
        """Update open positions and check stop loss/take profit"""
        to_close = []
        
        for symbol, position in self.positions.items():
            current_price = bar['close']
            
            # Calculate unrealized P&L
            unrealized_pnl_pct = (current_price - position.entry_price) / position.entry_price
            
            # Check stop loss
            if unrealized_pnl_pct <= -self.config.stop_loss_pct:
                exit_price = current_price * (1 - self.config.slippage)
                self._close_position(symbol, bar['timestamp'], exit_price, 'stop_loss')
                to_close.append(symbol)
                continue
            
            # Check take profit
            if unrealized_pnl_pct >= self.config.take_profit_pct:
                exit_price = current_price * (1 - self.config.slippage)
                self._close_position(symbol, bar['timestamp'], exit_price, 'take_profit')
                to_close.append(symbol)
                continue
        
        # Remove closed positions
        for symbol in to_close:
            if symbol in self.positions:
                del self.positions[symbol]
        
    def _close_position(self, symbol: str, exit_date: datetime, 
                       exit_price: float, reason: str) -> None:
        """Close a position"""
        if symbol not in self.positions:
            return
        
        position = self.positions[symbol]
        
        proceeds = position.quantity * exit_price
        commission = proceeds * self.config.commission
        net_proceeds = proceeds - commission
        
        total_cost = position.quantity * position.entry_price + position.commission
        pnl = net_proceeds - total_cost
        pnl_pct = pnl / total_cost
        
        self.capital += net_proceeds
        
        position.exit_date = exit_date
        position.exit_price = exit_price
        position.pnl = pnl
        position.pnl_pct = pnl_pct
        position.commission += commission
        position.status = 'CLOSED'
        position.exit_reason = reason
        
        self.trades.append(position)
        
        logger.debug(f"CLOSE ({reason}): {symbol} at ₹{exit_price:.2f}, P&L: ₹{pnl:.2f}")
        
    def _close_all_positions(self, final_bar: pd.Series) -> None:
        """Close all remaining positions at end of backtest"""
        symbols = list(self.positions.keys())
        for symbol in symbols:
            self._close_position(symbol, final_bar['timestamp'], 
                               final_bar['close'], 'end_of_backtest')
        
    def _calculate_equity(self, bar: pd.Series) -> float:
        """Calculate total equity (cash + positions value)"""
        positions_value = 0.0
        
        for symbol, position in self.positions.items():
            current_price = bar['close']
            positions_value += position.quantity * current_price
        
        return self.capital + positions_value
        
    def _calculate_performance(self) -> BacktestResult:
        """Calculate comprehensive performance metrics"""
        result = BacktestResult(config=self.config)
        
        # Convert equity curve to DataFrame
        equity_df = pd.DataFrame(self.equity_curve)
        result.equity_curve = equity_df
        
        if equity_df.empty:
            return result
        
        result.trades = self.trades
        result.total_trades = len(self.trades)
        result.start_date = equity_df['timestamp'].iloc[0]
        result.end_date = equity_df['timestamp'].iloc[-1]
        result.duration_days = (result.end_date - result.start_date).days
        result.final_capital = equity_df['equity'].iloc[-1]
        
        # Returns
        initial_capital = self.config.initial_capital
        final_capital = result.final_capital
        result.total_return = (final_capital - initial_capital) / initial_capital
        
        # Annualized return
        years = result.duration_days / 365.0
        if years > 0:
            result.annualized_return = (final_capital / initial_capital) ** (1 / years) - 1
        
        # Calculate returns series
        equity_df['returns'] = equity_df['equity'].pct_change()
        returns = equity_df['returns'].dropna()
        
        # Sharpe Ratio (assuming 7% risk-free rate for India)
        risk_free_rate = 0.07
        if len(returns) > 1 and returns.std() > 0:
            excess_returns = returns.mean() * 252 - risk_free_rate  # Annualized
            result.sharpe_ratio = excess_returns / (returns.std() * np.sqrt(252))
        
        # Sortino Ratio (uses downside deviation)
        downside_returns = returns[returns < 0]
        if len(downside_returns) > 1 and downside_returns.std() > 0:
            excess_returns = returns.mean() * 252 - risk_free_rate
            result.sortino_ratio = excess_returns / (downside_returns.std() * np.sqrt(252))
        
        # Maximum Drawdown
        equity_series = equity_df['equity']
        cummax = equity_series.cummax()
        drawdown = (equity_series - cummax) / cummax
        result.max_drawdown = drawdown.min()
        
        # Max Drawdown Duration
        is_drawdown = drawdown < 0
        drawdown_periods = is_drawdown.astype(int).groupby((is_drawdown != is_drawdown.shift()).cumsum()).cumsum()
        result.max_drawdown_duration = drawdown_periods.max()
        
        # Calmar Ratio
        if result.max_drawdown < 0:
            result.calmar_ratio = result.annualized_return / abs(result.max_drawdown)
        
        # Trade Statistics
        if result.total_trades > 0:
            winning_trades = [t for t in self.trades if t.pnl > 0]
            losing_trades = [t for t in self.trades if t.pnl < 0]
            
            result.winning_trades = len(winning_trades)
            result.losing_trades = len(losing_trades)
            result.win_rate = result.winning_trades / result.total_trades
            
            if result.winning_trades > 0:
                result.avg_win = sum(t.pnl for t in winning_trades) / result.winning_trades
            
            if result.losing_trades > 0:
                result.avg_loss = sum(t.pnl for t in losing_trades) / result.losing_trades
            
            # Profit Factor
            gross_profit = sum(t.pnl for t in winning_trades)
            gross_loss = abs(sum(t.pnl for t in losing_trades))
            if gross_loss > 0:
                result.profit_factor = gross_profit / gross_loss
            
            # Expectancy
            result.expectancy = sum(t.pnl for t in self.trades) / result.total_trades
            
            # Average holding period
            holding_periods = [(t.exit_date - t.entry_date).days for t in self.trades if t.exit_date]
            if holding_periods:
                result.avg_holding_period = np.mean(holding_periods)
            
            # Max consecutive losses
            consecutive_losses = 0
            max_consecutive = 0
            for trade in self.trades:
                if trade.pnl < 0:
                    consecutive_losses += 1
                    max_consecutive = max(max_consecutive, consecutive_losses)
                else:
                    consecutive_losses = 0
            result.max_consecutive_losses = max_consecutive
        
        # Risk Metrics
        if len(returns) > 0:
            # Value at Risk (95% confidence)
            result.var_95 = np.percentile(returns, 5)
            
            # Conditional VaR (Expected Shortfall)
            result.cvar_95 = returns[returns <= result.var_95].mean()
        
        return result
        
    def monte_carlo_simulation(self, backtest_result: BacktestResult, 
                               num_simulations: int = 1000) -> Dict:
        """
        Run Monte Carlo simulation on backtest results
        
        Args:
            backtest_result: Original backtest result
            num_simulations: Number of simulations to run
            
        Returns:
            Dictionary with simulation results
        """
        logger.info(f"Running {num_simulations} Monte Carlo simulations...")
        
        if not backtest_result.trades:
            return {}
        
        # Extract returns from trades
        trade_returns = [t.pnl_pct for t in backtest_result.trades]
        
        simulation_results = []
        
        for _ in range(num_simulations):
            # Randomly sample returns with replacement
            simulated_returns = np.random.choice(trade_returns, size=len(trade_returns), replace=True)
            
            # Calculate equity curve
            equity = [self.config.initial_capital]
            for ret in simulated_returns:
                equity.append(equity[-1] * (1 + ret))
            
            # Calculate metrics
            final_equity = equity[-1]
            total_return = (final_equity - self.config.initial_capital) / self.config.initial_capital
            
            # Max drawdown
            cummax = np.maximum.accumulate(equity)
            drawdown = (np.array(equity) - cummax) / cummax
            max_dd = drawdown.min()
            
            simulation_results.append({
                'final_equity': final_equity,
                'total_return': total_return,
                'max_drawdown': max_dd
            })
        
        # Aggregate results
        final_equities = [s['final_equity'] for s in simulation_results]
        total_returns = [s['total_return'] for s in simulation_results]
        max_drawdowns = [s['max_drawdown'] for s in simulation_results]
        
        return {
            'num_simulations': num_simulations,
            'final_equity': {
                'mean': np.mean(final_equities),
                'median': np.median(final_equities),
                'std': np.std(final_equities),
                'percentile_5': np.percentile(final_equities, 5),
                'percentile_95': np.percentile(final_equities, 95)
            },
            'total_return': {
                'mean': np.mean(total_returns),
                'median': np.median(total_returns),
                'std': np.std(total_returns),
                'percentile_5': np.percentile(total_returns, 5),
                'percentile_95': np.percentile(total_returns, 95)
            },
            'max_drawdown': {
                'mean': np.mean(max_drawdowns),
                'median': np.median(max_drawdowns),
                'std': np.std(max_drawdowns),
                'percentile_5': np.percentile(max_drawdowns, 5),
                'percentile_95': np.percentile(max_drawdowns, 95)
            },
            'probability_of_profit': sum(1 for r in total_returns if r > 0) / num_simulations
        }
        
    def walk_forward_analysis(self, data: pd.DataFrame, strategy_func: Callable,
                             train_period_days: int = 180, test_period_days: int = 60,
                             strategy_params: Optional[Dict] = None) -> Dict:
        """
        Perform walk-forward analysis
        
        Args:
            data: Full dataset
            strategy_func: Strategy function
            train_period_days: Training period length
            test_period_days: Testing period length
            strategy_params: Strategy parameters
            
        Returns:
            Walk-forward analysis results
        """
        logger.info("Performing walk-forward analysis...")
        
        results = []
        start_idx = 0
        
        while start_idx + train_period_days + test_period_days < len(data):
            # Split data
            train_end = start_idx + train_period_days
            test_end = train_end + test_period_days
            
            train_data = data.iloc[start_idx:train_end]
            test_data = data.iloc[start_idx:test_end]  # Include training data for continuity
            
            # Run backtest on test period
            engine = BacktestEngine(self.config)
            result = engine.run(test_data, strategy_func, strategy_params)
            
            results.append({
                'train_start': train_data.iloc[0]['timestamp'],
                'train_end': train_data.iloc[-1]['timestamp'],
                'test_start': test_data.iloc[train_period_days]['timestamp'],
                'test_end': test_data.iloc[-1]['timestamp'],
                'total_return': result.total_return,
                'sharpe_ratio': result.sharpe_ratio,
                'max_drawdown': result.max_drawdown,
                'num_trades': result.total_trades,
                'win_rate': result.win_rate
            })
            
            # Move window forward
            start_idx += test_period_days
        
        # Aggregate walk-forward results
        if results:
            avg_return = np.mean([r['total_return'] for r in results])
            avg_sharpe = np.mean([r['sharpe_ratio'] for r in results])
            avg_max_dd = np.mean([r['max_drawdown'] for r in results])
            
            return {
                'num_periods': len(results),
                'periods': results,
                'avg_return': avg_return,
                'avg_sharpe': avg_sharpe,
                'avg_max_drawdown': avg_max_dd,
                'consistency': np.std([r['total_return'] for r in results])
            }
        
        return {}
