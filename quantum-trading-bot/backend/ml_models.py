"""
Machine Learning Models for Trading Strategies
Implements LSTM price prediction and Deep Q-Network (DQN) reinforcement learning agent
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
import logging
from collections import deque
import random

# Deep Learning imports
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
import joblib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LSTMPricePredictor:
    """
    LSTM Neural Network for stock price prediction
    Uses historical OHLCV data and technical indicators
    """
    
    def __init__(self, sequence_length: int = 60, features: int = 10):
        """
        Initialize LSTM predictor
        
        Args:
            sequence_length: Number of historical days to use for prediction
            features: Number of input features (OHLCV + indicators)
        """
        self.sequence_length = sequence_length
        self.features = features
        self.model = None
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.feature_names = []
        self.trained = False
        
    def build_model(self) -> None:
        """Build LSTM architecture with dropout and batch normalization"""
        model = Sequential([
            # First LSTM layer with return sequences
            LSTM(128, return_sequences=True, input_shape=(self.sequence_length, self.features)),
            Dropout(0.2),
            BatchNormalization(),
            
            # Second LSTM layer
            LSTM(64, return_sequences=True),
            Dropout(0.2),
            BatchNormalization(),
            
            # Third LSTM layer
            LSTM(32, return_sequences=False),
            Dropout(0.2),
            
            # Dense layers for output
            Dense(32, activation='relu'),
            Dropout(0.2),
            Dense(16, activation='relu'),
            Dense(1)  # Output: next day's closing price
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae', 'mape']
        )
        
        self.model = model
        logger.info(f"LSTM model built with {model.count_params()} parameters")
        
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate technical indicators and prepare features
        
        Args:
            df: DataFrame with OHLCV data
            
        Returns:
            DataFrame with calculated features
        """
        data = df.copy()
        
        # Price-based features
        data['Returns'] = data['Close'].pct_change()
        data['High_Low_Pct'] = (data['High'] - data['Low']) / data['Close']
        data['Close_Open_Pct'] = (data['Close'] - data['Open']) / data['Open']
        
        # Moving averages
        data['MA_5'] = data['Close'].rolling(window=5).mean()
        data['MA_20'] = data['Close'].rolling(window=20).mean()
        data['MA_50'] = data['Close'].rolling(window=50).mean()
        
        # Exponential moving averages
        data['EMA_12'] = data['Close'].ewm(span=12, adjust=False).mean()
        data['EMA_26'] = data['Close'].ewm(span=26, adjust=False).mean()
        
        # MACD
        data['MACD'] = data['EMA_12'] - data['EMA_26']
        data['MACD_Signal'] = data['MACD'].ewm(span=9, adjust=False).mean()
        
        # RSI (Relative Strength Index)
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        data['RSI'] = 100 - (100 / (1 + rs))
        
        # Bollinger Bands
        data['BB_Middle'] = data['Close'].rolling(window=20).mean()
        bb_std = data['Close'].rolling(window=20).std()
        data['BB_Upper'] = data['BB_Middle'] + (bb_std * 2)
        data['BB_Lower'] = data['BB_Middle'] - (bb_std * 2)
        data['BB_Width'] = (data['BB_Upper'] - data['BB_Lower']) / data['BB_Middle']
        
        # Volume indicators
        data['Volume_MA'] = data['Volume'].rolling(window=20).mean()
        data['Volume_Ratio'] = data['Volume'] / data['Volume_MA']
        
        # Momentum
        data['Momentum'] = data['Close'] - data['Close'].shift(10)
        
        # Average True Range (ATR)
        high_low = data['High'] - data['Low']
        high_close = np.abs(data['High'] - data['Close'].shift())
        low_close = np.abs(data['Low'] - data['Close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = np.max(ranges, axis=1)
        data['ATR'] = true_range.rolling(14).mean()
        
        # Select features for training
        self.feature_names = [
            'Open', 'High', 'Low', 'Close', 'Volume',
            'Returns', 'MA_20', 'RSI', 'MACD', 'BB_Width',
            'Volume_Ratio', 'ATR'
        ]
        
        return data[self.feature_names + ['Close']].dropna()
        
    def create_sequences(self, data: np.ndarray, target: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for LSTM training
        
        Args:
            data: Scaled feature data
            target: Target values (closing prices)
            
        Returns:
            Tuple of (X_sequences, y_targets)
        """
        X, y = [], []
        
        for i in range(self.sequence_length, len(data)):
            X.append(data[i-self.sequence_length:i])
            y.append(target[i])
            
        return np.array(X), np.array(y)
        
    def train(self, df: pd.DataFrame, epochs: int = 100, batch_size: int = 32,
              validation_split: float = 0.2) -> Dict:
        """
        Train LSTM model on historical data
        
        Args:
            df: DataFrame with OHLCV data
            epochs: Number of training epochs
            batch_size: Batch size for training
            validation_split: Fraction of data for validation
            
        Returns:
            Training history dictionary
        """
        logger.info(f"Preparing features from {len(df)} data points")
        
        # Prepare features
        data = self.prepare_features(df)
        
        if len(data) < self.sequence_length + 100:
            raise ValueError(f"Insufficient data: need at least {self.sequence_length + 100} rows")
        
        # Extract features and target
        features = data[self.feature_names].values
        target = data['Close'].values.reshape(-1, 1)
        
        # Scale features
        scaled_features = self.scaler.fit_transform(features)
        scaled_target = target  # Keep target in original scale
        
        # Create sequences
        X, y = self.create_sequences(scaled_features, scaled_target)
        
        logger.info(f"Created {len(X)} sequences with shape {X.shape}")
        
        # Split data
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=validation_split, shuffle=False
        )
        
        # Build model if not exists
        if self.model is None:
            self.features = len(self.feature_names)
            self.build_model()
        
        # Callbacks
        callbacks = [
            EarlyStopping(monitor='val_loss', patience=15, restore_best_weights=True),
            ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5, min_lr=1e-7),
            ModelCheckpoint('lstm_best_model.h5', save_best_only=True, monitor='val_loss')
        ]
        
        # Train model
        logger.info("Starting LSTM training...")
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        self.trained = True
        logger.info("LSTM training completed")
        
        # Evaluate
        train_loss, train_mae, train_mape = self.model.evaluate(X_train, y_train, verbose=0)
        val_loss, val_mae, val_mape = self.model.evaluate(X_val, y_val, verbose=0)
        
        return {
            'train_loss': float(train_loss),
            'train_mae': float(train_mae),
            'train_mape': float(train_mape),
            'val_loss': float(val_loss),
            'val_mae': float(val_mae),
            'val_mape': float(val_mape),
            'epochs_trained': len(history.history['loss'])
        }
        
    def predict(self, df: pd.DataFrame, days_ahead: int = 1) -> Dict:
        """
        Predict future prices
        
        Args:
            df: DataFrame with recent OHLCV data
            days_ahead: Number of days to predict ahead
            
        Returns:
            Dictionary with predictions and confidence
        """
        if not self.trained:
            raise ValueError("Model must be trained before prediction")
            
        # Prepare features
        data = self.prepare_features(df)
        
        if len(data) < self.sequence_length:
            raise ValueError(f"Need at least {self.sequence_length} data points for prediction")
        
        # Get latest sequence
        features = data[self.feature_names].values[-self.sequence_length:]
        scaled_features = self.scaler.transform(features)
        
        # Reshape for prediction
        X = scaled_features.reshape(1, self.sequence_length, self.features)
        
        # Predict
        predictions = []
        current_sequence = X.copy()
        
        for _ in range(days_ahead):
            pred = self.model.predict(current_sequence, verbose=0)[0][0]
            predictions.append(pred)
            
            # For multi-day prediction, update sequence (simplified)
            if days_ahead > 1:
                # This is a simplified approach; proper implementation would update all features
                current_sequence = np.roll(current_sequence, -1, axis=1)
        
        current_price = df['Close'].iloc[-1]
        predicted_price = predictions[0]
        price_change = predicted_price - current_price
        price_change_pct = (price_change / current_price) * 100
        
        return {
            'current_price': float(current_price),
            'predicted_price': float(predicted_price),
            'price_change': float(price_change),
            'price_change_pct': float(price_change_pct),
            'predictions': [float(p) for p in predictions],
            'signal': 'BUY' if price_change_pct > 1 else ('SELL' if price_change_pct < -1 else 'HOLD'),
            'confidence': min(abs(price_change_pct) / 5.0, 1.0)  # Normalized confidence
        }
        
    def save_model(self, filepath: str = 'lstm_model.h5') -> None:
        """Save model and scaler"""
        if self.model:
            self.model.save(filepath)
            joblib.dump(self.scaler, filepath.replace('.h5', '_scaler.pkl'))
            joblib.dump(self.feature_names, filepath.replace('.h5', '_features.pkl'))
            logger.info(f"Model saved to {filepath}")
            
    def load_model(self, filepath: str = 'lstm_model.h5') -> None:
        """Load model and scaler"""
        self.model = load_model(filepath)
        self.scaler = joblib.load(filepath.replace('.h5', '_scaler.pkl'))
        self.feature_names = joblib.load(filepath.replace('.h5', '_features.pkl'))
        self.features = len(self.feature_names)
        self.trained = True
        logger.info(f"Model loaded from {filepath}")


class DQNTradingAgent:
    """
    Deep Q-Network Reinforcement Learning Agent for Trading
    Learns optimal trading strategies through interaction with market environment
    """
    
    def __init__(self, state_size: int = 10, action_size: int = 3):
        """
        Initialize DQN agent
        
        Args:
            state_size: Number of state features
            action_size: Number of actions (BUY=0, HOLD=1, SELL=2)
        """
        self.state_size = state_size
        self.action_size = action_size
        
        # Hyperparameters
        self.memory = deque(maxlen=10000)
        self.gamma = 0.95  # Discount factor
        self.epsilon = 1.0  # Exploration rate
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.995
        self.learning_rate = 0.001
        self.batch_size = 64
        
        # Build networks
        self.model = self._build_model()
        self.target_model = self._build_model()
        self.update_target_model()
        
        # Training stats
        self.episode_rewards = []
        self.training_history = []
        
    def _build_model(self) -> keras.Model:
        """Build neural network for Q-value approximation"""
        model = Sequential([
            Dense(128, activation='relu', input_dim=self.state_size),
            Dropout(0.2),
            Dense(128, activation='relu'),
            Dropout(0.2),
            Dense(64, activation='relu'),
            Dense(self.action_size, activation='linear')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=self.learning_rate),
            loss='mse'
        )
        
        return model
        
    def update_target_model(self) -> None:
        """Copy weights from model to target_model"""
        self.target_model.set_weights(self.model.get_weights())
        
    def remember(self, state: np.ndarray, action: int, reward: float,
                 next_state: np.ndarray, done: bool) -> None:
        """Store experience in replay memory"""
        self.memory.append((state, action, reward, next_state, done))
        
    def act(self, state: np.ndarray, training: bool = True) -> int:
        """
        Choose action using epsilon-greedy policy
        
        Args:
            state: Current market state
            training: Whether in training mode (exploration) or inference
            
        Returns:
            Action index (0=BUY, 1=HOLD, 2=SELL)
        """
        if training and np.random.rand() <= self.epsilon:
            return random.randrange(self.action_size)
            
        state = state.reshape(1, -1)
        q_values = self.model.predict(state, verbose=0)[0]
        return np.argmax(q_values)
        
    def replay(self) -> float:
        """
        Train on batch of experiences from memory
        
        Returns:
            Average loss for the batch
        """
        if len(self.memory) < self.batch_size:
            return 0.0
            
        # Sample minibatch
        minibatch = random.sample(self.memory, self.batch_size)
        
        states = np.array([exp[0] for exp in minibatch])
        actions = np.array([exp[1] for exp in minibatch])
        rewards = np.array([exp[2] for exp in minibatch])
        next_states = np.array([exp[3] for exp in minibatch])
        dones = np.array([exp[4] for exp in minibatch])
        
        # Predict Q-values for current and next states
        current_q_values = self.model.predict(states, verbose=0)
        next_q_values = self.target_model.predict(next_states, verbose=0)
        
        # Update Q-values using Bellman equation
        targets = current_q_values.copy()
        for i in range(self.batch_size):
            if dones[i]:
                targets[i][actions[i]] = rewards[i]
            else:
                targets[i][actions[i]] = rewards[i] + self.gamma * np.max(next_q_values[i])
        
        # Train model
        history = self.model.fit(states, targets, epochs=1, verbose=0)
        loss = history.history['loss'][0]
        
        # Decay epsilon
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
            
        return loss
        
    def train_on_market_data(self, df: pd.DataFrame, episodes: int = 100) -> Dict:
        """
        Train agent on historical market data
        
        Args:
            df: DataFrame with OHLCV data
            episodes: Number of training episodes
            
        Returns:
            Training statistics
        """
        logger.info(f"Training DQN agent for {episodes} episodes")
        
        # Prepare state features
        data = self._prepare_state_features(df)
        
        best_reward = -np.inf
        
        for episode in range(episodes):
            state = self._get_initial_state(data)
            total_reward = 0
            position = 0  # 0: no position, 1: holding
            entry_price = 0
            
            for t in range(len(data) - 1):
                # Get action
                action = self.act(state, training=True)
                
                # Execute action and calculate reward
                reward, position, entry_price = self._calculate_reward(
                    action, position, entry_price, data.iloc[t], data.iloc[t+1]
                )
                
                # Get next state
                next_state = data.iloc[t+1].values[:self.state_size]
                done = (t == len(data) - 2)
                
                # Store experience
                self.remember(state, action, reward, next_state, done)
                
                # Train
                loss = self.replay()
                
                state = next_state
                total_reward += reward
                
            # Update target network
            if episode % 10 == 0:
                self.update_target_model()
                
            self.episode_rewards.append(total_reward)
            
            if total_reward > best_reward:
                best_reward = total_reward
                
            if episode % 10 == 0:
                avg_reward = np.mean(self.episode_rewards[-10:])
                logger.info(f"Episode {episode}/{episodes}, Avg Reward: {avg_reward:.2f}, "
                          f"Epsilon: {self.epsilon:.3f}")
        
        return {
            'episodes': episodes,
            'best_reward': float(best_reward),
            'final_epsilon': float(self.epsilon),
            'avg_last_10_rewards': float(np.mean(self.episode_rewards[-10:]))
        }
        
    def _prepare_state_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare state features for RL agent"""
        data = df.copy()
        
        # Calculate features
        data['Returns'] = data['Close'].pct_change()
        data['MA_10'] = data['Close'].rolling(10).mean()
        data['MA_30'] = data['Close'].rolling(30).mean()
        data['Volume_MA'] = data['Volume'].rolling(10).mean()
        data['Volatility'] = data['Returns'].rolling(10).std()
        
        # RSI
        delta = data['Close'].diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = -delta.where(delta < 0, 0).rolling(14).mean()
        rs = gain / loss
        data['RSI'] = 100 - (100 / (1 + rs))
        
        # Normalize features
        data['Close_Norm'] = (data['Close'] - data['Close'].rolling(50).mean()) / data['Close'].rolling(50).std()
        data['Volume_Norm'] = (data['Volume'] - data['Volume_MA']) / data['Volume'].rolling(10).std()
        
        feature_cols = ['Returns', 'Close_Norm', 'Volume_Norm', 'MA_10', 'MA_30', 
                       'Volatility', 'RSI']
        
        return data[feature_cols].fillna(0)
        
    def _get_initial_state(self, data: pd.DataFrame) -> np.ndarray:
        """Get initial state for episode"""
        return data.iloc[0].values[:self.state_size]
        
    def _calculate_reward(self, action: int, position: int, entry_price: float,
                         current_data: pd.Series, next_data: pd.Series) -> Tuple[float, int, float]:
        """
        Calculate reward for action
        
        Returns:
            Tuple of (reward, new_position, new_entry_price)
        """
        current_price = current_data['Close']
        next_price = next_data['Close']
        reward = 0
        
        # BUY
        if action == 0 and position == 0:
            position = 1
            entry_price = current_price
            reward = -0.001  # Small penalty for transaction cost
            
        # SELL
        elif action == 2 and position == 1:
            profit = (next_price - entry_price) / entry_price
            reward = profit * 100  # Scale reward
            position = 0
            entry_price = 0
            
        # HOLD
        elif action == 1:
            if position == 1:
                # Reward for holding profitable position
                unrealized_profit = (next_price - entry_price) / entry_price
                reward = unrealized_profit * 10
            else:
                reward = -0.0001  # Small penalty for not participating
                
        return reward, position, entry_price
        
    def get_action_signal(self, state: np.ndarray) -> Dict:
        """
        Get trading signal for current state
        
        Args:
            state: Current market state
            
        Returns:
            Dictionary with action and Q-values
        """
        state = state.reshape(1, -1)
        q_values = self.model.predict(state, verbose=0)[0]
        action = np.argmax(q_values)
        
        action_map = {0: 'BUY', 1: 'HOLD', 2: 'SELL'}
        
        return {
            'action': action_map[action],
            'action_index': int(action),
            'q_values': {
                'BUY': float(q_values[0]),
                'HOLD': float(q_values[1]),
                'SELL': float(q_values[2])
            },
            'confidence': float(np.max(q_values) - np.mean(q_values))
        }
        
    def save_model(self, filepath: str = 'dqn_model.h5') -> None:
        """Save DQN model"""
        self.model.save(filepath)
        self.target_model.save(filepath.replace('.h5', '_target.h5'))
        logger.info(f"DQN model saved to {filepath}")
        
    def load_model(self, filepath: str = 'dqn_model.h5') -> None:
        """Load DQN model"""
        self.model = load_model(filepath)
        self.target_model = load_model(filepath.replace('.h5', '_target.h5'))
        logger.info(f"DQN model loaded from {filepath}")
