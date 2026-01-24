import pytest
from fastapi.testclient import TestClient
from fastapi import status
from datetime import datetime, timedelta
import numpy as np
import os
import sys
from pathlib import Path

# Add project root to path
project_root = str(Path(__file__).parent.parent)
sys.path.append(project_root)

# Import the FastAPI app
from api.main import app, FloodPredictionModel

# Create a test client
client = TestClient(app)

# Test data
def generate_test_data_points(count: int = 24):
    """Generate test flood data points."""
    base_time = datetime.utcnow()
    return [
        {
            "timestamp": (base_time - timedelta(hours=i)).isoformat(),
            "location": "Guwahati",
            "rainfall": float(np.random.uniform(0, 50)),
            "water_level": float(np.random.uniform(5, 15)),
            "temperature": float(np.random.uniform(20, 35)),
            "humidity": float(np.random.uniform(30, 100)),
            "wind_speed": float(np.random.uniform(0, 30))
        }
        for i in range(count)
    ]

class TestAPIEndpoints:
    """Test cases for API endpoints."""
    
    def test_root_endpoint(self):
        """Test the root endpoint."""
        response = client.get("/")
        assert response.status_code == status.HTTP_200_OK
        assert "message" in response.json()
        assert "API is running" in response.json()["message"]
    
    def test_health_check(self):
        """Test the health check endpoint."""
        response = client.get("/health")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
        assert "version" in data
    
    def test_predict_endpoint_valid_data(self):
        """Test the prediction endpoint with valid data."""
        test_data = {
            "data": generate_test_data_points(24),
            "prediction_horizon": 24
        }
        
        response = client.post("/api/v1/predict", json=test_data)
        assert response.status_code == status.HTTP_200_OK
        
        data = response.json()
        assert "predictions" in data
        assert "risk_level" in data
        assert "confidence" in data
        assert "timestamp" in data
        
        # Check predictions format
        assert len(data["predictions"]) == 24  # Should match prediction_horizon
        assert all("timestamp" in p for p in data["predictions"])
        assert all("risk_score" in p for p in data["predictions"])
    
    def test_predict_endpoint_invalid_data(self):
        """Test the prediction endpoint with invalid data."""
        # Test with empty data
        response = client.post("/api/v1/predict", json={"data": [], "prediction_horizon": 24})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        
        # Test with invalid prediction horizon
        test_data = {
            "data": generate_test_data_points(24),
            "prediction_horizon": 100  # Exceeds maximum allowed
        }
        response = client.post("/api/v1/predict", json=test_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_historical_data_endpoint(self):
        """Test the historical data endpoint."""
        # Test with default parameters
        response = client.get("/api/v1/historical")
        assert response.status_code == status.HTTP_200_OK
        
        data = response.json()
        assert isinstance(data, list)
        
        # Test with limit and offset
        response = client.get("/api/v1/historical?limit=5&offset=10")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) <= 5  # Should not return more than limit
    
    def test_nonexistent_endpoint(self):
        """Test a non-existent endpoint."""
        response = client.get("/nonexistent")
        assert response.status_code == status.HTTP_404_NOT_FOUND

class TestModelIntegration:
    """Test cases for model integration with the API."""
    
    def test_model_loading(self):
        """Test if the model loads correctly."""
        # This test assumes the model files exist in the expected location
        model = FloodPredictionModel()
        assert model.load() is True, "Failed to load the model"
    
    def test_prediction_workflow(self):
        """Test the complete prediction workflow."""
        # Initialize and load model
        model = FloodPredictionModel()
        assert model.load() is True
        
        # Generate test data
        test_data = generate_test_data_points(24)
        
        # Convert to DataFrame for model input
        import pandas as pd
        df = pd.DataFrame(test_data)
        
        # Test model prediction
        try:
            # This is a simplified test - in practice, you'd need to prepare the data
            # according to what your model expects
            X = df[['rainfall', 'water_level', 'temperature', 'humidity', 'wind_speed']].values
            predictions = model.predict(X.reshape(1, -1, 5))  # Reshape for LSTM
            
            # Basic validation of predictions
            assert predictions.shape == (1, 24)  # batch_size=1, prediction_horizon=24
            assert np.all(predictions >= 0) and np.all(predictions <= 1)
            
        except Exception as e:
            pytest.fail(f"Prediction failed with error: {str(e)}")

# Fixture for testing with a test client
@pytest.fixture(scope="module")
def test_app():
    """Create a test client for the FastAPI app."""
    with TestClient(app) as test_client:
        yield test_client

# Run tests
if __name__ == "__main__":
    pytest.main(["-v", "test_api.py"])
