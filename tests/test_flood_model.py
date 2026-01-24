import os
import pytest
import numpy as np
import pandas as pd
from pathlib import Path
import tempfile
import shutil

# Import the model to test
import sys
sys.path.append(str(Path(__file__).parent.parent))
from models.flood_model import FloodPredictionModel

# Test data
@pytest.fixture
def sample_data():
    """Generate sample time series data for testing."""
    np.random.seed(42)
    dates = pd.date_range(start='2026-01-01', periods=1000, freq='H')
    data = {
        'date': dates,
        'water_level': np.sin(np.linspace(0, 20, 1000)) * 10 + 50 + np.random.normal(0, 1, 1000),
        'precipitation': np.random.gamma(2, 2, 1000),
        'flood_risk': np.random.uniform(0, 1, 1000)
    }
    return pd.DataFrame(data)

# Fixture for model with temp directory
@pytest.fixture
def model_with_temp_dir():
    """Create a model instance with a temporary directory."""
    temp_dir = tempfile.mkdtemp()
    model = FloodPredictionModel(model_dir=temp_dir)
    yield model
    # Cleanup
    shutil.rmtree(temp_dir, ignore_errors=True)

class TestFloodPredictionModel:
    def test_initialization(self):
        """Test model initialization."""
        model = FloodPredictionModel()
        assert model.model is None
        assert model.sequence_length == 24
        assert model.prediction_horizon == 24

    def test_create_model(self):
        """Test model creation with correct architecture."""
        model = FloodPredictionModel()
        test_model = model.create_model((24, 3))  # 24 timesteps, 3 features
        
        # Check model architecture
        assert len(test_model.layers) == 5  # 2 LSTM, 2 Dropout, 1 Dense
        assert test_model.input_shape == (None, 24, 3)  # batch, timesteps, features
        assert test_model.output_shape == (None, 24)  # batch, prediction_horizon

    def test_prepare_data(self, sample_data):
        """Test data preparation for LSTM."""
        model = FloodPredictionModel()
        X, y = model.prepare_data(sample_data)
        
        # Check shapes
        assert len(X) == len(y)
        assert X.shape[1] == 24  # sequence_length
        assert y.shape[1] == 24  # prediction_horizon
        
        # Check if data is properly scaled (should be between 0 and 1)
        assert np.all(X >= 0) and np.all(X <= 1)
        assert np.all(y >= 0) and np.all(y <= 1)

    def test_train_and_predict(self, sample_data, model_with_temp_dir):
        """Test model training and prediction."""
        model = model_with_temp_dir
        
        # Prepare data
        X, y = model.prepare_data(sample_data)
        
        # Split into train and test
        split = int(0.8 * len(X))
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]
        
        # Train model
        history = model.train(X_train, y_train, epochs=2, batch_size=32)
        
        # Check training history
        assert 'loss' in history
        assert len(history['loss']) > 0
        
        # Test prediction
        predictions = model.predict(X_test)
        assert predictions.shape == y_test.shape
        
        # Test saving and loading
        model.save()
        new_model = FloodPredictionModel(model_dir=model.model_dir)
        assert new_model.load() is True
        
        # Test prediction with loaded model
        new_predictions = new_model.predict(X_test)
        np.testing.assert_array_almost_equal(predictions, new_predictions, decimal=4)

    def test_evaluate(self, sample_data, model_with_temp_dir):
        """Test model evaluation."""
        model = model_with_temp_dir
        
        # Prepare data
        X, y = model.prepare_data(sample_data)
        
        # Train model briefly
        model.train(X, y, epochs=1, batch_size=32)
        
        # Evaluate
        metrics = model.evaluate(X, y)
        
        # Check metrics
        assert 'mse' in metrics
        assert 'mae' in metrics
        assert 'rmse' in metrics
        assert all(isinstance(v, float) for v in metrics.values())

    def test_error_handling(self, sample_data):
        """Test error handling for invalid inputs."""
        model = FloodPredictionModel()
        
        # Test empty data
        with pytest.raises(ValueError, match="Input data is empty"):
            model.prepare_data(pd.DataFrame())
            
        # Test prediction without training
        with pytest.raises(AttributeError):
            model.predict(np.random.random((10, 24, 3)))
            
        # Test loading non-existent model
        assert model.load() is False
