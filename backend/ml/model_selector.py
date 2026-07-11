"""
Model Selector.

Compares all trained models and automatically selects the best one
based on F1 score (macro average). Saves the winner to disk.
"""

import json
import os
from pathlib import Path

import joblib

from backend.app.utils.logger import get_logger

logger = get_logger(__name__)

SAVED_MODELS_DIR = Path(__file__).resolve().parent / "saved_models"


def select_best_model(
    models: dict,
    results: list[dict],
    metric: str = "f1_score",
) -> tuple:
    """
    Select the best model based on a specified metric.

    Args:
        models: Dict of {model_name: trained_model_object}.
        results: List of evaluation metric dictionaries.
        metric: Metric to use for selection (default: f1_score).

    Returns:
        Tuple of (best_model_name, best_model, best_metrics).
    """
    if not results:
        raise ValueError("No model results to compare")

    # Sort by the specified metric
    sorted_results = sorted(results, key=lambda x: x.get(metric, 0), reverse=True)
    best_result = sorted_results[0]
    best_name = best_result["model_name"]
    best_model = models[best_name]

    logger.info(
        f"Best model: {best_name} with {metric}={best_result[metric]:.4f}"
    )

    return best_name, best_model, best_result


def save_best_model(
    model,
    model_name: str,
    metrics: dict,
) -> str:
    """
    Save the best model and its metadata to disk.

    Args:
        model: Trained model object.
        model_name: Name of the model.
        metrics: Evaluation metrics dictionary.

    Returns:
        Path to the saved model file.
    """
    os.makedirs(SAVED_MODELS_DIR, exist_ok=True)

    # Save the model
    model_path = str(SAVED_MODELS_DIR / "best_model.joblib")
    joblib.dump(model, model_path)
    logger.info(f"Saved best model ({model_name}) to {model_path}")

    # Save metadata
    metadata = {
        "model_name": model_name,
        "metrics": {
            k: v for k, v in metrics.items()
            if k != "classification_report"
        },
        "classification_report": metrics.get("classification_report", {}),
    }

    metadata_path = str(SAVED_MODELS_DIR / "metrics.json")
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)

    logger.info(f"Saved model metadata to {metadata_path}")

    return model_path
