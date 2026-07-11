"""
Statistics Pydantic schemas for dashboard data.
"""

from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_traffic: int
    active_connections: int
    threats_today: int
    high_risk_alerts: int
    ai_confidence: float
    detection_accuracy: float


class AttackDistribution(BaseModel):
    attack_type: str
    count: int
    percentage: float


class ProtocolDistribution(BaseModel):
    protocol: str
    count: int
    percentage: float


class TimeSeriesPoint(BaseModel):
    timestamp: str
    value: float
    label: str = ""


class HourlyRate(BaseModel):
    hour: int
    normal: int
    attack: int
    total: int


class DailyTrend(BaseModel):
    date: str
    normal: int
    attack: int
    total: int


class StatisticsResponse(BaseModel):
    dashboard: DashboardStats
    attack_distribution: list[AttackDistribution]
    protocol_distribution: list[ProtocolDistribution]
    hourly_rate: list[HourlyRate]
    daily_trends: list[DailyTrend]
    threat_timeline: list[TimeSeriesPoint]
    traffic_volume: list[TimeSeriesPoint]
