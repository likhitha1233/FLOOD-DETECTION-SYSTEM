from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum
from database import Base

class SensorStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    OFFLINE = "offline"

class SensorType(str, enum.Enum):
    WATER_LEVEL = "water_level"
    RAINFALL = "rainfall"
    HUMIDITY = "humidity"
    TEMPERATURE = "temperature"
    WIND_SPEED = "wind_speed"
    SOIL_MOISTURE = "soil_moisture"

class Sensor(Base):
    __tablename__ = "sensors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    description = Column(String, nullable=True)
    location = Column(String, nullable=False)  # Could be a geolocation point
    sensor_type = Column(Enum(SensorType), nullable=False)
    status = Column(Enum(SensorStatus), default=SensorStatus.ACTIVE)
    api_key = Column(String, unique=True, nullable=False, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner = relationship("User", back_populates="sensors")
    readings = relationship("SensorReading", back_populates="sensor")

    def __repr__(self):
        return f"<Sensor {self.name} ({self.sensor_type})>"

class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)
    sensor_id = Column(Integer, ForeignKey("sensors.id"), nullable=False)
    value = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    metadata = Column(String, nullable=True)  # JSON string for additional data

    # Relationships
    sensor = relationship("Sensor", back_populates="readings")

    def __repr__(self):
        return f"<SensorReading {self.sensor_id} - {self.value} at {self.timestamp}>"
