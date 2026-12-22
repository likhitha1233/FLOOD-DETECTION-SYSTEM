"""Untrained reference implementation. Not used by the app. Needs TensorFlow (not in requirements.txt)."""

import os
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout, Bidirectional
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error
import joblib
from pathlib import Path
import logging
from typing import Tuple, Dict, Any, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FloodPredictionModel:
    """LSTM-based flood prediction model."""
    
    def __init__(self, model_dir: str = None):
        """Initialize the flood prediction model.
        
        Args:
            model_dir: Directory to save/load model files
        """
        self.model = None
        self.scaler = MinMaxScaler()
        self.model_dir = Path(model_dir) if model_dir else Path(__file__).parent
        self.model_path = self.model_dir / 'flood_model.h5'
        self.scaler_path = self.model_dir / 'scaler.pkl'
        self.sequence_length = 24  # hours of historical data to consider
        self.prediction_horizon = 24  # predict next 24 hours
        
        # Create model directory if it doesn't exist
        self.model_dir.mkdir(parents=True, exist_ok=True)
    
    def create_model(self, input_shape: Tuple[int, int]) -> tf.keras.Model:
        """Create the LSTM model architecture.
        
        Args:
            input_shape: Shape of input data (timesteps, features)
            
        Returns:
            Compiled Keras model
        """
        model = Sequential([
            Bidirectional(
                LSTM(128, return_sequences=True, input_shape=input_shape),
                input_shape=input_shape
            ),
            Dropout(0.2),
            LSTM(64, return_sequences=False),
            Dropout(0.2),
            Dense(50, activation='relu'),
            Dense(self.prediction_horizon)  # Predict next 24 hours
        ])
        
        model.compile(
            optimizer='adam',
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def prepare_data(self, data: pd.DataFrame, target_col: str = 'flood_risk') -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for LSTM model.
        
        Args:
            data: DataFrame containing the time series data
            target_col: Name of the target column
            
        Returns:
            Tuple of (X, y) numpy arrays
        """
        if data.empty:
            raise ValueError("Input data is empty")
        
        # Ensure data is sorted by time
        if 'date' in data.columns:
            data = data.sort_values('date')
        
        # Scale the data
        scaled_data = self.scaler.fit_transform(data)
        
        X, y = [], []
        for i in range(len(scaled_data) - self.sequence_length - self.prediction_horizon + 1):
            X.append(scaled_data[i:(i + self.sequence_length)])
            y.append(scaled_data[i + self.sequence_length:i + self.sequence_length + self.prediction_horizon, data.columns.get_loc(target_col)])
        
        return np.array(X), np.array(y)
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray, 
              X_val: np.ndarray = None, y_val: np.ndarray = None,
              epochs: int = 100, batch_size: int = 32) -> Dict[str, Any]:
        """Train the model.
        
        Args:
            X_train: Training features
            y_train: Training targets
            X_val: Validation features (optional)
            y_val: Validation targets (optional)
            epochs: Number of training epochs
            batch_size: Batch size for training
            
        Returns:
            Training history
        """
        if self.model is None:
            self.model = self.create_model((X_train.shape[1], X_train.shape[2]))
        
        # Define callbacks
        callbacks = [
            ModelCheckpoint(
                str(self.model_path),
                monitor='val_loss',
                save_best_only=True,
                verbose=1
            ),
            EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True
            )
        ]
        
        # Train the model
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val) if X_val is not None else None,
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        # Save the scaler
        joblib.dump(self.scaler, self.scaler_path)
        
        return history.history
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make predictions.
        
        Args:
            X: Input data for prediction
            
        Returns:
            Predicted values
        """
        if self.model is None:
            self.load()
        
        # Scale the input data
        X_scaled = self.scaler.transform(X.reshape(-1, X.shape[-1])).reshape(X.shape)
        
        # Make predictions
        predictions = self.model.predict(X_scaled)
        
        # Inverse transform the predictions
        # Create a dummy array with the same shape as the training data
        dummy = np.zeros((predictions.shape[0], len(self.scaler.scale_)))
        dummy[:, 0] = predictions.flatten()  # Assuming target is the first column
        
        # Inverse transform and return only the predictions
        return self.scaler.inverse_transform(dummy)[:, 0].reshape(predictions.shape)
    
    def save(self) -> None:
        """Save the model and scaler."""
        if self.model is not None:
            self.model.save(str(self.model_path))
            joblib.dump(self.scaler, self.scaler_path)
            logger.info(f"Model saved to {self.model_path}")
    
    def load(self) -> bool:
        """Load the model and scaler.
        
        Returns:
            bool: True if loading was successful, False otherwise
        """
        try:
            if self.model_path.exists() and self.scaler_path.exists():
                self.model = load_model(str(self.model_path))
                self.scaler = joblib.load(self.scaler_path)
                logger.info(f"Model loaded from {self.model_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            return False
    
    def evaluate(self, X_test: np.ndarray, y_test: np.ndarray) -> Dict[str, float]:
        """Evaluate the model on test data.
        
        Args:
            X_test: Test features
            y_test: Test targets
            
        Returns:
            Dictionary of evaluation metrics
        """
        if self.model is None:
            self.load()
        
        # Make predictions
        y_pred = self.predict(X_test)
        
        # Calculate metrics
        mse = mean_squared_error(y_test, y_pred)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        
        return {
            'mse': mse,
            'mae': mae,
            'rmse': rmse
        }

# Example usage
if __name__ == "__main__":
    # Generate sample data
    np.random.seed(42)
    dates = pd.date_range("2023-01-01", periods=1000, freq="H")
    data = pd.DataFrame({
        'date': dates,
        'rainfall': np.random.exponential(0.5, 1000).cumsum(),
        'water_level': np.random.normal(50, 5, 1000).cumsum(),
        'flood_risk': np.random.uniform(0, 1, 1000)
    })
    
    # Initialize and train the model
    model = FloodPredictionModel()
    
    # Prepare the data
    X, y = model.prepare_data(data)
    
    # Split into train and test
    split = int(0.8 * len(X))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]
    
    # Train the model
    history = model.train(X_train, y_train, X_test, y_test, epochs=10, batch_size=32)
    
    # Evaluate the model
    metrics = model.evaluate(X_test, y_test)
    print(f"Test metrics: {metrics}")
    
    # Save the model
    model.save()
