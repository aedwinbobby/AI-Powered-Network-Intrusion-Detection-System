"""
Statistics and metrics API endpoints.
"""

import json
from pathlib import Path

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import settings
from backend.app.database import get_db
from backend.app.schemas.statistics import StatisticsResponse
from backend.app.services.statistics_service import get_statistics

router = APIRouter(prefix="/api", tags=["Statistics"])


@router.get("/statistics", response_model=StatisticsResponse)
async def statistics(db: AsyncSession = Depends(get_db)):
    """Get dashboard statistics."""
    return await get_statistics(db)


@router.get("/metrics")
async def model_metrics():
    """Get ML model performance metrics."""
    metrics_path = Path(settings.METRICS_PATH)
    if not metrics_path.is_absolute():
        metrics_path = Path.cwd() / metrics_path

    if not metrics_path.exists():
        return {"error": "No metrics available. Train the model first."}

    with open(metrics_path) as f:
        return json.load(f)
