from typing import List

from pydantic import BaseModel, Field, field_validator

from utils.risk import DEFAULT_THRESHOLD_CM


class RiskRequest(BaseModel):
    distances_cm: List[float] = Field(
        ...,
        min_length=3,
        max_length=3,
        description="Three ultrasonic distance readings in cm.",
    )
    threshold: float = Field(
        DEFAULT_THRESHOLD_CM,
        gt=0,
        description="Alert threshold in cm (default 50).",
    )

    @field_validator("distances_cm")
    @classmethod
    def distances_must_be_non_negative(cls, value):
        if any(distance < 0 for distance in value):
            raise ValueError("distance readings must be non-negative")
        return value


class RiskResponse(BaseModel):
    level: str
    threshold: float
