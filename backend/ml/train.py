"""
Main Training Orchestrator.

Run with: python -m backend.ml.train

Executes the complete ML pipeline:
1. Load NSL-KDD dataset
2. Preprocess and encode features
3. Normalize and engineer features
4. Train all available models
5. Evaluate and compare
6. Select and save the best model
7. Generate visualizations
"""

import json
import sys
import time
from pathlib import Path

# Ensure project root is in path
project_root = str(Path(__file__).resolve().parent.parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.app.utils.logger import get_logger
from backend.ml.data_loader import load_and_preprocess
from backend.ml.evaluation import (
    compare_models,
    evaluate_model,
    generate_confusion_matrix,
    generate_feature_importance_plot,
    generate_roc_curve,
)
from backend.ml.feature_engineering import engineer_features
from backend.ml.model_selector import save_best_model, select_best_model
from backend.ml.models.lightgbm_model import is_available as lgb_available
from backend.ml.models.lightgbm_model import train_lightgbm
from backend.ml.models.neural_network import is_available as torch_available
from backend.ml.models.neural_network import train_neural_network
from backend.ml.models.random_forest import train_random_forest
from backend.ml.models.xgboost_model import is_available as xgb_available
from backend.ml.models.xgboost_model import train_xgboost

logger = get_logger(__name__)

SAVED_MODELS_DIR = Path(__file__).resolve().parent / "saved_models"


def train_all_models():
    """Execute the complete training pipeline."""

    start_time = time.time()

    logger.info("=" * 70)
    logger.info("AI-POWERED NETWORK INTRUSION DETECTION SYSTEM")
    logger.info("Model Training Pipeline")
    logger.info("=" * 70)

    # =========================================================================
    # Step 1: Load and preprocess data
    # =========================================================================
    data = load_and_preprocess()
    X_train = data["X_train"]
    X_test = data["X_test"]
    y_train = data["y_train"]
    y_test = data["y_test"]
    feature_columns = data["feature_columns"]

    # Load class names
    with open(SAVED_MODELS_DIR / "feature_columns.json") as f:
        feature_info = json.load(f)
    class_names = feature_info["target_classes"]

    # =========================================================================
    # Step 2: Feature engineering
    # =========================================================================
    features = engineer_features(X_train, X_test, y_train, feature_columns)
    X_train_scaled = features["X_train"]
    X_test_scaled = features["X_test"]
    importance = features["feature_importance"]

    # =========================================================================
    # Step 3: Train all available models
    # =========================================================================
    models = {}
    results = []

    # --- Random Forest (always) ---
    logger.info("\n" + "-" * 50)
    rf_model = train_random_forest(X_train_scaled, y_train.values)
    models["Random Forest"] = rf_model
    rf_metrics = evaluate_model(rf_model, X_test_scaled, y_test.values, "Random Forest", class_names)
    results.append(rf_metrics)
    generate_confusion_matrix(rf_model, X_test_scaled, y_test.values, "Random Forest", class_names)
    generate_roc_curve(rf_model, X_test_scaled, y_test.values, "Random Forest", class_names)

    # --- XGBoost (optional) ---
    if xgb_available():
        logger.info("\n" + "-" * 50)
        xgb_model = train_xgboost(X_train_scaled, y_train.values)
        if xgb_model:
            models["XGBoost"] = xgb_model
            xgb_metrics = evaluate_model(xgb_model, X_test_scaled, y_test.values, "XGBoost", class_names)
            results.append(xgb_metrics)
            generate_confusion_matrix(xgb_model, X_test_scaled, y_test.values, "XGBoost", class_names)
            generate_roc_curve(xgb_model, X_test_scaled, y_test.values, "XGBoost", class_names)
    else:
        logger.info("XGBoost not available — skipping")

    # --- LightGBM (optional) ---
    if lgb_available():
        logger.info("\n" + "-" * 50)
        lgb_model = train_lightgbm(X_train_scaled, y_train.values)
        if lgb_model:
            models["LightGBM"] = lgb_model
            lgb_metrics = evaluate_model(lgb_model, X_test_scaled, y_test.values, "LightGBM", class_names)
            results.append(lgb_metrics)
            generate_confusion_matrix(lgb_model, X_test_scaled, y_test.values, "LightGBM", class_names)
    else:
        logger.info("LightGBM not available — skipping")

    # --- Neural Network (optional) ---
    if torch_available():
        logger.info("\n" + "-" * 50)
        nn_model = train_neural_network(X_train_scaled, y_train.values)
        if nn_model:
            models["Neural Network"] = nn_model
            nn_metrics = evaluate_model(nn_model, X_test_scaled, y_test.values, "Neural Network", class_names)
            results.append(nn_metrics)
            generate_confusion_matrix(nn_model, X_test_scaled, y_test.values, "Neural Network", class_names)
    else:
        logger.info("PyTorch not available — skipping Neural Network")

    # =========================================================================
    # Step 4: Compare and select best model
    # =========================================================================
    compare_models(results)

    best_name, best_model, best_metrics = select_best_model(models, results)
    save_best_model(best_model, best_name, best_metrics)

    # =========================================================================
    # Step 5: Generate feature importance plot
    # =========================================================================
    generate_feature_importance_plot(importance["importance_scores"])

    # =========================================================================
    # Summary
    # =========================================================================
    elapsed = time.time() - start_time
    logger.info("\n" + "=" * 70)
    logger.info("TRAINING COMPLETE")
    logger.info(f"Best Model: {best_name}")
    logger.info(f"F1 Score: {best_metrics['f1_score']:.4f}")
    logger.info(f"Accuracy: {best_metrics['accuracy']:.4f}")
    logger.info(f"Total Time: {elapsed:.1f} seconds")
    logger.info(f"Models saved to: {SAVED_MODELS_DIR}")
    logger.info("=" * 70)

    return best_name, best_model, best_metrics


if __name__ == "__main__":
    train_all_models()
