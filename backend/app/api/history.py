"""
History API endpoint for prediction logs.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from backend.app.database import get_db
from backend.app.models.prediction import PredictionLog
from backend.app.schemas.predict import PredictionLogResponse

router = APIRouter(prefix="/api", tags=["History"])


@router.get("/history")
async def get_history(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get prediction history with pagination."""
    offset = (page - 1) * limit

    total_result = await db.execute(select(func.count(PredictionLog.id)))
    total = total_result.scalar() or 0

    result = await db.execute(
        select(PredictionLog)
        .order_by(desc(PredictionLog.timestamp))
        .offset(offset).limit(limit)
    )
    logs = result.scalars().all()

    import math
    return {
        "logs": [PredictionLogResponse.model_validate(l) for l in logs],
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": math.ceil(total / limit) if limit > 0 else 0,
    }
