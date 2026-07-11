"""
LightGBM model trainer.
Optional — only used if lightgbm package is installed.
"""

import numpy as np

from backend.app.utils.logger import get_logger

logger = get_logger(__name__)


def is_available() -> bool:
    """Check if LightGBM is installed."""
    try:
        import lightgbm  # noqa: F401
        return True
    except ImportError:
        return False


def train_lightgbm(
    X_train: np.ndarray,
    y_train: np.ndarray,
    n_estimators: int = 200,
    max_depth: int = -1,
    learning_rate: float = 0.1,
    random_state: int = 42,
):
    """
    Train a LightGBM classifier.

    Args:
        X_train: Training features (scaled).
        y_train: Training labels.
        n_estimators: Number of boosting rounds.
        max_depth: Maximum tree depth (-1 = no limit).
        learning_rate: Boosting learning rate.
        random_state: Random seed.

    Returns:
        Trained LGBMClassifier.
    """
    if not is_available():
        logger.warning("LightGBM not installed. Skipping.")
        return None

    from lightgbm import LGBMClassifier

    logger.info(
        f"Training LightGBM: n_estimators={n_estimators}, "
        f"max_depth={max_depth}, lr={learning_rate}"
    )

    n_classes = len(np.unique(y_train))
    objective = "multiclass" if n_classes > 2 else "binary"

    model = LGBMClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        learning_rate=learning_rate,
        objective=objective,
        num_class=n_classes if n_classes > 2 else None,
        class_weight="balanced",
        random_state=random_state,
        n_jobs=-1,
        verbose=-1,
    )

    model.fit(X_train, y_train)

    train_accuracy = model.score(X_train, y_train)
    logger.info(f"LightGBM training accuracy: {train_accuracy:.4f}")

    return model
