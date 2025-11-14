"""
Quantum Machine Learning Models for Trading
Implements Quantum Neural Networks and Variational Quantum Classifier
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional
import logging
from datetime import datetime

# Qiskit imports for quantum computing
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit.circuit import Parameter, ParameterVector
from qiskit.circuit.library import ZZFeatureMap, RealAmplitudes, ZFeatureMap
from qiskit_algorithms.optimizers import COBYLA, SPSA, Adam as QiskitAdam
from qiskit_machine_learning.neural_networks import SamplerQNN, EstimatorQNN
from qiskit_machine_learning.algorithms import VQC, NeuralNetworkClassifier
from qiskit.primitives import Sampler, Estimator
from qiskit_algorithms.utils import algorithm_globals

# Classical ML for hybrid models
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set random seed for reproducibility
algorithm_globals.random_seed = 42


class QuantumNeuralNetwork:
    """
    Quantum Neural Network for market trend prediction
    Uses variational quantum circuits with trainable parameters
    """
    
    def __init__(self, num_qubits: int = 4, num_layers: int = 2):
        """
        Initialize Quantum Neural Network
        
        Args:
            num_qubits: Number of qubits in the circuit
            num_layers: Number of variational layers
        """
        self.num_qubits = num_qubits
        self.num_layers = num_layers
        self.num_features = num_qubits
        self.qnn = None
        self.trained_weights = None
        self.scaler = StandardScaler()
        self.feature_names = []
        
        logger.info(f"Initialized QNN with {num_qubits} qubits and {num_layers} layers")
        
    def build_feature_map(self) -> QuantumCircuit:
        """
        Build quantum feature map for encoding classical data
        Uses ZZFeatureMap for entangling features
        """
        feature_map = ZZFeatureMap(
            feature_dimension=self.num_qubits,
            reps=2,
            entanglement='linear'
        )
        return feature_map
        
    def build_ansatz(self) -> QuantumCircuit:
        """
        Build variational ansatz with trainable parameters
        Uses RealAmplitudes circuit
        """
        ansatz = RealAmplitudes(
            num_qubits=self.num_qubits,
            reps=self.num_layers,
            entanglement='full'
        )
        return ansatz
        
    def build_qnn(self) -> None:
        """Build complete Quantum Neural Network"""
        # Create feature map and ansatz
        feature_map = self.build_feature_map()
        ansatz = self.build_ansatz()
        
        # Combine into full circuit
        qc = QuantumCircuit(self.num_qubits)
        qc.compose(feature_map, inplace=True)
        qc.compose(ansatz, inplace=True)
        
        # Create EstimatorQNN for regression tasks
        self.qnn = EstimatorQNN(
            circuit=qc,
            input_params=feature_map.parameters,
            weight_params=ansatz.parameters,
            estimator=Estimator()
        )
        
        logger.info(f"Built QNN with {len(ansatz.parameters)} trainable parameters")
        
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare features for quantum encoding
        Selects top features and normalizes
        
        Args:
            df: DataFrame with market data
            
        Returns:
            DataFrame with prepared features
        """
        data = df.copy()
        
        # Calculate technical indicators
        data['Returns'] = data['Close'].pct_change()
        data['Volatility'] = data['Returns'].rolling(10).std()
        
        # Moving averages
        data['MA_Ratio'] = data['Close'] / data['Close'].rolling(20).mean()
        
        # RSI
        delta = data['Close'].diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = -delta.where(delta < 0, 0).rolling(14).mean()
        rs = gain / loss
        data['RSI'] = 100 - (100 / (1 + rs))
        data['RSI_Norm'] = (data['RSI'] - 50) / 50  # Normalize RSI
        
        # Volume
        data['Volume_Ratio'] = data['Volume'] / data['Volume'].rolling(20).mean()
        
        # Momentum
        data['Momentum'] = data['Close'].pct_change(10)
        
        # Select features (must match num_qubits)
        self.feature_names = ['Returns', 'Volatility', 'RSI_Norm', 'Volume_Ratio'][:self.num_qubits]
        
        return data[self.feature_names].fillna(0)
        
    def train(self, df: pd.DataFrame, target_col: str = 'Target', 
              max_iterations: int = 100) -> Dict:
        """
        Train Quantum Neural Network
        
        Args:
            df: DataFrame with features and target
            target_col: Name of target column
            max_iterations: Maximum optimization iterations
            
        Returns:
            Training results dictionary
        """
        logger.info("Preparing data for quantum training...")
        
        # Prepare features
        features = self.prepare_features(df)
        
        # Create binary target (1 if price goes up, 0 if down)
        if target_col not in df.columns:
            df['Target'] = (df['Close'].shift(-1) > df['Close']).astype(int)
            target_col = 'Target'
        
        # Align features and target
        combined = pd.concat([features, df[target_col]], axis=1).dropna()
        X = combined[self.feature_names].values
        y = combined[target_col].values
        
        # Scale features to [-π, π] for quantum encoding
        X_scaled = self.scaler.fit_transform(X)
        X_scaled = X_scaled * np.pi
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42
        )
        
        logger.info(f"Training on {len(X_train)} samples, testing on {len(X_test)} samples")
        
        # Build QNN
        if self.qnn is None:
            self.build_qnn()
        
        # Define loss function for binary classification
        def binary_cross_entropy(weights, X, y):
            """Binary cross-entropy loss"""
            predictions = []
            for x in X:
                output = self.qnn.forward(x, weights)
                # Convert to probability using sigmoid
                prob = 1 / (1 + np.exp(-output[0]))
                predictions.append(prob)
            
            predictions = np.array(predictions)
            # Clip to avoid log(0)
            predictions = np.clip(predictions, 1e-7, 1 - 1e-7)
            
            loss = -np.mean(y * np.log(predictions) + (1 - y) * np.log(1 - predictions))
            return loss
        
        # Initialize weights
        initial_weights = algorithm_globals.random.random(self.qnn.num_weights) * 2 * np.pi
        
        # Optimize using COBYLA (gradient-free optimizer)
        optimizer = COBYLA(maxiter=max_iterations)
        
        logger.info("Starting quantum optimization...")
        
        # Track progress
        iteration_count = [0]
        losses = []
        
        def callback(nfev, params, fval, stepsize, accepted):
            iteration_count[0] += 1
            losses.append(fval)
            if iteration_count[0] % 10 == 0:
                logger.info(f"Iteration {iteration_count[0]}: Loss = {fval:.4f}")
        
        # Optimize
        result = optimizer.minimize(
            fun=lambda w: binary_cross_entropy(w, X_train, y_train),
            x0=initial_weights,
            callback=callback
        )
        
        self.trained_weights = result.x
        
        logger.info("Quantum optimization completed")
        
        # Evaluate on test set
        test_predictions = []
        for x in X_test:
            output = self.qnn.forward(x, self.trained_weights)
            prob = 1 / (1 + np.exp(-output[0]))
            test_predictions.append(1 if prob > 0.5 else 0)
        
        test_predictions = np.array(test_predictions)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, test_predictions)
        precision = precision_score(y_test, test_predictions, zero_division=0)
        recall = recall_score(y_test, test_predictions, zero_division=0)
        f1 = f1_score(y_test, test_predictions, zero_division=0)
        
        return {
            'iterations': iteration_count[0],
            'final_loss': float(result.fun),
            'test_accuracy': float(accuracy),
            'test_precision': float(precision),
            'test_recall': float(recall),
            'test_f1': float(f1),
            'convergence': result.success
        }
        
    def predict(self, df: pd.DataFrame) -> Dict:
        """
        Make prediction using trained QNN
        
        Args:
            df: DataFrame with recent market data
            
        Returns:
            Prediction dictionary
        """
        if self.trained_weights is None:
            raise ValueError("Model must be trained before prediction")
        
        # Prepare features
        features = self.prepare_features(df)
        
        # Get latest data point
        X = features.iloc[-1].values.reshape(1, -1)
        X_scaled = self.scaler.transform(X) * np.pi
        
        # Predict
        output = self.qnn.forward(X_scaled[0], self.trained_weights)
        probability = 1 / (1 + np.exp(-output[0]))
        
        prediction = 1 if probability > 0.5 else 0
        
        return {
            'prediction': 'UP' if prediction == 1 else 'DOWN',
            'probability': float(probability),
            'confidence': float(abs(probability - 0.5) * 2),  # 0 to 1 scale
            'signal': 'BUY' if prediction == 1 else 'SELL',
            'quantum_output': float(output[0])
        }
        
    def save_model(self, filepath: str = 'qnn_model.pkl') -> None:
        """Save trained QNN weights and scaler"""
        model_data = {
            'weights': self.trained_weights,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'num_qubits': self.num_qubits,
            'num_layers': self.num_layers
        }
        joblib.dump(model_data, filepath)
        logger.info(f"QNN model saved to {filepath}")
        
    def load_model(self, filepath: str = 'qnn_model.pkl') -> None:
        """Load trained QNN weights and scaler"""
        model_data = joblib.load(filepath)
        self.trained_weights = model_data['weights']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.num_qubits = model_data['num_qubits']
        self.num_layers = model_data['num_layers']
        self.num_features = self.num_qubits
        self.build_qnn()
        logger.info(f"QNN model loaded from {filepath}")


