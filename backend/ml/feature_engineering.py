"""
Feature Engineering Module.

Handles feature normalization (StandardScaler) and feature importance-based
selection. Saves the scaler for inference reuse.
"""

import json
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.preprocessing import StandardScaler

from backend.app.utils.logger import get_logger

logger = get_logger(__name__)

SAVED_MODELS_DIR = Path(__file__).resolve().parent / "saved_models"


def normalize_features(
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    save_scaler: bool = True,
) -> tuple[np.ndarray, np.ndarray, StandardScaler]:
    """
    Apply StandardScaler normalization to features.

    Args:
        X_train: Training features DataFrame.
        X_test: Test features DataFrame.
        save_scaler: Whether to save the scaler for inference.

    Returns:
        Tuple of (X_train_scaled, X_test_scaled, scaler).
    """
    scaler = StandardScaler()

    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    if save_scaler:
        os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
        scaler_path = SAVED_MODELS_DIR / "scaler.joblib"
        joblib.dump(scaler, scaler_path)
        logger.info(f"Saved StandardScaler to {scaler_path}")

    logger.info(
        f"Normalized features: mean≈{X_train_scaled.mean():.4f}, "
        f"std≈{X_train_scaled.std():.4f}"
    )

    return X_train_scaled, X_test_scaled, scaler


def compute_feature_importance(
    X_train: np.ndarray,
    y_train: np.ndarray,
    feature_columns: list[str],
    top_k: int = 30,
) -> dict:
    """
    Compute feature importance using a quick Random Forest fit.

    Args:
        X_train: Scaled training features.
        y_train: Training labels.
        feature_columns: List of feature column names.
        top_k: Number of top features to highlight.

    Returns:
        Dictionary with importance scores and top features.
    """
    logger.info("Computing feature importance with Random Forest...")

    # Quick RF for feature importance
    rf = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        n_jobs=-1,
    )
    rf.fit(X_train, y_train)

    importances = rf.feature_importances_
    indices = np.argsort(importances)[::-1]

    top_features = []
    importance_dict = {}

    for i in range(min(top_k, len(feature_columns))):
        idx = indices[i]
        feature_name = feature_columns[idx]
        importance = float(importances[idx])
        top_features.append(feature_name)
        importance_dict[feature_name] = importance

    # Save feature importance
    os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
    with open(SAVED_MODELS_DIR / "feature_importance.json", "w") as f:
        json.dump(importance_dict, f, indent=2)

    logger.info(f"Top 10 features: {top_features[:10]}")

    return {
        "importance_scores": importance_dict,
        "top_features": top_features,
        "all_importances": importances,
        "sorted_indices": indices,
    }


def select_features(
    X_train: np.ndarray,
    X_test: np.ndarray,
    y_train: np.ndarray,
    feature_columns: list[str],
    k: int = 30,
) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """
    Select top-k features using ANOVA F-test.

    Args:
        X_train: Scaled training features.
        X_test: Scaled test features.
        y_train: Training labels.
        feature_columns: Feature column names.
        k: Number of features to select.

    Returns:
        Tuple of (X_train_selected, X_test_selected, selected_columns).
    """
    k = min(k, X_train.shape[1])

    selector = SelectKBest(f_classif, k=k)
    X_train_selected = selector.fit_transform(X_train, y_train)
    X_test_selected = selector.transform(X_test)

    # Get selected feature names
    selected_mask = selector.get_support()
    selected_columns = [
        col for col, selected in zip(feature_columns, selected_mask) if selected
    ]

    # Save selector
    os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
    joblib.dump(selector, SAVED_MODELS_DIR / "feature_selector.joblib")

    logger.info(
        f"Selected {k} features from {len(feature_columns)} total. "
        f"Kept: {selected_columns[:10]}..."
    )

    return X_train_selected, X_test_selected, selected_columns


def engineer_features(
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series,
    feature_columns: list[str],
    select_top_k: int = None,
) -> dict:
    """
    Complete feature engineering pipeline.

    Args:
        X_train: Raw training features.
        X_test: Raw test features.
        y_train: Training labels.
        feature_columns: Feature column names.
        select_top_k: If set, select top-k features. None = use all.

    Returns:
        Dictionary with processed features and metadata.
    """
    logger.info("=" * 60)
    logger.info("Starting feature engineering")
    logger.info("=" * 60)

    # Step 1: Normalize
    X_train_scaled, X_test_scaled, scaler = normalize_features(X_train, X_test)

    # Step 2: Compute feature importance
    importance = compute_feature_importance(
        X_train_scaled, y_train.values, feature_columns
    )

    # Step 3: Optional feature selection
    selected_columns = feature_columns
    if select_top_k and select_top_k < len(feature_columns):
        X_train_scaled, X_test_scaled, selected_columns = select_features(
            X_train_scaled, X_test_scaled, y_train.values,
            feature_columns, k=select_top_k,
        )

    result = {
        "X_train": X_train_scaled,
        "X_test": X_test_scaled,
        "scaler": scaler,
        "feature_importance": importance,
        "selected_columns": selected_columns,
    }

    logger.info("Feature engineering complete!")
    return result
