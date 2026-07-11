"""
XGBoost model trainer.
Optional — only used if xgboost package is installed.
"""

import numpy as np

from backend.app.utils.logger import get_logger

logger = get_logger(__name__)


def is_available() -> bool:
    """Check if XGBoost is installed."""
    try:
        import xgboost  # noqa: F401
        return True
    except ImportError:
        return False


def train_xgboost(
    X_train: np.ndarray,
    y_train: np.ndarray,
    n_estimators: int = 200,
    max_depth: int = 8,
    learning_rate: float = 0.1,
    random_state: int = 42,
):
    """
    Train an XGBoost classifier.

    Args:
        X_train: Training features (scaled).
        y_train: Training labels.
        n_estimators: Number of boosting rounds.
        max_depth: Maximum tree depth.
        learning_rate: Boosting learning rate.
        random_state: Random seed.

    Returns:
        Trained XGBClassifier.
    """
    if not is_available():
        logger.warning("XGBoost not installed. Skipping.")
        return None

    from xgboost import XGBClassifier

    logger.info(
        f"Training XGBoost: n_estimators={n_estimators}, "
        f"max_depth={max_depth}, lr={learning_rate}"
    )

    n_classes = len(np.unique(y_train))
    objective = "multi:softprob" if n_classes > 2 else "binary:logistic"

    model = XGBClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        learning_rate=learning_rate,
        objective=objective,
        num_class=n_classes if n_classes > 2 else None,
        eval_metric="mlogloss" if n_classes > 2 else "logloss",
        use_label_encoder=False,
        random_state=random_state,
        n_jobs=-1,
        verbosity=0,
    )

    model.fit(X_train, y_train)

    train_accuracy = model.score(X_train, y_train)
    logger.info(f"XGBoost training accuracy: {train_accuracy:.4f}")

    return model
