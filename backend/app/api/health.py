"""
Health check endpoint.
"""

from datetime import datetime

from fastapi import APIRouter

from backend.app.api.websocket import manager
from backend.app.services.prediction_service import prediction_service

router = APIRouter(prefix="/api", tags=["Health"])


@router.get("/health")
async def health_check():
    """System health check."""
    return {
        "status": "healthy",
        "model_loaded": prediction_service.is_loaded,
        "model_name": prediction_service.model_name if prediction_service.is_loaded else None,
        "websocket_clients": manager.client_count,
        "timestamp": datetime.utcnow().isoformat(),
    }
