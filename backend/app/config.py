"""
Application configuration using pydantic-settings.
All values are loaded from environment variables or .env file.
"""

from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration for the NIDS backend."""

    # --- App ---
    APP_NAME: str = "AI-Powered NIDS"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000

    # --- Auth / JWT ---
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    # --- Database ---
    DATABASE_URL: str = "sqlite+aiosqlite:///./nids.db"

    # --- ML Model Paths ---
    MODEL_PATH: str = "backend/ml/saved_models/best_model.joblib"
    SCALER_PATH: str = "backend/ml/saved_models/scaler.joblib"
    ENCODER_PATH: str = "backend/ml/saved_models/label_encoders.joblib"
    FEATURE_COLUMNS_PATH: str = "backend/ml/saved_models/feature_columns.json"
    METRICS_PATH: str = "backend/ml/saved_models/metrics.json"

    # --- Traffic Simulator ---
    SIMULATOR_ENABLED: bool = False
    SIMULATOR_INTERVAL_SECONDS: float = 3.0
    ATTACK_RATIO: float = 0.3

    # --- CORS ---
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://localhost:80",
        "http://localhost",
    ]

    # --- Default Admin ---
    DEFAULT_ADMIN_USERNAME: str = "admin"
    DEFAULT_ADMIN_PASSWORD: str = "admin123"
    DEFAULT_ADMIN_EMAIL: str = "admin@nids.local"

    @property
    def project_root(self) -> Path:
        """Return the project root directory."""
        return Path(__file__).resolve().parent.parent.parent

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"


settings = Settings()
