"""
Data Pipeline for Market Data Collection and Processing
Handles real-time and historical data from multiple sources
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timedelta
import requests
from sqlalchemy.orm import Session
import yfinance as yf
import time

from database import MarketData, get_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataPipeline:
    """
    Unified data pipeline for collecting and preprocessing market data
    Supports NSE/BSE stocks with caching and validation
    """
    
    def __init__(self, db_session: Optional[Session] = None):
        """
        Initialize data pipeline
        
        Args:
            db_session: Database session for caching
        """
        self.db = db_session
        self.cache = {}
        self.cache_timeout = 300  # 5 minutes cache
        
    def fetch_historical_data(self, symbol: str, exchange: str = 'NSE',
                             start_date: Optional[datetime] = None,
                             end_date: Optional[datetime] = None,
                             interval: str = '1d') -> pd.DataFrame:
        """
        Fetch historical market data
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE')
            exchange: Exchange (NSE or BSE)
            start_date: Start date for historical data
            end_date: End date for historical data
            interval: Data interval (1d, 1h, 5m, etc.)
            
        Returns:
            DataFrame with OHLCV data
        """
        # Format symbol for Yahoo Finance
        if exchange == 'NSE':
            yf_symbol = f"{symbol}.NS"
        elif exchange == 'BSE':
            yf_symbol = f"{symbol}.BO"
        else:
            yf_symbol = symbol
        
        # Default date range (1 year)
        if start_date is None:
            start_date = datetime.now() - timedelta(days=365)
        if end_date is None:
            end_date = datetime.now()
        
        logger.info(f"Fetching historical data for {yf_symbol} from {start_date.date()} to {end_date.date()}")
        
        try:
            # Fetch from Yahoo Finance
            ticker = yf.Ticker(yf_symbol)
            df = ticker.history(
                start=start_date,
                end=end_date,
                interval=interval,
                auto_adjust=True
            )
            
            if df.empty:
                logger.warning(f"No data available for {yf_symbol}")
                return pd.DataFrame()
            
            # Standardize column names
            df = df.rename(columns={
                'Open': 'open',
                'High': 'high',
                'Low': 'low',
                'Close': 'close',
                'Volume': 'volume'
            })
            
            # Reset index to make date a column
            df = df.reset_index()
            df = df.rename(columns={'Date': 'timestamp', 'Datetime': 'timestamp'})
            
            # Add symbol and exchange
            df['symbol'] = symbol
            df['exchange'] = exchange
            
            logger.info(f"Fetched {len(df)} records for {yf_symbol}")
            
            # Cache to database if session provided
            if self.db:
                self._cache_to_database(df, symbol, exchange, interval)
            
            return df[['timestamp', 'symbol', 'exchange', 'open', 'high', 'low', 'close', 'volume']]
            
        except Exception as e:
            logger.error(f"Error fetching data for {yf_symbol}: {e}")
            return pd.DataFrame()
            
    def fetch_realtime_data(self, symbol: str, exchange: str = 'NSE') -> Dict:
        """
        Fetch real-time market data
        
        Args:
            symbol: Stock symbol
            exchange: Exchange
            
        Returns:
            Dictionary with current market data
        """
        # Check cache first
        cache_key = f"{symbol}:{exchange}"
        if cache_key in self.cache:
            cached_data, cached_time = self.cache[cache_key]
            if (datetime.now() - cached_time).total_seconds() < self.cache_timeout:
                return cached_data
        
        # Format symbol
        if exchange == 'NSE':
            yf_symbol = f"{symbol}.NS"
        elif exchange == 'BSE':
            yf_symbol = f"{symbol}.BO"
        else:
            yf_symbol = symbol
        
        try:
            ticker = yf.Ticker(yf_symbol)
            info = ticker.info
            
            # Get latest price data
            hist = ticker.history(period='1d', interval='1m')
            
            if hist.empty:
                raise ValueError("No recent data available")
            
            latest = hist.iloc[-1]
            
            data = {
                'symbol': symbol,
                'exchange': exchange,
                'current_price': float(latest['Close']),
                'open': float(latest['Open']),
                'high': float(hist['High'].max()),
                'low': float(hist['Low'].min()),
                'volume': int(hist['Volume'].sum()),
                'previous_close': float(info.get('previousClose', latest['Close'])),
                'change': float(latest['Close'] - info.get('previousClose', latest['Close'])),
                'change_percent': float(((latest['Close'] - info.get('previousClose', latest['Close'])) / 
                                        info.get('previousClose', latest['Close'])) * 100),
                'timestamp': datetime.now().isoformat(),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'day_high': float(hist['High'].max()),
                'day_low': float(hist['Low'].min()),
                '52_week_high': float(info.get('fiftyTwoWeekHigh', 0)),
                '52_week_low': float(info.get('fiftyTwoWeekLow', 0))
            }
            
            # Cache the data
            self.cache[cache_key] = (data, datetime.now())
            
            return data
            
        except Exception as e:
            logger.error(f"Error fetching real-time data for {yf_symbol}: {e}")
            return {}
            
    def fetch_multiple_symbols(self, symbols: List[str], exchange: str = 'NSE',
                               start_date: Optional[datetime] = None,
                               end_date: Optional[datetime] = None) -> Dict[str, pd.DataFrame]:
        """
        Fetch historical data for multiple symbols
        
        Args:
            symbols: List of stock symbols
            exchange: Exchange
            start_date: Start date
            end_date: End date
            
        Returns:
            Dictionary mapping symbol to DataFrame
        """
        logger.info(f"Fetching data for {len(symbols)} symbols")
        
        data_dict = {}
        
        for symbol in symbols:
            df = self.fetch_historical_data(symbol, exchange, start_date, end_date)
            if not df.empty:
                data_dict[symbol] = df
            time.sleep(0.5)  # Rate limiting
        
        return data_dict
        
    def preprocess_data(self, df: pd.DataFrame, add_indicators: bool = True) -> pd.DataFrame:
        """
        Preprocess and clean market data
        
        Args:
            df: Raw market data DataFrame
            add_indicators: Whether to add technical indicators
            
        Returns:
            Preprocessed DataFrame
        """
        if df.empty:
            return df
        
        data = df.copy()
        
        # Handle missing values
        data = data.fillna(method='ffill').fillna(method='bfill')
        
        # Remove duplicates
        data = data.drop_duplicates(subset=['timestamp'], keep='last')
        
        # Sort by timestamp
        data = data.sort_values('timestamp').reset_index(drop=True)
        
        # Add basic features
        data['returns'] = data['close'].pct_change()
        data['log_returns'] = np.log(data['close'] / data['close'].shift(1))
        data['high_low_pct'] = (data['high'] - data['low']) / data['close']
        data['close_open_pct'] = (data['close'] - data['open']) / data['open']
        
        if add_indicators:
            data = self._add_technical_indicators(data)
        
        return data
        
    def _add_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators to DataFrame"""
        data = df.copy()
        
        # Moving Averages
        for window in [5, 10, 20, 50, 200]:
            data[f'ma_{window}'] = data['close'].rolling(window=window).mean()
            data[f'volume_ma_{window}'] = data['volume'].rolling(window=window).mean()
        
        # Exponential Moving Averages
        data['ema_12'] = data['close'].ewm(span=12, adjust=False).mean()
        data['ema_26'] = data['close'].ewm(span=26, adjust=False).mean()
        
        # MACD
        data['macd'] = data['ema_12'] - data['ema_26']
        data['macd_signal'] = data['macd'].ewm(span=9, adjust=False).mean()
        data['macd_histogram'] = data['macd'] - data['macd_signal']
        
        # RSI
        delta = data['close'].diff()
        gain = delta.where(delta > 0, 0).rolling(window=14).mean()
        loss = -delta.where(delta < 0, 0).rolling(window=14).mean()
        rs = gain / loss
        data['rsi'] = 100 - (100 / (1 + rs))
        
        # Bollinger Bands
        data['bb_middle'] = data['close'].rolling(window=20).mean()
        bb_std = data['close'].rolling(window=20).std()
        data['bb_upper'] = data['bb_middle'] + (bb_std * 2)
        data['bb_lower'] = data['bb_middle'] - (bb_std * 2)
        data['bb_width'] = (data['bb_upper'] - data['bb_lower']) / data['bb_middle']
        data['bb_position'] = (data['close'] - data['bb_lower']) / (data['bb_upper'] - data['bb_lower'])
        
        # Stochastic Oscillator
        low_14 = data['low'].rolling(window=14).min()
        high_14 = data['high'].rolling(window=14).max()
        data['stoch_k'] = 100 * ((data['close'] - low_14) / (high_14 - low_14))
        data['stoch_d'] = data['stoch_k'].rolling(window=3).mean()
        
        # Average True Range (ATR)
        high_low = data['high'] - data['low']
        high_close = np.abs(data['high'] - data['close'].shift())
        low_close = np.abs(data['low'] - data['close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = np.max(ranges, axis=1)
        data['atr'] = true_range.rolling(14).mean()
        
        # On-Balance Volume (OBV)
        data['obv'] = (np.sign(data['close'].diff()) * data['volume']).fillna(0).cumsum()
        
        # Accumulation/Distribution Line
        clv = ((data['close'] - data['low']) - (data['high'] - data['close'])) / (data['high'] - data['low'])
        data['ad_line'] = (clv * data['volume']).fillna(0).cumsum()
        
        # Volatility (historical volatility)
        data['volatility_20'] = data['returns'].rolling(window=20).std() * np.sqrt(252)
        
        # Rate of Change (ROC)
        data['roc'] = data['close'].pct_change(periods=10) * 100
        
        return data
        
    def _cache_to_database(self, df: pd.DataFrame, symbol: str, 
                          exchange: str, interval: str) -> None:
        """Cache market data to database"""
        try:
            for _, row in df.iterrows():
                market_data = MarketData(
                    symbol=symbol,
                    exchange=exchange,
                    interval=interval,
                    timestamp=row['timestamp'],
                    open=float(row['open']),
                    high=float(row['high']),
                    low=float(row['low']),
                    close=float(row['close']),
                    volume=int(row['volume'])
                )
                
                # Check if exists
                existing = self.db.query(MarketData).filter(
                    MarketData.symbol == symbol,
                    MarketData.exchange == exchange,
                    MarketData.timestamp == row['timestamp'],
                    MarketData.interval == interval
                ).first()
                
                if not existing:
                    self.db.add(market_data)
            
            self.db.commit()
            logger.info(f"Cached {len(df)} records to database")
            
        except Exception as e:
            logger.error(f"Error caching to database: {e}")
            self.db.rollback()
            
    def get_cached_data(self, symbol: str, exchange: str = 'NSE',
                       start_date: Optional[datetime] = None,
                       end_date: Optional[datetime] = None,
                       interval: str = '1d') -> pd.DataFrame:
        """
        Get data from database cache
        
        Args:
            symbol: Stock symbol
            exchange: Exchange
            start_date: Start date
            end_date: End date
            interval: Data interval
            
        Returns:
            DataFrame with cached data
        """
        if not self.db:
            return pd.DataFrame()
        
        try:
            query = self.db.query(MarketData).filter(
                MarketData.symbol == symbol,
                MarketData.exchange == exchange,
                MarketData.interval == interval
            )
            
            if start_date:
                query = query.filter(MarketData.timestamp >= start_date)
            if end_date:
                query = query.filter(MarketData.timestamp <= end_date)
            
            query = query.order_by(MarketData.timestamp)
            
            records = query.all()
            
            if not records:
                return pd.DataFrame()
            
            # Convert to DataFrame
            data = {
                'timestamp': [r.timestamp for r in records],
                'symbol': [r.symbol for r in records],
                'exchange': [r.exchange for r in records],
                'open': [r.open for r in records],
                'high': [r.high for r in records],
                'low': [r.low for r in records],
                'close': [r.close for r in records],
                'volume': [r.volume for r in records]
            }
            
            return pd.DataFrame(data)
            
        except Exception as e:
            logger.error(f"Error fetching cached data: {e}")
            return pd.DataFrame()
            
    def validate_data(self, df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validate market data quality
        
        Args:
            df: DataFrame to validate
            
        Returns:
            Tuple of (is_valid, list_of_issues)
        """
        issues = []
        
        if df.empty:
            issues.append("DataFrame is empty")
            return False, issues
        
        # Check required columns
        required_cols = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            issues.append(f"Missing columns: {missing_cols}")
        
        # Check for null values
        null_counts = df[required_cols].isnull().sum()
        if null_counts.sum() > 0:
            issues.append(f"Null values found: {null_counts[null_counts > 0].to_dict()}")
        
        # Check price consistency (high >= low, etc.)
        if not (df['high'] >= df['low']).all():
            issues.append("High price is less than low price in some rows")
        
        if not ((df['high'] >= df['close']) & (df['close'] >= df['low'])).all():
            issues.append("Close price outside high-low range in some rows")
        
        # Check for negative values
        if (df[['open', 'high', 'low', 'close', 'volume']] < 0).any().any():
            issues.append("Negative values found in price/volume data")
        
        # Check for zero volume (suspicious)
        zero_volume_count = (df['volume'] == 0).sum()
        if zero_volume_count > len(df) * 0.1:  # More than 10% zero volume
            issues.append(f"High number of zero volume days: {zero_volume_count}")
        
        # Check for duplicate timestamps
        dup_count = df.duplicated(subset=['timestamp']).sum()
        if dup_count > 0:
            issues.append(f"Duplicate timestamps found: {dup_count}")
        
        is_valid = len(issues) == 0
        
        return is_valid, issues
        
    def resample_data(self, df: pd.DataFrame, target_interval: str) -> pd.DataFrame:
        """
        Resample data to different time interval
        
        Args:
            df: DataFrame with timestamp index
            target_interval: Target interval (e.g., '1h', '1d', '1w')
            
        Returns:
            Resampled DataFrame
        """
        if df.empty:
            return df
        
        data = df.copy()
        
        # Ensure timestamp is datetime and set as index
        if 'timestamp' in data.columns:
            data['timestamp'] = pd.to_datetime(data['timestamp'])
            data = data.set_index('timestamp')
        
        # Resample OHLCV data
        resampled = data.resample(target_interval).agg({
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }).dropna()
        
        # Reset index
        resampled = resampled.reset_index()
        
        return resampled


class AlternativeDataCollector:
    """
    Collect alternative data sources for enhanced predictions
    Includes economic indicators, sentiment data, etc.
    """
    
    def __init__(self):
        """Initialize alternative data collector"""
        self.session = requests.Session()
        
    def get_india_vix(self) -> float:
        """
        Get India VIX (volatility index)
        
        Returns:
            Current VIX value
        """
        try:
            # Fetch India VIX from Yahoo Finance
            ticker = yf.Ticker("^INDIAVIX")
            hist = ticker.history(period='1d')
            
            if not hist.empty:
                return float(hist['Close'].iloc[-1])
            return 0.0
            
        except Exception as e:
            logger.error(f"Error fetching India VIX: {e}")
            return 0.0
            
    def get_nifty_data(self) -> Dict:
        """
        Get NIFTY 50 index data
        
        Returns:
            Dictionary with NIFTY data
        """
        try:
            ticker = yf.Ticker("^NSEI")
            info = ticker.info
            hist = ticker.history(period='1d')
            
            if hist.empty:
                return {}
            
            latest = hist.iloc[-1]
            
            return {
                'current_value': float(latest['Close']),
                'open': float(latest['Open']),
                'high': float(latest['High']),
                'low': float(latest['Low']),
                'volume': int(latest['Volume']),
                'change': float(latest['Close'] - info.get('previousClose', latest['Close'])),
                'change_percent': float(((latest['Close'] - info.get('previousClose', latest['Close'])) / 
                                        info.get('previousClose', latest['Close'])) * 100),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching NIFTY data: {e}")
            return {}
            
    def get_market_breadth(self) -> Dict:
        """
        Calculate market breadth indicators
        
        Returns:
            Dictionary with breadth indicators
        """
        # This is a simplified implementation
        # Real implementation would query actual advance/decline data
        
        try:
            nifty_data = self.get_nifty_data()
            vix = self.get_india_vix()
            
            return {
                'vix': vix,
                'market_trend': 'BULLISH' if nifty_data.get('change', 0) > 0 else 'BEARISH',
                'volatility_regime': 'HIGH' if vix > 20 else 'LOW',
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error calculating market breadth: {e}")
            return {}