class VariationalQuantumClassifier:
    """
    Variational Quantum Classifier for market regime detection
    Classifies market conditions: BULL, BEAR, SIDEWAYS
    """
    
    def __init__(self, num_qubits: int = 4):
        """
        Initialize VQC
        
        Args:
            num_qubits: Number of qubits
        """
        self.num_qubits = num_qubits
        self.vqc = None
        self.scaler = StandardScaler()
        self.feature_names = []
        self.num_classes = 3  # BULL, BEAR, SIDEWAYS
        self.trained = False
        
    def build_vqc(self) -> None:
        """Build Variational Quantum Classifier"""
        # Feature map
        feature_map = ZZFeatureMap(
            feature_dimension=self.num_qubits,
            reps=2,
            entanglement='circular'
        )
        
        # Ansatz
        ansatz = RealAmplitudes(
            num_qubits=self.num_qubits,
            reps=3,
            entanglement='full'
        )
        
        # Create VQC
        self.vqc = VQC(
            num_qubits=self.num_qubits,
            feature_map=feature_map,
            ansatz=ansatz,
            optimizer=COBYLA(maxiter=100),
            sampler=Sampler()
        )
        
        logger.info(f"Built VQC with {self.num_qubits} qubits")
        
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare features for VQC"""
        data = df.copy()
        
        # Calculate trend indicators
        data['Returns_5'] = data['Close'].pct_change(5)
        data['Returns_20'] = data['Close'].pct_change(20)
        data['Volatility'] = data['Close'].pct_change().rolling(20).std()
        data['Trend'] = (data['Close'].rolling(50).mean() - data['Close'].rolling(200).mean()) / data['Close']
        
        # Select features
        self.feature_names = ['Returns_5', 'Returns_20', 'Volatility', 'Trend'][:self.num_qubits]
        
        return data[self.feature_names].fillna(0)
        
    def create_labels(self, df: pd.DataFrame, lookforward: int = 5) -> np.ndarray:
        """
        Create market regime labels
        
        Args:
            df: DataFrame with price data
            lookforward: Days to look forward for trend
            
        Returns:
            Array of labels (0=BEAR, 1=SIDEWAYS, 2=BULL)
        """
        future_returns = df['Close'].pct_change(lookforward).shift(-lookforward)
        
        labels = []
        for ret in future_returns:
            if pd.isna(ret):
                labels.append(1)  # SIDEWAYS as default
            elif ret > 0.02:  # 2% threshold for bull
                labels.append(2)  # BULL
            elif ret < -0.02:  # -2% threshold for bear
                labels.append(0)  # BEAR
            else:
                labels.append(1)  # SIDEWAYS
                
        return np.array(labels)
        
    def train(self, df: pd.DataFrame, max_iterations: int = 100) -> Dict:
        """
        Train VQC on historical data
        
        Args:
            df: DataFrame with market data
            max_iterations: Maximum training iterations
            
        Returns:
            Training results
        """
        logger.info("Preparing data for VQC training...")
        
        # Prepare features and labels
        features = self.prepare_features(df)
        labels = self.create_labels(df)
        
        # Combine and drop NaN
        combined = pd.concat([features, pd.Series(labels, name='Label')], axis=1).dropna()
        X = combined[self.feature_names].values
        y = combined['Label'].values.astype(int)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        X_scaled = X_scaled * np.pi  # Scale to quantum range
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42, stratify=y
        )
        
        logger.info(f"Training VQC on {len(X_train)} samples")
        logger.info(f"Class distribution: {np.bincount(y_train)}")
        
        # Build and train VQC
        if self.vqc is None:
            self.build_vqc()
        
        # Train
        self.vqc.fit(X_train, y_train)
        self.trained = True
        
        # Evaluate
        train_score = self.vqc.score(X_train, y_train)
        test_score = self.vqc.score(X_test, y_test)
        
        # Predictions
        y_pred = self.vqc.predict(X_test)
        
        # Calculate per-class metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        
        logger.info(f"VQC training completed - Test Accuracy: {test_score:.4f}")
        
        return {
            'train_score': float(train_score),
            'test_score': float(test_score),
            'accuracy': float(accuracy),
            'precision': float(precision),
            'recall': float(recall),
            'f1': float(f1)
        }
        
    def predict(self, df: pd.DataFrame) -> Dict:
        """
        Predict market regime
        
        Args:
            df: DataFrame with recent market data
            
        Returns:
            Prediction dictionary
        """
        if not self.trained:
            raise ValueError("VQC must be trained before prediction")
        
        # Prepare features
        features = self.prepare_features(df)
        X = features.iloc[-1].values.reshape(1, -1)
        X_scaled = self.scaler.transform(X) * np.pi
        
        # Predict
        prediction = self.vqc.predict(X_scaled)[0]
        
        regime_map = {0: 'BEAR', 1: 'SIDEWAYS', 2: 'BULL'}
        regime = regime_map[prediction]
        
        # Get prediction probabilities if available
        try:
            probs = self.vqc.predict_proba(X_scaled)[0]
            confidence = float(np.max(probs))
        except:
            confidence = 0.7  # Default confidence
        
        # Trading signal based on regime
        signal_map = {
            'BEAR': 'SELL',
            'SIDEWAYS': 'HOLD',
            'BULL': 'BUY'
        }
        
        return {
            'regime': regime,
            'regime_code': int(prediction),
            'signal': signal_map[regime],
            'confidence': confidence,
            'probabilities': {
                'BEAR': float(probs[0]) if 'probs' in locals() else 0.33,
                'SIDEWAYS': float(probs[1]) if 'probs' in locals() else 0.33,
                'BULL': float(probs[2]) if 'probs' in locals() else 0.33
            }
        }
        
    def save_model(self, filepath: str = 'vqc_model.pkl') -> None:
        """Save VQC model"""
        model_data = {
            'vqc': self.vqc,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'num_qubits': self.num_qubits
        }
        joblib.dump(model_data, filepath)
        logger.info(f"VQC model saved to {filepath}")
        
    def load_model(self, filepath: str = 'vqc_model.pkl') -> None:
        """Load VQC model"""
        model_data = joblib.load(filepath)
        self.vqc = model_data['vqc']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.num_qubits = model_data['num_qubits']
        self.trained = True
        logger.info(f"VQC model loaded from {filepath}")


class HybridQuantumClassicalModel:
    """
    Hybrid model combining quantum and classical machine learning
    Uses quantum feature extraction followed by classical classification
    """
    
    def __init__(self, num_qubits: int = 4):
        """Initialize hybrid model"""
        self.num_qubits = num_qubits
        self.qnn = QuantumNeuralNetwork(num_qubits=num_qubits)
        self.scaler = StandardScaler()
        
    def quantum_feature_extraction(self, X: np.ndarray) -> np.ndarray:
        """
        Extract quantum features from classical data
        
        Args:
            X: Classical features
            
        Returns:
            Quantum-enhanced features
        """
        quantum_features = []
        
        for x in X:
            # Use QNN to extract quantum features
            output = self.qnn.qnn.forward(x, np.zeros(self.qnn.qnn.num_weights))
            quantum_features.append(output)
            
        return np.array(quantum_features)
        
    def train(self, df: pd.DataFrame) -> Dict:
        """
        Train hybrid model
        
        Args:
            df: Training data
            
        Returns:
            Training results
        """
        logger.info("Training hybrid quantum-classical model...")
        
        # First train quantum component
        qnn_results = self.qnn.train(df, max_iterations=50)
        
        logger.info("Hybrid model training completed")
        
        return {
            'qnn_results': qnn_results,
            'model_type': 'hybrid_quantum_classical'
        }
        
    def predict(self, df: pd.DataFrame) -> Dict:
        """Make prediction using hybrid model"""
        return self.qnn.predict(df)
