"""
Alert Pydantic schemas.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class AlertResponse(BaseModel):
    id: int
    attack_type: str
    attack_category: str
    severity: str
    confidence: float
    source_ip: Optional[str]
    dest_ip: Optional[str]
    source_port: Optional[int]
    dest_port: Optional[int]
    protocol: Optional[str]
    is_resolved: bool
    details: Optional[str]
    mitre_technique: Optional[str]
    timestamp: datetime

    class Config:
        from_attributes = True


class AlertsListResponse(BaseModel):
    alerts: list[AlertResponse]
    total: int
    page: int
    limit: int
    total_pages: int
