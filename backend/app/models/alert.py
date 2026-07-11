"""
Alert ORM model for storing detected threats.
"""

from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text

from backend.app.database import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    attack_type = Column(String(100), nullable=False, index=True)
    attack_category = Column(String(50), nullable=False, index=True)
    severity = Column(String(20), nullable=False, index=True)  # critical, high, medium, low, info
    confidence = Column(Float, nullable=False)
    source_ip = Column(String(45), nullable=True)
    dest_ip = Column(String(45), nullable=True)
    source_port = Column(Integer, nullable=True)
    dest_port = Column(Integer, nullable=True)
    protocol = Column(String(20), nullable=True)
    is_resolved = Column(Boolean, default=False)
    details = Column(Text, nullable=True)  # JSON string with additional info
    mitre_technique = Column(String(20), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f"<Alert(id={self.id}, type='{self.attack_type}', severity='{self.severity}')>"
