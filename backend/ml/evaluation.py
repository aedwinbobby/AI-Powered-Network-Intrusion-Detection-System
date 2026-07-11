"""
Model Evaluation Module.

Computes metrics, generates confusion matrices, ROC curves,
and feature importance plots for trained models.
"""

import json
import os
from pathlib import Path

import matplotlib
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    auc,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_curve,
)
from sklearn.preprocessing import label_binarize

matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns

from backend.app.utils.logger import get_logger

logger = get_logger(__name__)

SAVED_MODELS_DIR = Path(__file__).resolve().parent / "saved_models"


def evaluate_model(
    model,
    X_test: np.ndarray,
    y_test: np.ndarray,
    model_name: str,
    class_names: list[str] = None,
) -> dict:
    """
    Evaluate a trained model and compute comprehensive metrics.

    Args:
        model: Trained classifier with predict() and predict_proba() methods.
        X_test: Test features.
        y_test: True test labels.
        model_name: Name for logging and file saving.
        class_names: List of class names for display.

    Returns:
        Dictionary with all evaluation metrics.
    """
    logger.info(f"Evaluating {model_name}...")

    # Predictions
    y_pred = model.predict(X_test)

    # Core metrics
    acc = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    recall = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)
    f1_macro = f1_score(y_test, y_pred, average="macro", zero_division=0)

    metrics = {
        "model_name": model_name,
        "accuracy": round(float(acc), 4),
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "f1_score": round(float(f1), 4),
        "f1_macro": round(float(f1_macro), 4),
    }

    # Classification report
    report = classification_report(
        y_test, y_pred,
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )
    metrics["classification_report"] = report

    logger.info(
        f"{model_name} — Accuracy: {acc:.4f}, Precision: {precision:.4f}, "
        f"Recall: {recall:.4f}, F1: {f1:.4f}"
    )

    return metrics


def generate_confusion_matrix(
    model,
    X_test: np.ndarray,
    y_test: np.ndarray,
    model_name: str,
    class_names: list[str] = None,
) -> str:
    """
    Generate and save a confusion matrix heatmap.

    Returns:
        Path to the saved image.
    """
    y_pred = model.predict(X_test)
    cm = confusion_matrix(y_test, y_pred)

    plt.figure(figsize=(10, 8))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=class_names or "auto",
        yticklabels=class_names or "auto",
        linewidths=0.5,
        linecolor="gray",
    )
    plt.title(f"Confusion Matrix — {model_name}", fontsize=14, fontweight="bold")
    plt.xlabel("Predicted Label", fontsize=12)
    plt.ylabel("True Label", fontsize=12)
    plt.tight_layout()

    os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
    save_path = str(SAVED_MODELS_DIR / f"confusion_matrix_{model_name.lower().replace(' ', '_')}.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()

    logger.info(f"Saved confusion matrix to {save_path}")
    return save_path


def generate_roc_curve(
    model,
    X_test: np.ndarray,
    y_test: np.ndarray,
    model_name: str,
    class_names: list[str] = None,
) -> str:
    """
    Generate and save ROC curve (multi-class using One-vs-Rest).

    Returns:
        Path to the saved image.
    """
    n_classes = len(np.unique(y_test))

    # Get prediction probabilities
    try:
        y_proba = model.predict_proba(X_test)
    except AttributeError:
        logger.warning(f"{model_name} does not support predict_proba. Skipping ROC.")
        return ""

    # Binarize labels for multi-class ROC
    y_test_bin = label_binarize(y_test, classes=range(n_classes))

    plt.figure(figsize=(10, 8))
    colors = plt.cm.Set1(np.linspace(0, 1, n_classes))

    for i in range(n_classes):
        if y_test_bin.shape[1] > 1:
            fpr, tpr, _ = roc_curve(y_test_bin[:, i], y_proba[:, i])
        else:
            fpr, tpr, _ = roc_curve(y_test, y_proba[:, 1])
        roc_auc = auc(fpr, tpr)
        label_name = class_names[i] if class_names and i < len(class_names) else f"Class {i}"
        plt.plot(fpr, tpr, color=colors[i], lw=2, label=f"{label_name} (AUC = {roc_auc:.3f})")

        if y_test_bin.shape[1] <= 1:
            break

    plt.plot([0, 1], [0, 1], "k--", lw=1, alpha=0.5)
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel("False Positive Rate", fontsize=12)
    plt.ylabel("True Positive Rate", fontsize=12)
    plt.title(f"ROC Curve — {model_name}", fontsize=14, fontweight="bold")
    plt.legend(loc="lower right", fontsize=10)
    plt.grid(alpha=0.3)
    plt.tight_layout()

    os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
    save_path = str(SAVED_MODELS_DIR / f"roc_curve_{model_name.lower().replace(' ', '_')}.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()

    logger.info(f"Saved ROC curve to {save_path}")
    return save_path


def generate_feature_importance_plot(
    importance_dict: dict,
    top_k: int = 20,
) -> str:
    """
    Generate and save a feature importance bar chart.

    Returns:
        Path to the saved image.
    """
    # Sort by importance
    sorted_features = sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)[:top_k]
    features = [f[0] for f in sorted_features]
    importances = [f[1] for f in sorted_features]

    plt.figure(figsize=(12, 8))
    bars = plt.barh(range(len(features)), importances, color=plt.cm.viridis(np.linspace(0.3, 0.9, len(features))))
    plt.yticks(range(len(features)), features, fontsize=10)
    plt.xlabel("Importance Score", fontsize=12)
    plt.title(f"Top {top_k} Feature Importance", fontsize=14, fontweight="bold")
    plt.gca().invert_yaxis()
    plt.grid(axis="x", alpha=0.3)
    plt.tight_layout()

    os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
    save_path = str(SAVED_MODELS_DIR / "feature_importance.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()

    logger.info(f"Saved feature importance plot to {save_path}")
    return save_path


def compare_models(results: list[dict]) -> None:
    """Print a comparison table of all model results."""
    logger.info("\n" + "=" * 70)
    logger.info("MODEL COMPARISON")
    logger.info("=" * 70)
    logger.info(f"{'Model':<25} {'Accuracy':<12} {'Precision':<12} {'Recall':<12} {'F1':<12}")
    logger.info("-" * 70)

    for r in sorted(results, key=lambda x: x["f1_score"], reverse=True):
        logger.info(
            f"{r['model_name']:<25} "
            f"{r['accuracy']:<12.4f} "
            f"{r['precision']:<12.4f} "
            f"{r['recall']:<12.4f} "
            f"{r['f1_score']:<12.4f}"
        )

    logger.info("=" * 70)
