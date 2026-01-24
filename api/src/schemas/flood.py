from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, validator

class FloodDataPoint(BaseModel):
    """Schema for a single flood data point."""
    timestamp: datetime
    location: str = Field(..., description="Location identifier or coordinates")
    rainfall: float = Field(..., ge=0, description="Rainfall in mm")
    water_level: float = Field(..., ge=0, description="Water level in meters")
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: float = Field(..., ge=0, le=100, description="Humidity percentage")
    wind_speed: float = Field(..., ge=0, description="Wind speed in km/h")
    soil_moisture: float = Field(..., ge=0, le=1, description="Soil moisture (0-1)")

class PredictionRequest(BaseModel):
    """Schema for flood prediction request."""
    data: List[FloodDataPoint]
    prediction_horizon: int = Field(
        24, 
        ge=1, 
        le=72, 
        description="Number of hours to predict ahead"
    )

class PredictionResponse(BaseModel):
    """Schema for flood prediction response."""
    predictions: List[dict]
    risk_level: str
    confidence: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    model_version: str

class HealthCheck(BaseModel):
    """Health check response schema."""
    status: str
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    dependencies: dict

class ErrorResponse(BaseModel):
    """Error response schema."""
    error: str
    details: Optional[dict] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
