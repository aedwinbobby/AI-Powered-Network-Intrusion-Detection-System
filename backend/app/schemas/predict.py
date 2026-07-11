"""
Prediction Pydantic schemas.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    """Request body for /predict endpoint."""
    features: dict = Field(
        ...,
        description="Dictionary of feature_name: value pairs (41 NSL-KDD features)"
    )
    source_ip: Optional[str] = Field(default=None)
    dest_ip: Optional[str] = Field(default=None)
    protocol: Optional[str] = Field(default=None)


class PredictionResponse(BaseModel):
    """Response from /predict endpoint."""
    prediction: str  # "Normal" or "Attack"
    attack_type: str  # Specific attack category
    confidence: float  # 0.0 - 1.0
    attack_probability: float  # 0.0 - 1.0
    severity: str  # critical, high, medium, low, info
    risk_level: str  # Critical, High, Medium, Low
    timestamp: datetime
    inference_time_ms: float
    insight: Optional["AIInsight"] = None


class AIInsight(BaseModel):
    """AI-generated analysis of a prediction."""
    summary: str
    risk_level: str
    recommended_actions: list[str]
    mitre_technique_id: str
    mitre_technique_name: str
    mitre_tactic: str
    mitre_url: str
    mitigation_steps: list[str]


class PredictionLogResponse(BaseModel):
    """Prediction log entry for history."""
    id: int
    prediction: str
    attack_type: str
    confidence: float
    attack_probability: float
    model_used: Optional[str]
    inference_time_ms: Optional[float]
    source_ip: Optional[str]
    dest_ip: Optional[str]
    protocol: Optional[str]
    timestamp: datetime

    class Config:
        from_attributes = True


# Resolve forward reference
PredictionResponse.model_rebuild()
