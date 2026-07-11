"""
Random Forest model trainer.
Primary model — always available via scikit-learn.
"""

import numpy as np
from sklearn.ensemble import RandomForestClassifier

from backend.app.utils.logger import get_logger

logger = get_logger(__name__)


def train_random_forest(
    X_train: np.ndarray,
    y_train: np.ndarray,
    n_estimators: int = 200,
    max_depth: int = None,
    random_state: int = 42,
) -> RandomForestClassifier:
    """
    Train a Random Forest classifier.

    Args:
        X_train: Training features (scaled).
        y_train: Training labels.
        n_estimators: Number of trees.
        max_depth: Maximum tree depth (None = unlimited).
        random_state: Random seed for reproducibility.

    Returns:
        Trained RandomForestClassifier.
    """
    logger.info(
        f"Training Random Forest: n_estimators={n_estimators}, "
        f"max_depth={max_depth}"
    )

    model = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        min_samples_split=5,
        min_samples_leaf=2,
        max_features="sqrt",
        class_weight="balanced",
        random_state=random_state,
        n_jobs=-1,
        verbose=0,
    )

    model.fit(X_train, y_train)

    train_accuracy = model.score(X_train, y_train)
    logger.info(f"Random Forest training accuracy: {train_accuracy:.4f}")

    return model
