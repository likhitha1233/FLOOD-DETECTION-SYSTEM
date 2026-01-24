from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
import enum
from database import Base

class PredictionStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class RiskLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(Enum(PredictionStatus), default=PredictionStatus.PENDING, nullable=False)
    risk_level = Column(Enum(RiskLevel), nullable=True)
    confidence = Column(Float, nullable=True)  # 0.0 to 1.0
    location = Column(String, nullable=False)  # Could be a geolocation point
    prediction_data = Column(JSON, nullable=True)  # Raw prediction data
    metadata = Column(JSON, nullable=True)  # Additional metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    predicted_for = Column(DateTime, nullable=False)  # When this prediction is for

    # Relationships
    user = relationship("User", back_populates="predictions")

    def __repr__(self):
        return f"<Prediction {self.id} - {self.status} ({self.risk_level or 'N/A'})>"

class PredictionResult(Base):
    __tablename__ = "prediction_results"

    id = Column(Integer, primary_key=True, index=True)
    prediction_id = Column(Integer, ForeignKey("predictions.id"), nullable=False)
    timestamp = Column(DateTime, nullable=False, index=True)
    risk_score = Column(Float, nullable=False)  # 0.0 to 1.0
    water_level = Column(Float, nullable=True)  # Predicted water level
    rainfall = Column(Float, nullable=True)     # Predicted rainfall
    metadata = Column(JSON, nullable=True)      # Additional prediction results

    # Relationships
    prediction = relationship("Prediction", backref="results")

    def __repr__(self):
        return f"<PredictionResult {self.prediction_id} - {self.timestamp} (Risk: {self.risk_score:.2f})>"
