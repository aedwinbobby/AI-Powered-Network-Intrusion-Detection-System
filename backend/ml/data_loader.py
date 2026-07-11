"""
NSL-KDD Dataset Loader and Preprocessor.

Handles loading the raw NSL-KDD data files, applying column names,
encoding categorical features, and mapping attack labels to categories.
"""

import json
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder

from backend.app.utils.constants import (
    ATTACK_CATEGORY_MAP,
    CATEGORICAL_FEATURES,
    NSL_KDD_COLUMNS,
)
from backend.app.utils.logger import get_logger

logger = get_logger(__name__)

# Default data directory (relative to project root)
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SAVED_MODELS_DIR = Path(__file__).resolve().parent / "saved_models"


def load_nsl_kdd(
    train_path: str = None,
    test_path: str = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Load NSL-KDD training and test datasets.

    Args:
        train_path: Path to KDDTrain+.txt. Defaults to bundled data.
        test_path: Path to KDDTest+.txt. Defaults to bundled data.

    Returns:
        Tuple of (train_df, test_df) with proper column names applied.
    """
    train_path = train_path or str(DATA_DIR / "KDDTrain+.txt")
    test_path = test_path or str(DATA_DIR / "KDDTest+.txt")

    if not os.path.exists(train_path):
        raise FileNotFoundError(
            f"Training data not found at {train_path}. "
            "Please download NSL-KDD dataset and place files in backend/data/"
        )

    logger.info(f"Loading training data from {train_path}")
    train_df = pd.read_csv(train_path, header=None, names=NSL_KDD_COLUMNS)

    logger.info(f"Loading test data from {test_path}")
    test_df = pd.read_csv(test_path, header=None, names=NSL_KDD_COLUMNS)

    logger.info(
        f"Loaded {len(train_df)} training samples and {len(test_df)} test samples"
    )

    return train_df, test_df


def map_attack_labels(df: pd.DataFrame) -> pd.DataFrame:
    """
    Map specific attack names to 5 categories: Normal, DoS, Probe, R2L, U2R.

    Args:
        df: DataFrame with 'label' column containing specific attack names.

    Returns:
        DataFrame with added 'attack_category' column.
    """
    df = df.copy()
    df["attack_category"] = df["label"].str.strip().str.lower().map(ATTACK_CATEGORY_MAP)

    # Any unmapped attacks default to "Unknown" (shouldn't happen with NSL-KDD)
    unmapped = df["attack_category"].isna().sum()
    if unmapped > 0:
        unmapped_labels = df.loc[df["attack_category"].isna(), "label"].unique()
        logger.warning(
            f"{unmapped} samples with unmapped labels: {unmapped_labels}. "
            "Mapping to 'Normal' as fallback."
        )
        df["attack_category"] = df["attack_category"].fillna("Normal")

    # Create binary label: 0 = Normal, 1 = Attack
    df["is_attack"] = (df["attack_category"] != "Normal").astype(int)

    logger.info(f"Attack category distribution:\n{df['attack_category'].value_counts()}")

    return df


def encode_categorical_features(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    save_encoders: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """
    Label-encode categorical features (protocol_type, service, flag).

    Args:
        train_df: Training DataFrame.
        test_df: Test DataFrame.
        save_encoders: Whether to save encoders to disk for inference.

    Returns:
        Tuple of (encoded_train_df, encoded_test_df, encoders_dict).
    """
    train_df = train_df.copy()
    test_df = test_df.copy()
    encoders = {}

    for col in CATEGORICAL_FEATURES:
        le = LabelEncoder()
        # Fit on combined unique values from both train and test
        all_values = pd.concat([train_df[col], test_df[col]]).unique()
        le.fit(all_values)

        train_df[col] = le.transform(train_df[col])
        test_df[col] = le.transform(test_df[col])
        encoders[col] = le

        logger.info(f"Encoded '{col}': {len(le.classes_)} unique values")

    if save_encoders:
        os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
        encoder_path = SAVED_MODELS_DIR / "label_encoders.joblib"
        joblib.dump(encoders, encoder_path)
        logger.info(f"Saved label encoders to {encoder_path}")

    return train_df, test_df, encoders


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the dataset: handle missing values, remove duplicates, fix types.

    Args:
        df: Input DataFrame.

    Returns:
        Cleaned DataFrame.
    """
    df = df.copy()
    initial_len = len(df)

    # Drop the difficulty column (not needed for classification)
    if "difficulty" in df.columns:
        df = df.drop(columns=["difficulty"])

    # Handle missing values
    missing = df.isnull().sum().sum()
    if missing > 0:
        logger.warning(f"Found {missing} missing values. Filling with 0.")
        df = df.fillna(0)

    # Replace infinite values
    df = df.replace([np.inf, -np.inf], 0)

    # Remove exact duplicates
    df = df.drop_duplicates()
    removed = initial_len - len(df)
    if removed > 0:
        logger.info(f"Removed {removed} duplicate rows")

    logger.info(f"Clean data: {len(df)} samples, {len(df.columns)} columns")

    return df


def prepare_features_and_labels(
    df: pd.DataFrame,
    label_col: str = "attack_category",
) -> tuple[pd.DataFrame, pd.Series, list]:
    """
    Separate features from labels.

    Args:
        df: Preprocessed DataFrame.
        label_col: Name of the label column.

    Returns:
        Tuple of (X, y, feature_columns).
    """
    # Columns to exclude from features
    exclude_cols = ["label", "attack_category", "is_attack"]
    feature_cols = [c for c in df.columns if c not in exclude_cols]

    X = df[feature_cols].astype(np.float64)
    y = df[label_col]

    # Encode target labels to integers
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)

    # Save label encoder and feature columns
    os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
    joblib.dump(label_encoder, SAVED_MODELS_DIR / "target_encoder.joblib")

    feature_info = {
        "feature_columns": feature_cols,
        "target_classes": label_encoder.classes_.tolist(),
        "n_features": len(feature_cols),
        "n_classes": len(label_encoder.classes_),
    }

    with open(SAVED_MODELS_DIR / "feature_columns.json", "w") as f:
        json.dump(feature_info, f, indent=2)

    logger.info(
        f"Features: {len(feature_cols)} columns, "
        f"Classes: {label_encoder.classes_.tolist()}"
    )

    return X, pd.Series(y_encoded, name=label_col), feature_cols


def load_and_preprocess() -> dict:
    """
    Complete data loading and preprocessing pipeline.

    Returns:
        Dictionary with X_train, X_test, y_train, y_test, feature_columns,
        and label mappings.
    """
    logger.info("=" * 60)
    logger.info("Starting NSL-KDD data loading and preprocessing")
    logger.info("=" * 60)

    # Step 1: Load raw data
    train_df, test_df = load_nsl_kdd()

    # Step 2: Clean data
    train_df = clean_data(train_df)
    test_df = clean_data(test_df)

    # Step 3: Map attack labels to categories
    train_df = map_attack_labels(train_df)
    test_df = map_attack_labels(test_df)

    # Step 4: Encode categorical features
    train_df, test_df, encoders = encode_categorical_features(train_df, test_df)

    # Step 5: Separate features and labels
    X_train, y_train, feature_cols = prepare_features_and_labels(train_df)
    X_test, y_test, _ = prepare_features_and_labels(test_df)

    result = {
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
        "feature_columns": feature_cols,
        "encoders": encoders,
    }

    logger.info("Data loading and preprocessing complete!")
    return result
