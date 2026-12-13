"""Member 1 dataset pipeline: raw Pakistan CSV to cleaned English dataset.

This module is a backend port of ``docs/notebooks/crop_recommendation_analysis.ipynb``.
The notebook dropped duplicate rows and translated the ten Pakistani crop names
(Kapas, Ganna, ...) into the English labels used by the trained model. Keeping
that logic here means the dataset can be rebuilt or checked from the project
root instead of a Colab session with ``/content`` paths.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from backend.preprocessing import (
    DatasetFormatError,
    DatasetUnavailableError,
    load_cleaned_dataset,
)
from config import DATA_PATH, FEATURE_ORDER, MODEL_PATH, RAW_DATA_PATH

TARGET_COLUMN = "label"

# Mapping used by Member 1's notebook. Keep this as the single source of truth
# when the raw file or the model's class labels change.
CROP_LABEL_MAP: dict[str, str] = {
    "Kapas": "Cotton",
    "Ganna": "Sugarcane",
    "Gandum": "Wheat",
    "Masoor": "Lentil",
    "Aloo": "Potato",
    "Makki": "Maize",
    "Chawal": "Rice",
    "Sarson": "Mustard",
    "Chana": "Chickpea",
    "Moong": "Mung Bean",
}


def resolve_raw_dataset_path(path: str | Path | None = None) -> Path:
    """Return the raw dataset path, preferring an explicit argument."""

    return Path(path) if path is not None else RAW_DATA_PATH


def load_raw_dataset(path: str | Path | None = None) -> pd.DataFrame:
    """Load the raw Pakistani-label dataset with the standard schema checks."""

    raw_path = resolve_raw_dataset_path(path)
    if not raw_path.exists():
        raise DatasetUnavailableError(
            f"Raw crop dataset not found at {raw_path}. Set CROP_RAW_DATA_PATH "
            "or pass an explicit path."
        )
    return load_cleaned_dataset(raw_path)


def translate_labels(frame: pd.DataFrame) -> pd.DataFrame:
    """Map Pakistani crop labels to the English labels used by the model."""

    if TARGET_COLUMN not in frame.columns:
        raise DatasetFormatError(f"Dataset is missing the '{TARGET_COLUMN}' column.")

    translated = frame.copy()
    labels = translated[TARGET_COLUMN].astype(str).str.strip()
    unknown = sorted(set(labels) - set(CROP_LABEL_MAP))
    if unknown:
        raise DatasetFormatError(
            "Crop label(s) missing from CROP_LABEL_MAP: " + ", ".join(unknown)
        )

    translated[TARGET_COLUMN] = labels.map(CROP_LABEL_MAP)
    return translated


def build_clean_dataset(path: str | Path | None = None) -> pd.DataFrame:
    """Reproduce the notebook's cleaned, English-label dataset."""

    frame = translate_labels(load_raw_dataset(path))
    return frame.drop_duplicates().reset_index(drop=True)


def descriptive_statistics(frame: pd.DataFrame | None = None) -> pd.DataFrame:
    """Return the per-feature summary table shown in the notebook."""

    source = build_clean_dataset() if frame is None else frame
    return source.loc[:, list(FEATURE_ORDER)].describe().T


def correlation_matrix(frame: pd.DataFrame | None = None) -> pd.DataFrame:
    """Return the Pearson correlation matrix for the seven features."""

    source = build_clean_dataset() if frame is None else frame
    return source.loc[:, list(FEATURE_ORDER)].corr(numeric_only=True)


def analysis_summary(path: str | Path | None = None) -> dict[str, object]:
    """Compact EDA summary matching the notebook's quality checks."""

    frame = build_clean_dataset(path)
    counts = frame[TARGET_COLUMN].value_counts().sort_index()
    return {
        "raw_path": str(resolve_raw_dataset_path(path)),
        "rows": int(len(frame)),
        "features": len(FEATURE_ORDER),
        "classes": int(frame[TARGET_COLUMN].nunique()),
        "missing_values": int(frame.isna().sum().sum()),
        "duplicate_rows": int(frame.duplicated().sum()),
        "class_counts": {str(label): int(count) for label, count in counts.items()},
    }


def verify_against_integrated(
    path: str | Path | None = None,
    integrated_path: str | Path | None = None,
) -> dict[str, object]:
    """Compare the rebuilt notebook output with the dataset used by the app."""

    rebuilt = build_clean_dataset(path)
    target = Path(integrated_path) if integrated_path is not None else DATA_PATH
    result: dict[str, object] = {
        "raw_path": str(resolve_raw_dataset_path(path)),
        "integrated_path": str(target),
        "integrated_exists": target.exists(),
        "rows": int(len(rebuilt)),
        "classes": int(rebuilt[TARGET_COLUMN].nunique()),
        "matches": False,
    }

    if not target.exists():
        return result

    integrated = load_cleaned_dataset(target)
    result["matches"] = rebuilt.equals(integrated)
    if not result["matches"]:
        result["rebuilt_shape"] = list(rebuilt.shape)
        result["integrated_shape"] = list(integrated.shape)
        result["label_difference"] = sorted(
            set(rebuilt[TARGET_COLUMN]) ^ set(integrated[TARGET_COLUMN])
        )
    return result


def export_cleaned_dataset(
    destination: str | Path | None = None,
    path: str | Path | None = None,
) -> Path:
    """Write the rebuilt dataset, by default to the app's cleaned dataset path."""

    frame = build_clean_dataset(path)
    target = Path(destination) if destination is not None else DATA_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(target, index=False)
    return target


def pipeline_status() -> dict[str, object]:
    """Report whether the raw data, rebuilt dataset and model line up."""

    status: dict[str, object] = {
        "raw_path": str(RAW_DATA_PATH),
        "raw_exists": RAW_DATA_PATH.exists(),
        "raw_rows": None,
        "raw_classes": None,
        "integrated_path": str(DATA_PATH),
        "integrated_exists": DATA_PATH.exists(),
        "integrated_matches_rebuild": None,
        "model_path": str(MODEL_PATH),
        "model_exists": MODEL_PATH.exists(),
        "error": None,
    }

    if not RAW_DATA_PATH.exists():
        status["error"] = f"Raw dataset not found at {RAW_DATA_PATH}."
        return status

    try:
        raw = load_raw_dataset()
        rebuilt = build_clean_dataset()
        status["raw_rows"] = int(len(raw))
        status["raw_classes"] = int(raw[TARGET_COLUMN].nunique())
        if DATA_PATH.exists():
            status["integrated_matches_rebuild"] = rebuilt.equals(
                load_cleaned_dataset(DATA_PATH)
            )
    except (DatasetUnavailableError, DatasetFormatError) as exc:
        status["error"] = str(exc)

    return status
