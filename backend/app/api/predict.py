"""
Prediction API endpoint.
"""

import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.websocket import manager
from backend.app.database import get_db
from backend.app.models.prediction import PredictionLog
from backend.app.schemas.predict import PredictionRequest, PredictionResponse
from backend.app.services.alert_service import create_alert
from backend.app.services.insight_service import generate_insight
from backend.app.services.prediction_service import prediction_service

router = APIRouter(prefix="/api", tags=["Prediction"])


@router.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest, db: AsyncSession = Depends(get_db)):
    """Run ML prediction on network traffic features."""
    if not prediction_service.is_loaded:
        raise HTTPException(status_code=503, detail="ML model not loaded. Run training first.")

    try:
        result = prediction_service.predict(request.features)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

    # Log prediction
    log = PredictionLog(
        prediction=result["prediction"],
        attack_type=result["attack_type"],
        confidence=result["confidence"],
        attack_probability=result["attack_probability"],
        model_used=result["model_used"],
        inference_time_ms=result["inference_time_ms"],
        features=json.dumps(request.features),
        source_ip=request.source_ip,
        dest_ip=request.dest_ip,
        protocol=request.protocol,
    )
    db.add(log)
    await db.commit()

    # Create alert if attack detected
    if result["prediction"] == "Attack":
        alert = await create_alert(
            db=db,
            attack_type=result["attack_type"],
            attack_category=result["attack_category"],
            severity=result["severity"],
            confidence=result["confidence"],
            source_ip=request.source_ip,
            dest_ip=request.dest_ip,
            protocol=request.protocol,
        )

        # Broadcast via WebSocket
        await manager.broadcast({
            "type": "alert",
            "data": {
                "id": alert.id,
                "attack_type": result["attack_type"],
                "severity": result["severity"],
                "confidence": result["confidence"],
                "source_ip": request.source_ip,
                "timestamp": datetime.utcnow().isoformat(),
            },
        })

    # Generate AI insight
    insight = generate_insight(
        attack_category=result["attack_category"],
        attack_type=result["attack_type"],
        confidence=result["confidence"],
        source_ip=request.source_ip,
    )

    # Broadcast traffic update
    await manager.broadcast({
        "type": "traffic",
        "data": {
            "prediction": result["prediction"],
            "attack_type": result["attack_type"],
            "confidence": result["confidence"],
            "source_ip": request.source_ip,
            "dest_ip": request.dest_ip,
            "protocol": request.protocol,
            "timestamp": datetime.utcnow().isoformat(),
        },
    })

    return PredictionResponse(
        prediction=result["prediction"],
        attack_type=result["attack_type"],
        confidence=result["confidence"],
        attack_probability=result["attack_probability"],
        severity=result["severity"],
        risk_level="Critical" if result["confidence"] >= 0.95 else "High" if result["confidence"] >= 0.85 else "Medium" if result["confidence"] >= 0.7 else "Low",
        timestamp=datetime.utcnow(),
        inference_time_ms=result["inference_time_ms"],
        insight=insight,
    )
