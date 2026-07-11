"""
FastAPI Application Entry Point.

Initializes the app, registers routes, middleware, and background tasks.
The traffic simulator runs as a background task to generate live demo data.
"""

import asyncio
import json
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.config import settings
from backend.app.database import init_db, async_session
from backend.app.core.middleware import RequestLoggingMiddleware
from backend.app.services.prediction_service import prediction_service
from backend.app.services.auth_service import create_default_admin
from backend.app.services.traffic_simulator import generate_traffic_sample
from backend.app.models.prediction import PredictionLog
from backend.app.services.alert_service import create_alert
from backend.app.api.websocket import manager
from backend.app.utils.logger import get_logger

# Import all models so Base.metadata knows about them
from backend.app.models.user import User  # noqa: F401
from backend.app.models.alert import Alert  # noqa: F401
from backend.app.models.prediction import PredictionLog  # noqa: F401
from backend.app.models.audit import AuditLog  # noqa: F401

# Import routers
from backend.app.api import auth, predict, alerts, statistics, history, upload, health, users, websocket

logger = get_logger(__name__)


async def run_traffic_simulator():
    """Background task: generate simulated traffic and run predictions."""
    logger.info("Traffic simulator started")
    await asyncio.sleep(5)  # Wait for startup

    while True:
        try:
            if not prediction_service.is_loaded:
                await asyncio.sleep(10)
                continue

            sample = generate_traffic_sample()
            result = prediction_service.predict(sample["features"])

            # Save to database
            async with async_session() as db:
                log = PredictionLog(
                    prediction=result["prediction"],
                    attack_type=result["attack_type"],
                    confidence=result["confidence"],
                    attack_probability=result["attack_probability"],
                    model_used=result["model_used"],
                    inference_time_ms=result["inference_time_ms"],
                    features=json.dumps(sample["features"]),
                    source_ip=sample["source_ip"],
                    dest_ip=sample["dest_ip"],
                    protocol=sample["protocol"],
                )
                db.add(log)
                await db.commit()

                if result["prediction"] == "Attack":
                    alert = await create_alert(
                        db=db,
                        attack_type=result["attack_type"],
                        attack_category=result["attack_category"],
                        severity=result["severity"],
                        confidence=result["confidence"],
                        source_ip=sample["source_ip"],
                        dest_ip=sample["dest_ip"],
                        protocol=sample["protocol"],
                    )

                    await manager.broadcast({
                        "type": "alert",
                        "data": {
                            "id": alert.id,
                            "attack_type": result["attack_type"],
                            "severity": result["severity"],
                            "confidence": result["confidence"],
                            "source_ip": sample["source_ip"],
                            "timestamp": datetime.utcnow().isoformat(),
                        },
                    })

                # Broadcast traffic update
                await manager.broadcast({
                    "type": "traffic",
                    "data": {
                        "prediction": result["prediction"],
                        "attack_type": result["attack_type"],
                        "confidence": result["confidence"],
                        "source_ip": sample["source_ip"],
                        "dest_ip": sample["dest_ip"],
                        "protocol": sample["protocol"],
                        "timestamp": datetime.utcnow().isoformat(),
                    },
                })

        except Exception as e:
            logger.error(f"Simulator error: {e}")

        await asyncio.sleep(settings.SIMULATOR_INTERVAL_SECONDS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    # --- Startup ---
    logger.info("=" * 50)
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info("=" * 50)

    # Initialize database
    await init_db()

    # Create default admin user
    async with async_session() as db:
        await create_default_admin(db)

    # Load ML model
    model_loaded = prediction_service.load_model()
    if model_loaded:
        logger.info("ML model loaded successfully")
    else:
        logger.warning("ML model not found. Run: python -m backend.ml.train")

    # Start traffic simulator
    simulator_task = None
    if settings.SIMULATOR_ENABLED and model_loaded:
        simulator_task = asyncio.create_task(run_traffic_simulator())
        logger.info("Traffic simulator enabled")

    logger.info(f"Server ready at http://{settings.BACKEND_HOST}:{settings.BACKEND_PORT}")

    yield

    # --- Shutdown ---
    if simulator_task:
        simulator_task.cancel()
    logger.info("Application shutdown complete")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-Powered Network Intrusion Detection System with ML-based threat detection",
    lifespan=lifespan,
)

# --- Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestLoggingMiddleware)

# --- Register Routers ---
app.include_router(auth.router)
app.include_router(predict.router)
app.include_router(alerts.router)
app.include_router(statistics.router)
app.include_router(history.router)
app.include_router(upload.router)
app.include_router(health.router)
app.include_router(users.router)
app.include_router(websocket.router)

# --- Mount Static Files for ML Evaluation Plots ---
from fastapi.staticfiles import StaticFiles
import os
saved_models_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ml", "saved_models")
app.mount("/static", StaticFiles(directory=saved_models_dir), name="static")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }
