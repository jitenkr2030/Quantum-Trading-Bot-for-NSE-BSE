"""
Advanced Performance Reporting System for Quantum Trading Bot
Comprehensive analytics and automated report generation
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
import json
import io
import base64

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_agg import FigureCanvasAgg
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.offline as pyo

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc

from database import get_db
from auth import get_current_user
from pydantic import BaseModel


@dataclass
class PerformanceMetrics:
    """Comprehensive performance metrics container"""
    # Return Metrics
    total_return: float
    annualized_return: float
    monthly_return: float
    daily_return: float
    cumulative_return: float
    
    # Risk Metrics
    volatility: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    max_drawdown: float
    var_95: float
    var_99: float
    cvar_95: float
    cvar_99: float
    
    # Portfolio Metrics
    beta: float
    alpha: float
    information_ratio: float
    tracking_error: float
    win_rate: float
    profit_factor: float
    
    # Trade Metrics
    total_trades: int
    winning_trades: int
    losing_trades: int
    avg_win: float
    avg_loss: float
    avg_trade: float
    best_trade: float
    worst_trade: float
    largest_win: float
    largest_loss: float
    
    # Time-based Metrics
    avg_holding_period: float
    longest_winning_streak: int
    longest_losing_streak: int
    current_drawdown: float
    
    # Quantum-specific Metrics
    quantum_signal_accuracy: float
    quantum_alpha: float
    quantum_beta: float


@dataclass
class PortfolioAnalytics:
    """Portfolio-level analytics"""
    current_value: float
    initial_value: float
    cash_position: float
    invested_value: float
    cash_percentage: float
    invested_percentage: float
    
    # Asset Allocation
    sector_allocation: Dict[str, float]
    symbol_allocation: Dict[str, float]
    geographic_allocation: Dict[str, float]
    
    # Risk Exposure
    sector_risk: Dict[str, float]
    concentration_risk: float
    liquidity_risk: float
    
    # Performance Attribution
    selection_effect: float
    allocation_effect: float
    interaction_effect: float


class PerformanceCalculator:
    """Calculate comprehensive performance metrics"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def calculate_portfolio_metrics(
        self,
        user_id: str,
        start_date: datetime,
        end_date: datetime,
        benchmark_symbol: str = "^NSEI"  # NIFTY 50 as default benchmark
    ) -> PerformanceMetrics:
        """Calculate comprehensive portfolio performance metrics"""
        
        # Get portfolio values over the period
        portfolio_values = await self._get_portfolio_values(user_id, start_date, end_date)
        benchmark_values = await self._get_benchmark_values(benchmark_symbol, start_date, end_date)
        
        # Calculate returns
        portfolio_returns = self._calculate_returns(portfolio_values)
        benchmark_returns = self._calculate_returns(benchmark_values)
        
        # Basic return metrics
        total_return = (portfolio_values[-1] / portfolio_values[0] - 1) * 100
        annualized_return = self._calculate_annualized_return(portfolio_returns)
        monthly_return = self._calculate_period_return(portfolio_returns, 30)
        daily_return = portfolio_returns[-1] if portfolio_returns else 0
        cumulative_return = total_return
        
        # Risk metrics
        volatility = np.std(portfolio_returns) * np.sqrt(252) * 100
        sharpe_ratio = await self._calculate_sharpe_ratio(portfolio_returns)
        sortino_ratio = await self._calculate_sortino_ratio(portfolio_returns)
        calmar_ratio = await self._calculate_calmar_ratio(portfolio_values)
        max_drawdown = await self._calculate_max_drawdown(portfolio_values)
        var_95 = await self._calculate_var(portfolio_returns, 0.95)
        var_99 = await self._calculate_var(portfolio_returns, 0.99)
        cvar_95 = await self._calculate_cvar(portfolio_returns, 0.95)
        cvar_99 = await self._calculate_cvar(portfolio_returns, 0.99)
        
        # Portfolio metrics
        beta = await self._calculate_beta(portfolio_returns, benchmark_returns)
        alpha = await self._calculate_alpha(portfolio_returns, benchmark_returns, beta)
        information_ratio = await self._calculate_information_ratio(portfolio_returns, benchmark_returns)
        tracking_error = np.std(portfolio_returns - benchmark_returns) * np.sqrt(252) * 100
        
        # Trade metrics
        trade_data = await self._get_trade_data(user_id, start_date, end_date)
        win_rate = (trade_data['winning_trades'] / trade_data['total_trades'] * 100) if trade_data['total_trades'] > 0 else 0
        profit_factor = abs(trade_data['total_profit'] / trade_data['total_loss']) if trade_data['total_loss'] > 0 else float('inf')
        
        # Trade statistics
        winning_trades = len(trade_data.get('wins', []))
        losing_trades = len(trade_data.get('losses', []))
        total_trades = winning_trades + losing_trades
        
        avg_win = np.mean(trade_data.get('wins', [0])) if trade_data.get('wins') else 0
        avg_loss = np.mean(trade_data.get('losses', [0])) if trade_data.get('losses') else 0
        avg_trade = (avg_win * winning_trades + avg_loss * losing_trades) / total_trades if total_trades > 0 else 0
        
        best_trade = max(trade_data.get('wins', [0]))
        worst_trade = min(trade_data.get('losses', [0]))
        largest_win = max(trade_data.get('wins', [0]))
        largest_loss = min(trade_data.get('losses', [0]))
        
        # Time-based metrics
        avg_holding_period = np.mean(trade_data.get('holding_periods', [0])) if trade_data.get('holding_periods') else 0
        longest_winning_streak = self._calculate_longest_streak(trade_data.get('win_streaks', []))
        longest_losing_streak = self._calculate_longest_streak(trade_data.get('loss_streaks', []))
        current_drawdown = await self._calculate_current_drawdown(portfolio_values)
        
        # Quantum-specific metrics
        quantum_signal_accuracy = await self._calculate_quantum_accuracy(user_id, start_date, end_date)
        quantum_alpha = await self._calculate_quantum_alpha(portfolio_returns, benchmark_returns)
        quantum_beta = await self._calculate_quantum_beta(portfolio_returns, benchmark_returns)
        
        return PerformanceMetrics(
            # Return Metrics
            total_return=total_return,
            annualized_return=annualized_return,
            monthly_return=monthly_return,
            daily_return=daily_return,
            cumulative_return=cumulative_return,
            
            # Risk Metrics
            volatility=volatility,
            sharpe_ratio=sharpe_ratio,
            sortino_ratio=sortino_ratio,
            calmar_ratio=calmar_ratio,
            max_drawdown=max_drawdown,
            var_95=var_95,
            var_99=var_99,
            cvar_95=cvar_95,
            cvar_99=cvar_99,
            
            # Portfolio Metrics
            beta=beta,
            alpha=alpha,
            information_ratio=information_ratio,
            tracking_error=tracking_error,
            win_rate=win_rate,
            profit_factor=profit_factor,
            
            # Trade Metrics
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            avg_win=avg_win,
            avg_loss=avg_loss,
            avg_trade=avg_trade,
            best_trade=best_trade,
            worst_trade=worst_trade,
            largest_win=largest_win,
            largest_loss=largest_loss,
            
            # Time-based Metrics
            avg_holding_period=avg_holding_period,
            longest_winning_streak=longest_winning_streak,
            longest_losing_streak=longest_losing_streak,
            current_drawdown=current_drawdown,
            
            # Quantum-specific Metrics
            quantum_signal_accuracy=quantum_signal_accuracy,
            quantum_alpha=quantum_alpha,
            quantum_beta=quantum_beta
        )
    
    async def _get_portfolio_values(self, user_id: str, start_date: datetime, end_date: datetime) -> List[float]:
        """Get daily portfolio values"""
        # Mock implementation - would query database for actual portfolio values
        # Simulate portfolio growth
        days = (end_date - start_date).days
        initial_value = 100000  # 1 Lakh initial capital
        
        values = [initial_value]
        for i in range(1, days + 1):
            # Random walk with slight positive bias
            daily_return = np.random.normal(0.001, 0.02)  # 0.1% daily return, 2% volatility
            new_value = values[-1] * (1 + daily_return)
            values.append(new_value)
        
        return values
    
    async def _get_benchmark_values(self, benchmark_symbol: str, start_date: datetime, end_date: datetime) -> List[float]:
        """Get benchmark index values (e.g., NIFTY 50)"""
        # Mock implementation - would use actual market data API
        days = (end_date - start_date).days
        initial_value = 20000  # NIFTY 50 approximate value
        
        values = [initial_value]
        for i in range(1, days + 1):
            # Simulate market movement
            daily_return = np.random.normal(0.0008, 0.015)  # Slightly lower than portfolio
            new_value = values[-1] * (1 + daily_return)
            values.append(new_value)
        
        return values
    
    def _calculate_returns(self, values: List[float]) -> List[float]:
        """Calculate period returns from values"""
        returns = []
        for i in range(1, len(values)):
            period_return = (values[i] / values[i-1]) - 1
            returns.append(period_return)
        return returns
    
    def _calculate_annualized_return(self, returns: List[float]) -> float:
        """Calculate annualized return"""
        if not returns:
            return 0
        
        total_return = np.prod([1 + r for r in returns]) - 1
        periods_per_year = 252  # Trading days
        years = len(returns) / periods_per_year
        
        return ((1 + total_return) ** (1/years) - 1) * 100 if years > 0 else 0
    
    def _calculate_period_return(self, returns: List[float], periods: int) -> float:
        """Calculate return for specific period"""
        if len(returns) < periods:
            return 0
        
        recent_returns = returns[-periods:]
        period_return = np.prod([1 + r for r in recent_returns]) - 1
        return period_return * 100
    
    async def _calculate_sharpe_ratio(self, returns: List[float], risk_free_rate: float = 0.06) -> float:
        """Calculate Sharpe ratio"""
        if not returns or np.std(returns) == 0:
            return 0
        
        excess_returns = np.mean(returns) - (risk_free_rate / 252)  # Daily risk-free rate
        return (excess_returns / np.std(returns)) * np.sqrt(252)
    
    async def _calculate_sortino_ratio(self, returns: List[float], risk_free_rate: float = 0.06) -> float:
        """Calculate Sortino ratio"""
        if not returns:
            return 0
        
        excess_returns = np.mean(returns) - (risk_free_rate / 252)
        downside_returns = [r for r in returns if r < 0]
        
        if not downside_returns:
            return float('inf')
        
        downside_deviation = np.std(downside_returns)
        return (excess_returns / downside_deviation) * np.sqrt(252)
    
    async def _calculate_calmar_ratio(self, values: List[float]) -> float:
        """Calculate Calmar ratio"""
        if not values:
            return 0
        
        max_drawdown = await self._calculate_max_drawdown(values)
        annualized_return = self._calculate_annualized_return(self._calculate_returns(values))
        
        return (annualized_return / abs(max_drawdown)) if max_drawdown != 0 else 0
    
    async def _calculate_max_drawdown(self, values: List[float]) -> float:
        """Calculate maximum drawdown"""
        if not values:
            return 0
        
        peak = values[0]
        max_drawdown = 0
        
        for value in values:
            if value > peak:
                peak = value
            
            drawdown = (peak - value) / peak * 100
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        return -max_drawdown  # Return as negative number
    
    async def _calculate_current_drawdown(self, values: List[float]) -> float:
        """Calculate current drawdown from peak"""
        if not values:
            return 0
        
        peak = max(values)
        current_value = values[-1]
        
        return ((peak - current_value) / peak) * 100
    
    async def _calculate_var(self, returns: List[float], confidence_level: float) -> float:
        """Calculate Value at Risk"""
        if not returns:
            return 0
        
        return np.percentile(returns, (1 - confidence_level) * 100) * 100
    
    async def _calculate_cvar(self, returns: List[float], confidence_level: float) -> float:
        """Calculate Conditional Value at Risk (Expected Shortfall)"""
        if not returns:
            return 0
        
        var = await self._calculate_var(returns, confidence_level)
        tail_returns = [r for r in returns if r <= var / 100]
        
        return np.mean(tail_returns) * 100 if tail_returns else var
    
    async def _calculate_beta(self, portfolio_returns: List[float], benchmark_returns: List[float]) -> float:
        """Calculate portfolio beta"""
        if len(portfolio_returns) != len(benchmark_returns) or not portfolio_returns:
            return 1.0
        
        # Align returns
        min_length = min(len(portfolio_returns), len(benchmark_returns))
        port_ret = portfolio_returns[-min_length:]
        bench_ret = benchmark_returns[-min_length:]
        
        if np.std(port_ret) == 0:
            return 0
        
        covariance = np.cov(port_ret, bench_ret)[0][1]
        benchmark_variance = np.var(bench_ret)
        
        return covariance / benchmark_variance if benchmark_variance != 0 else 0
    
    async def _calculate_alpha(self, portfolio_returns: List[float], benchmark_returns: List[float], beta: float) -> float:
        """Calculate portfolio alpha"""
        if not portfolio_returns or not benchmark_returns:
            return 0
        
        portfolio_return = np.mean(portfolio_returns)
        benchmark_return = np.mean(benchmark_returns)
        risk_free_rate = 0.06 / 252  # Daily risk-free rate
        
        expected_return = risk_free_rate + beta * (benchmark_return - risk_free_rate)
        
        return (portfolio_return - expected_return) * 252 * 100  # Annualized
    
    async def _calculate_information_ratio(self, portfolio_returns: List[float], benchmark_returns: List[float]) -> float:
        """Calculate Information Ratio"""
        if not portfolio_returns or not benchmark_returns:
            return 0
        
        # Align returns
        min_length = min(len(portfolio_returns), len(benchmark_returns))
        excess_returns = [
            portfolio_returns[i] - benchmark_returns[i] 
            for i in range(-min_length, 0)
        ]
        
        if np.std(excess_returns) == 0:
            return 0
        
        return (np.mean(excess_returns) / np.std(excess_returns)) * np.sqrt(252)
    
    async def _get_trade_data(self, user_id: str, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Get trade execution data"""
        # Mock implementation - would query actual trade database
        # Simulate trade data
        num_trades = 50
        wins = np.random.exponential(2, int(num_trades * 0.6))  # 60% win rate
        losses = -np.random.exponential(1.5, int(num_trades * 0.4))  # 40% loss rate
        
        return {
            'total_trades': num_trades,
            'winning_trades': len(wins),
            'losing_trades': len(losses),
            'wins': wins.tolist(),
            'losses': losses.tolist(),
            'total_profit': np.sum(wins),
            'total_loss': np.sum(losses),
            'holding_periods': np.random.exponential(10, num_trades).tolist(),
            'win_streaks': [3, 5, 2],  # Mock streaks
            'loss_streaks': [2, 4, 1]  # Mock streaks
        }
    
    def _calculate_longest_streak(self, streaks: List[int]) -> int:
        """Calculate longest winning or losing streak"""
        return max(streaks) if streaks else 0
    
    async def _calculate_quantum_accuracy(self, user_id: str, start_date: datetime, end_date: datetime) -> float:
        """Calculate quantum signal accuracy"""
        # Mock implementation - would analyze quantum signal performance
        return 78.5  # 78.5% accuracy
    
    async def _calculate_quantum_alpha(self, portfolio_returns: List[float], benchmark_returns: List[float]) -> float:
        """Calculate quantum-specific alpha"""
        # Mock implementation
        return 3.2
    
    async def _calculate_quantum_beta(self, portfolio_returns: List[float], benchmark_returns: List[float]) -> float:
        """Calculate quantum-specific beta"""
        # Mock implementation
        return 1.05


class ReportGenerator:
    """Generate comprehensive performance reports"""
    
    def __init__(self, db: Session):
        self.db = db
        self.calculator = PerformanceCalculator(db)
    
    async def generate_performance_report(
        self,
        user_id: str,
        start_date: datetime,
        end_date: datetime,
        report_type: str = "comprehensive"
    ) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        
        # Calculate metrics
        metrics = await self.calculator.calculate_portfolio_metrics(user_id, start_date, end_date)
        
        # Generate charts
        charts = await self._generate_charts(user_id, start_date, end_date)
        
        # Generate portfolio analytics
        portfolio_analytics = await self._get_portfolio_analytics(user_id)
        
        # Generate report data structure
        report_data = {
            "report_info": {
                "user_id": user_id,
                "generated_at": datetime.utcnow(),
                "period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "duration_days": (end_date - start_date).days
                },
                "report_type": report_type
            },
            "performance_metrics": asdict(metrics),
            "portfolio_analytics": asdict(portfolio_analytics),
            "charts": charts,
            "summary": await self._generate_summary(metrics),
            "recommendations": await self._generate_recommendations(metrics),
            "risk_analysis": await self._generate_risk_analysis(metrics)
        }
        
        return report_data
    
    async def _generate_charts(self, user_id: str, start_date: datetime, end_date: datetime) -> Dict[str, str]:
        """Generate performance charts as base64 encoded images"""
        charts = {}
        
        # Equity Curve Chart
        equity_chart = await self._create_equity_curve_chart(user_id, start_date, end_date)
        charts["equity_curve"] = equity_chart
        
        # Monthly Returns Heatmap
        returns_heatmap = await self._create_returns_heatmap(user_id, start_date, end_date)
        charts["monthly_returns_heatmap"] = returns_heatmap
        
        # Drawdown Chart
        drawdown_chart = await self._create_drawdown_chart(user_id, start_date, end_date)
        charts["drawdown_chart"] = drawdown_chart
        
        # Asset Allocation Pie Chart
        allocation_chart = await self._create_allocation_chart(user_id)
        charts["asset_allocation"] = allocation_chart
        
        # Rolling Sharpe Ratio
        sharpe_chart = await self._create_sharpe_chart(user_id, start_date, end_date)
        charts["rolling_sharpe"] = sharpe_chart
        
        return charts
    
    async def _create_equity_curve_chart(self, user_id: str, start_date: datetime, end_date: datetime) -> str:
        """Create equity curve chart"""
        # Get portfolio values
        values = await self.calculator._get_portfolio_values(user_id, start_date, end_date)
        benchmark_values = await self.calculator._get_benchmark_values("^NSEI", start_date, end_date)
        
        # Create date range
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # Create plotly chart
        fig = make_subplots(specs=[[{"secondary_y": False}]])
        
        # Portfolio equity curve
        fig.add_trace(
            go.Scatter(
                x=dates,
                y=values,
                name='Portfolio',
                line=dict(color='#6366f1', width=2),
                hovertemplate='<b>Date:</b> %{x}<br><b>Value:</b> ₹%{y:,.0f}<extra></extra>'
            )
        )
        
        # Benchmark comparison
        fig.add_trace(
            go.Scatter(
                x=dates,
                y=benchmark_values,
                name='NIFTY 50',
                line=dict(color='#10b981', width=1, dash='dash'),
                hovertemplate='<b>Date:</b> %{x}<br><b>Value:</b> %{y:,.0f}<extra></extra>'
            )
        )
        
        fig.update_layout(
            title="Portfolio Performance vs Benchmark",
            xaxis_title="Date",
            yaxis_title="Portfolio Value (₹)",
            hovermode='x unified',
            height=400,
            showlegend=True
        )
        
        # Convert to base64
        buffer = io.StringIO()
        fig.write_html(buffer)
        chart_html = buffer.getvalue()
        
        return base64.b64encode(chart_html.encode()).decode()
    
    async def _create_returns_heatmap(self, user_id: str, start_date: datetime, end_date: datetime) -> str:
        """Create monthly returns heatmap"""
        # Mock monthly returns data
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        years = [2023, 2024]
        
        # Generate mock return data
        returns_data = np.random.normal(1.5, 3.0, (len(years), len(months)))
        
        fig = px.imshow(
            returns_data,
            x=months,
            y=years,
            color_continuous_scale='RdYlGn',
            aspect="auto",
            title="Monthly Returns Heatmap (%)"
        )
        
        fig.update_layout(height=300)
        
        # Convert to base64
        buffer = io.StringIO()
        fig.write_html(buffer)
        chart_html = buffer.getvalue()
        
        return base64.b64encode(chart_html.encode()).decode()
    
    async def _create_drawdown_chart(self, user_id: str, start_date: datetime, end_date: datetime) -> str:
        """Create drawdown chart"""
        # Get portfolio values
        values = await self.calculator._get_portfolio_values(user_id, start_date, end_date)
        
        # Calculate drawdowns
        peaks = np.maximum.accumulate(values)
        drawdowns = ((values - peaks) / peaks) * 100
        
        # Create date range
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        fig = go.Figure()
        
        # Fill drawdown area
        fig.add_trace(go.Scatter(
            x=dates,
            y=drawdowns,
            fill='tozeroy',
            fillcolor='rgba(239, 68, 68, 0.3)',
            line=dict(color='#ef4444'),
            name='Drawdown'
        ))
        
        fig.update_layout(
            title="Portfolio Drawdown",
            xaxis_title="Date",
            yaxis_title="Drawdown (%)",
            height=300
        )
        
        # Convert to base64
        buffer = io.StringIO()
        fig.write_html(buffer)
        chart_html = buffer.getvalue()
        
        return base64.b64encode(chart_html.encode()).decode()
    
    async def _create_allocation_chart(self, user_id: str) -> str:
        """Create asset allocation pie chart"""
        # Mock allocation data
        allocation_data = {
            'TCS': 42.7,
            'HDFC Bank': 31.1,
            'Reliance': 26.3
        }
        
        fig = px.pie(
            values=list(allocation_data.values()),
            names=list(allocation_data.keys()),
            title="Current Asset Allocation",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        
        fig.update_layout(height=400)
        
        # Convert to base64
        buffer = io.StringIO()
        fig.write_html(buffer)
        chart_html = buffer.getvalue()
        
        return base64.b64encode(chart_html.encode()).decode()
    
    async def _create_sharpe_chart(self, user_id: str, start_date: datetime, end_date: datetime) -> str:
        """Create rolling Sharpe ratio chart"""
        # Mock rolling Sharpe data
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        rolling_sharpe = np.random.normal(1.2, 0.4, len(dates))
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=rolling_sharpe,
            mode='lines',
            name='Rolling Sharpe (30-day)',
            line=dict(color='#8b5cf6', width=2)
        ))
        
        # Add reference lines
        fig.add_hline(y=1.0, line_dash="dash", line_color="red", 
                     annotation_text="Good Sharpe Ratio")
        fig.add_hline(y=2.0, line_dash="dash", line_color="green", 
                     annotation_text="Excellent Sharpe Ratio")
        
        fig.update_layout(
            title="Rolling Sharpe Ratio",
            xaxis_title="Date",
            yaxis_title="Sharpe Ratio",
            height=300
        )
        
        # Convert to base64
        buffer = io.StringIO()
        fig.write_html(buffer)
        chart_html = buffer.getvalue()
        
        return base64.b64encode(chart_html.encode()).decode()
    
    async def _get_portfolio_analytics(self, user_id: str) -> PortfolioAnalytics:
        """Get portfolio analytics"""
        # Mock portfolio analytics
        return PortfolioAnalytics(
            current_value=1567890.50,
            initial_value=1000000.00,
            cash_position=156789.05,
            invested_value=1411101.45,
            cash_percentage=10.0,
            invested_percentage=90.0,
            sector_allocation={
                "IT": 42.7,
                "Banking": 31.1,
                "Oil & Gas": 26.3
            },
            symbol_allocation={
                "TCS.NS": 42.7,
                "HDFCBANK.NS": 31.1,
                "RELIANCE.NS": 26.3
            },
            geographic_allocation={
                "India": 100.0
            },
            sector_risk={
                "IT": 0.15,
                "Banking": 0.18,
                "Oil & Gas": 0.22
            },
            concentration_risk=0.45,
            liquidity_risk=0.12,
            selection_effect=2.3,
            allocation_effect=0.8,
            interaction_effect=0.4
        )
    
    async def _generate_summary(self, metrics: PerformanceMetrics) -> Dict[str, Any]:
        """Generate executive summary"""
        return {
            "key_highlights": [
                f"Total return of {metrics.total_return:.2f}% vs benchmark",
                f"Sharpe ratio of {metrics.sharpe_ratio:.2f} indicates {'excellent' if metrics.sharpe_ratio > 1.5 else 'good' if metrics.sharpe_ratio > 1.0 else 'moderate'} risk-adjusted performance",
                f"Maximum drawdown of {abs(metrics.max_drawdown):.2f}% shows {'low' if metrics.max_drawdown > -5 else 'moderate' if metrics.max_drawdown > -10 else 'high'} downside risk",
                f"Win rate of {metrics.win_rate:.1f}% with {metrics.total_trades} total trades"
            ],
            "performance_grade": self._calculate_performance_grade(metrics),
            "risk_rating": self._calculate_risk_rating(metrics),
            "quantum_performance": {
                "signal_accuracy": f"{metrics.quantum_signal_accuracy:.1f}%",
                "quantum_alpha": f"{metrics.quantum_alpha:.2f}%",
                "quantum_beta": f"{metrics.quantum_beta:.2f}"
            }
        }
    
    def _calculate_performance_grade(self, metrics: PerformanceMetrics) -> str:
        """Calculate overall performance grade"""
        score = 0
        
        # Return score (40% weight)
        if metrics.total_return > 25:
            score += 40
        elif metrics.total_return > 15:
            score += 30
        elif metrics.total_return > 10:
            score += 20
        elif metrics.total_return > 5:
            score += 10
        
        # Risk-adjusted score (30% weight)
        if metrics.sharpe_ratio > 2:
            score += 30
        elif metrics.sharpe_ratio > 1.5:
            score += 25
        elif metrics.sharpe_ratio > 1:
            score += 20
        elif metrics.sharpe_ratio > 0.5:
            score += 10
        
        # Drawdown score (20% weight)
        if metrics.max_drawdown > -5:
            score += 20
        elif metrics.max_drawdown > -10:
            score += 15
        elif metrics.max_drawdown > -15:
            score += 10
        elif metrics.max_drawdown > -20:
            score += 5
        
        # Consistency score (10% weight)
        if metrics.win_rate > 70:
            score += 10
        elif metrics.win_rate > 60:
            score += 8
        elif metrics.win_rate > 50:
            score += 6
        elif metrics.win_rate > 40:
            score += 4
        
        if score >= 85:
            return "A+"
        elif score >= 75:
            return "A"
        elif score >= 65:
            return "B+"
        elif score >= 55:
            return "B"
        elif score >= 45:
            return "C+"
        elif score >= 35:
            return "C"
        else:
            return "D"
    
    def _calculate_risk_rating(self, metrics: PerformanceMetrics) -> str:
        """Calculate risk rating"""
        risk_score = (
            (metrics.volatility / 100) * 0.3 +
            (abs(metrics.max_drawdown) / 100) * 0.4 +
            (1 - metrics.sharpe_ratio / 3) * 0.3
        )
        
        if risk_score < 0.15:
            return "Conservative"
        elif risk_score < 0.25:
            return "Moderate"
        elif risk_score < 0.35:
            return "Aggressive"
        else:
            return "Very Aggressive"
    
    async def _generate_recommendations(self, metrics: PerformanceMetrics) -> List[str]:
        """Generate performance improvement recommendations"""
        recommendations = []
        
        # Sharpe ratio recommendations
        if metrics.sharpe_ratio < 1.0:
            recommendations.append("Consider diversifying across more sectors to improve risk-adjusted returns")
        
        # Drawdown recommendations
        if metrics.max_drawdown < -15:
            recommendations.append("High maximum drawdown detected - consider implementing stop-loss strategies")
        
        # Win rate recommendations
        if metrics.win_rate < 50:
            recommendations.append("Low win rate suggests need for better entry/exit timing or strategy refinement")
        
        # Quantum signal recommendations
        if metrics.quantum_signal_accuracy < 75:
            recommendations.append("Quantum signal accuracy could be improved - review signal parameters")
        
        # Concentration recommendations
        recommendations.append("Consider rebalancing to maintain optimal risk-return profile")
        
        return recommendations
    
    async def _generate_risk_analysis(self, metrics: PerformanceMetrics) -> Dict[str, Any]:
        """Generate comprehensive risk analysis"""
        return {
            "risk_summary": {
                "overall_risk_level": "Moderate",
                "primary_risks": [
                    "Market volatility exposure",
                    "Sector concentration risk",
                    "Drawdown risk during market downturns"
                ],
                "risk_mitigation": [
                    "Position sizing controls",
                    "Stop-loss mechanisms",
                    "Diversification across sectors"
                ]
            },
            "stress_tests": {
                "market_crash_scenario": {
                    "estimated_loss": f"{abs(metrics.max_drawdown) * 1.5:.1f}%",
                    "recovery_time": "6-12 months (estimated)"
                },
                "sector_rotation": {
                    "impact": "Low to Moderate",
                    "reason": "Diversified across key sectors"
                },
                "interest_rate_rise": {
                    "impact": "Moderate",
                    "reason": "Exposure to interest-sensitive sectors"
                }
            },
            "var_analysis": {
                "one_day_var_95": f"{metrics.var_95:.2f}%",
                "one_week_var_95": f"{metrics.var_95 * np.sqrt(5):.2f}%",
                "one_month_var_95": f"{metrics.var_95 * np.sqrt(20):.2f}%",
                "tail_risk": "Moderate - Consider hedging strategies"
            }
        }


# Pydantic models for API
class PerformanceReportRequest(BaseModel):
    start_date: datetime
    end_date: datetime
    report_type: str = "comprehensive"
    benchmark_symbol: str = "^NSEI"
    include_charts: bool = True
    format_type: str = "json"  # json, pdf, excel


class PerformanceReportResponse(BaseModel):
    report_id: str
    generated_at: datetime
    metrics: Dict[str, Any]
    summary: Dict[str, Any]
    charts: Dict[str, str] = {}
    download_url: Optional[str] = None


# Example usage
async def main():
    """Example usage of the performance reporting system"""
    # Initialize system (would be done with real database)
    # db = next(get_db())
    # report_generator = ReportGenerator(db)
    
    # Generate comprehensive report
    # report = await report_generator.generate_performance_report(
    #     user_id="user123",
    #     start_date=datetime(2023, 1, 1),
    #     end_date=datetime(2024, 1, 1),
    #     report_type="comprehensive"
    # )
    
    print("Performance reporting system initialized successfully!")


if __name__ == "__main__":
    asyncio.run(main())