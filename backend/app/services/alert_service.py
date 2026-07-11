"""
Alert Service: creates and retrieves alert records.
"""

import json
import math
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import and_, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.alert import Alert
from backend.app.schemas.alert import AlertResponse, AlertsListResponse
from backend.app.utils.constants import MITRE_ATTACK_MAP
from backend.app.utils.logger import get_logger

logger = get_logger(__name__)


async def create_alert(
    db: AsyncSession,
    attack_type: str,
    attack_category: str,
    severity: str,
    confidence: float,
    source_ip: str = None,
    dest_ip: str = None,
    source_port: int = None,
    dest_port: int = None,
    protocol: str = None,
    details: dict = None,
) -> Alert:
    """Create a new alert in the database."""
    mitre = MITRE_ATTACK_MAP.get(attack_category, {})

    alert = Alert(
        attack_type=attack_type,
        attack_category=attack_category,
        severity=severity,
        confidence=confidence,
        source_ip=source_ip,
        dest_ip=dest_ip,
        source_port=source_port,
        dest_port=dest_port,
        protocol=protocol,
        details=json.dumps(details) if details else None,
        mitre_technique=mitre.get("technique_id"),
    )

    db.add(alert)
    await db.commit()
    await db.refresh(alert)

    return alert


async def get_alerts(
    db: AsyncSession,
    page: int = 1,
    limit: int = 20,
    severity: Optional[str] = None,
    attack_type: Optional[str] = None,
    search: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> AlertsListResponse:
    """Get paginated alerts with filters."""
    query = select(Alert)
    count_query = select(func.count(Alert.id))

    # Apply filters
    filters = []
    if severity:
        filters.append(Alert.severity == severity)
    if attack_type:
        filters.append(Alert.attack_type == attack_type)
    if start_date:
        filters.append(Alert.timestamp >= start_date)
    if end_date:
        filters.append(Alert.timestamp <= end_date)
    if search:
        filters.append(
            (Alert.attack_type.ilike(f"%{search}%")) |
            (Alert.source_ip.ilike(f"%{search}%")) |
            (Alert.dest_ip.ilike(f"%{search}%"))
        )

    if filters:
        query = query.where(and_(*filters))
        count_query = count_query.where(and_(*filters))

    # Get total count
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Apply pagination and ordering
    offset = (page - 1) * limit
    query = query.order_by(desc(Alert.timestamp)).offset(offset).limit(limit)

    result = await db.execute(query)
    alerts = result.scalars().all()

    return AlertsListResponse(
        alerts=[AlertResponse.model_validate(a) for a in alerts],
        total=total,
        page=page,
        limit=limit,
        total_pages=math.ceil(total / limit) if limit > 0 else 0,
    )


async def get_threats_today(db: AsyncSession) -> int:
    """Count threats detected today."""
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    result = await db.execute(
        select(func.count(Alert.id)).where(
            and_(Alert.timestamp >= today, Alert.attack_category != "Normal")
        )
    )
    return result.scalar() or 0


async def get_high_risk_count(db: AsyncSession) -> int:
    """Count unresolved critical/high severity alerts."""
    result = await db.execute(
        select(func.count(Alert.id)).where(
            and_(
                Alert.severity.in_(["critical", "high"]),
                Alert.is_resolved == False,
            )
        )
    )
    return result.scalar() or 0
