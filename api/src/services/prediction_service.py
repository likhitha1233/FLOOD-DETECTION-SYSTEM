import numpy as np
import pandas as pd
import joblib
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import tensorflow as tf
from tensorflow.keras.models import load_model

logger = logging.getLogger(__name__)

class FloodPredictionService:
    """Service for flood prediction using machine learning models."""
    
    def __init__(self, model_path: str = "models/flood_model.h5"):
        """Initialize the prediction service.
        
        Args:
            model_path: Path to the trained model file
        """
        self.model_path = Path(model_path)
        self.model = None
        self.scaler = None
        self.model_version = "1.0.0"
        self.load_model()
    
    def load_model(self) -> bool:
        """Load the trained model and scaler.
        
        Returns:
            bool: True if model loaded successfully, False otherwise
        """
        try:
            if not self.model_path.exists():
                logger.warning(f"Model file not found at {self.model_path}")
                return False
                
            self.model = load_model(str(self.model_path))
            scaler_path = self.model_path.with_name('scaler.pkl')
            
            if scaler_path.exists():
                self.scaler = joblib.load(scaler_path)
                
            logger.info(f"Loaded model version {self.model_version}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            return False
    
    def preprocess_data(self, data: List[Dict[str, Any]]) -> np.ndarray:
        """Preprocess input data for prediction.
        
        Args:
            data: List of data points to preprocess
            
        Returns:
            Numpy array of preprocessed data
        """
        try:
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Ensure required columns are present
            required_columns = [
                'rainfall', 'water_level', 'temperature', 
                'humidity', 'wind_speed', 'soil_moisture'
            ]
            
            # If we have a scaler, use it; otherwise, just return the values
            if self.scaler is not None:
                features = df[required_columns].values
                return self.scaler.transform(features)
            else:
                return df[required_columns].values
                
        except Exception as e:
            logger.error(f"Error preprocessing data: {str(e)}")
            raise
    
    def predict(self, data: List[Dict[str, Any]], prediction_horizon: int = 24) -> Dict[str, Any]:
        """Make flood predictions.
        
        Args:
            data: List of data points for prediction
            prediction_horizon: Number of hours to predict ahead
            
        Returns:
            Dictionary containing predictions and metadata
        """
        try:
            if not self.model:
                raise ValueError("Model not loaded. Cannot make predictions.")
            
            # Preprocess the input data
            features = self.preprocess_data(data)
            
            # Reshape for LSTM (samples, timesteps, features)
            # For now, we'll use the last 24 hours for prediction
            sequence_length = 24
            if len(features) < sequence_length:
                # Pad with zeros if not enough data
                padding = np.zeros((sequence_length - len(features), features.shape[1]))
                features = np.vstack([padding, features])
            else:
                # Use only the most recent sequence
                features = features[-sequence_length:]
            
            # Add batch dimension
            features = np.expand_dims(features, axis=0)
            
            # Make prediction
            prediction = self.model.predict(features)
            
            # Process prediction (example: convert to risk level)
            risk_score = float(np.mean(prediction[0]))
            risk_level = self._calculate_risk_level(risk_score)
            
            return {
                'predictions': [
                    {
                        'timestamp': (datetime.utcnow() + timedelta(hours=i+1)).isoformat(),
                        'risk_score': float(prediction[0][i]),
                        'risk_level': self._calculate_risk_level(float(prediction[0][i]))
                    }
                    for i in range(prediction_horizon)
                ],
                'risk_level': risk_level,
                'confidence': float(1.0 - (np.std(prediction[0]) / 2)),  # Simple confidence metric
                'model_version': self.model_version,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error making prediction: {str(e)}")
            raise
    
    def _calculate_risk_level(self, risk_score: float) -> str:
        """Convert risk score to risk level.
        
        Args:
            risk_score: Numeric risk score (0-1)
            
        Returns:
            String representation of risk level
        """
        if risk_score < 0.3:
            return "low"
        elif risk_score < 0.7:
            return "medium"
        else:
            return "high"
