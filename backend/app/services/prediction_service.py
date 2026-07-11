"""
Prediction Service: loads the trained ML model and performs inference.
"""

import json
import time
from pathlib import Path
from typing import Optional

import joblib
import numpy as np

from backend.app.config import settings
from backend.app.utils.constants import CATEGORY_TO_ATTACK_TYPES, SEVERITY_LEVELS
from backend.app.utils.logger import get_logger

logger = get_logger(__name__)


class PredictionService:
    """Singleton-style service for ML model inference."""

    def __init__(self):
        self.model = None
        self.scaler = None
        self.label_encoders = None
        self.target_encoder = None
        self.feature_columns = None
        self.class_names = None
        self.model_name = "Unknown"
        self._loaded = False

    def load_model(self):
        """Load the trained model, scaler, and encoders from disk."""
        try:
            project_root = Path(settings.MODEL_PATH).resolve().parent.parent.parent
            saved_dir = Path(settings.MODEL_PATH).resolve().parent

            # If paths are relative, resolve from project root
            model_path = Path(settings.MODEL_PATH)
            if not model_path.is_absolute():
                model_path = Path.cwd() / model_path

            scaler_path = Path(settings.SCALER_PATH)
            if not scaler_path.is_absolute():
                scaler_path = Path.cwd() / scaler_path

            encoder_path = Path(settings.ENCODER_PATH)
            if not encoder_path.is_absolute():
                encoder_path = Path.cwd() / encoder_path

            # Load model
            if model_path.exists():
                self.model = joblib.load(model_path)
                logger.info(f"Loaded model from {model_path}")
            else:
                logger.warning(f"Model not found at {model_path}. Run training first.")
                return False

            # Load scaler
            if scaler_path.exists():
                self.scaler = joblib.load(scaler_path)
                logger.info("Loaded scaler")

            # Load label encoders
            if encoder_path.exists():
                self.label_encoders = joblib.load(encoder_path)
                logger.info("Loaded label encoders")

            # Load target encoder
            target_enc_path = model_path.parent / "target_encoder.joblib"
            if target_enc_path.exists():
                self.target_encoder = joblib.load(target_enc_path)
                self.class_names = list(self.target_encoder.classes_)
                logger.info(f"Classes: {self.class_names}")

            # Load feature columns
            feature_path = Path(settings.FEATURE_COLUMNS_PATH)
            if not feature_path.is_absolute():
                feature_path = Path.cwd() / feature_path

            if feature_path.exists():
                with open(feature_path) as f:
                    info = json.load(f)
                self.feature_columns = info.get("feature_columns", [])
                logger.info(f"Loaded {len(self.feature_columns)} feature columns")

            # Load metrics for model name
            metrics_path = Path(settings.METRICS_PATH)
            if not metrics_path.is_absolute():
                metrics_path = Path.cwd() / metrics_path

            if metrics_path.exists():
                with open(metrics_path) as f:
                    metrics = json.load(f)
                self.model_name = metrics.get("model_name", "Unknown")

            self._loaded = True
            logger.info(f"Prediction service ready. Model: {self.model_name}")
            return True

        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            return False

    @property
    def is_loaded(self) -> bool:
        return self._loaded and self.model is not None

    def predict(self, features: dict) -> dict:
        """
        Run prediction on a single sample.

        Args:
            features: Dictionary of feature_name: value pairs.

        Returns:
            Dictionary with prediction, confidence, attack_type, severity, etc.
        """
        if not self.is_loaded:
            raise RuntimeError("Model not loaded. Run training first.")

        start_time = time.time()

        # Build feature vector in correct column order
        feature_vector = []
        for col in self.feature_columns:
            val = features.get(col, 0)
            # Handle categorical encoding
            if col in self.label_encoders and isinstance(val, str):
                try:
                    val = self.label_encoders[col].transform([val])[0]
                except (ValueError, KeyError):
                    val = 0
            feature_vector.append(float(val))

        X = np.array([feature_vector])

        # Scale features
        if self.scaler is not None:
            X = self.scaler.transform(X)

        # Predict
        prediction_idx = int(self.model.predict(X)[0])

        # Get probabilities
        try:
            probas = self.model.predict_proba(X)[0]
            confidence = float(np.max(probas))
            attack_probability = float(1.0 - probas[self.class_names.index("Normal")]) if "Normal" in self.class_names else float(np.max(probas))
        except (AttributeError, ValueError):
            confidence = 0.85
            attack_probability = 0.0 if prediction_idx == 0 else 0.85

        # Decode prediction
        if self.target_encoder is not None:
            attack_category = self.target_encoder.inverse_transform([prediction_idx])[0]
        else:
            attack_category = str(prediction_idx)

        # Map to user-friendly attack type
        is_attack = attack_category != "Normal"
        prediction_label = "Attack" if is_attack else "Normal"

        # Pick a specific attack type from the category
        attack_types = CATEGORY_TO_ATTACK_TYPES.get(attack_category, [attack_category])
        attack_type = attack_types[0] if attack_types else attack_category

        # Determine severity
        severity = SEVERITY_LEVELS.get(attack_category, "medium")

        inference_time = (time.time() - start_time) * 1000  # ms

        return {
            "prediction": prediction_label,
            "attack_type": attack_type,
            "attack_category": attack_category,
            "confidence": round(confidence, 4),
            "attack_probability": round(attack_probability, 4),
            "severity": severity,
            "inference_time_ms": round(inference_time, 2),
            "model_used": self.model_name,
        }


# Singleton instance
prediction_service = PredictionService()
