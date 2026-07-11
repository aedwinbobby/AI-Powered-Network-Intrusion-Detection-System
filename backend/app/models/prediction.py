"""
Prediction Log ORM model for storing all prediction history.
"""

from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from backend.app.database import Base


class PredictionLog(Base):
    __tablename__ = "prediction_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    prediction = Column(String(50), nullable=False)
    attack_type = Column(String(100), nullable=False)
    confidence = Column(Float, nullable=False)
    attack_probability = Column(Float, nullable=False)
    model_used = Column(String(100), nullable=True)
    inference_time_ms = Column(Float, nullable=True)
    features = Column(Text, nullable=True)  # JSON string of input features
    source_ip = Column(String(45), nullable=True)
    dest_ip = Column(String(45), nullable=True)
    protocol = Column(String(20), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f"<PredictionLog(id={self.id}, prediction='{self.prediction}', confidence={self.confidence})>"
