"""Dataset loading and preprocessing for the integrated crop dataset.

The loader is defensive about column names and numeric types. The cleaned dataset
lives at ``data/crop_recommendation.csv`` and can be overridden with
``CROP_DATA_PATH``.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from config import DATA_PATH, FEATURE_ORDER

TARGET_COLUMN = "label"
CATEGORY_COLUMN = "crop_category"

ACCEPTED_COLUMN_ALIASES = {
    "N": ("N", "n", "Nitrogen", "nitrogen"),
    "P": ("P", "p", "Phosphorus", "phosphorus"),
    "K": ("K", "k", "Potassium", "potassium"),
    "temperature": ("temperature", "Temperature", "temp"),
    "humidity": ("humidity", "Humidity"),
    "ph": ("ph", "pH", "PH"),
    "rainfall": ("rainfall", "Rainfall"),
    "label": ("label", "Label", "crop", "Crop", "crop_name"),
}


class DatasetUnavailableError(FileNotFoundError):
    """Raised when no cleaned dataset has been integrated."""


class DatasetFormatError(ValueError):
    """Raised when a dataset exists but does not match the expected schema."""


def _resolve_columns(columns: list[str]) -> dict[str, str]:
    lookup = {str(column): column for column in columns}
    resolved: dict[str, str] = {}
    for canonical, aliases in ACCEPTED_COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in lookup:
                resolved[canonical] = lookup[alias]
                break
    return resolved


def load_cleaned_dataset(path: str | Path | None = None) -> pd.DataFrame:
    """Load and validate Member 1's cleaned agricultural dataset."""

    dataset_path = Path(path) if path is not None else DATA_PATH
    if not dataset_path.exists():
        raise DatasetUnavailableError(
            f"No cleaned dataset found at {dataset_path}. "
            "Expected columns: N, P, K, temperature, humidity, ph, rainfall, label."
        )

    try:
        frame = pd.read_csv(dataset_path)
    except Exception as exc:  # pragma: no cover - depends on external file
        raise DatasetFormatError(f"Could not read {dataset_path}: {exc}") from exc

    resolved = _resolve_columns(list(frame.columns))
    missing = [column for column in (*FEATURE_ORDER, TARGET_COLUMN) if column not in resolved]
    if missing:
        raise DatasetFormatError(
            "Dataset is missing expected column(s): "
            + ", ".join(missing)
            + ". Accepted target names include label, crop or crop_name."
        )

    rename_map = {original: canonical for canonical, original in resolved.items()}
    frame = frame.rename(columns=rename_map)
    frame = frame.loc[:, [*FEATURE_ORDER, TARGET_COLUMN]].copy()

    for key in FEATURE_ORDER:
        frame[key] = pd.to_numeric(frame[key], errors="coerce")
    frame = frame.dropna(subset=[*FEATURE_ORDER, TARGET_COLUMN]).reset_index(drop=True)
    frame[TARGET_COLUMN] = frame[TARGET_COLUMN].astype(str).str.strip()

    if frame.empty:
        raise DatasetFormatError("Dataset contains no valid rows after validation.")

    return frame


def dataset_status(path: str | Path | None = None) -> dict[str, object]:
    """Return a compact status object for dashboard/integration messaging."""

    dataset_path = Path(path) if path is not None else DATA_PATH
    return {
        "path": str(dataset_path),
        "exists": dataset_path.exists(),
    }


def preprocessing_contract() -> dict[str, object]:
    """Describe what Member 2 must reproduce at inference time.

    Update this dictionary when Member 1/2 finalise scaling, encoding or feature
    engineering. The UI does not assume that raw feature values are model-ready.
    """

    return {
        "feature_order": list(FEATURE_ORDER),
        "target_column": TARGET_COLUMN,
        "requires_scaling": "To be confirmed by Member 2",
        "encoding": "To be confirmed by Member 2",
        "outlier_policy": "To be confirmed by Member 1",
        "missing_value_policy": "To be confirmed by Member 1",
    }
