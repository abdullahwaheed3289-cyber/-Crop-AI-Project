"""Cached access to the integrated crop dataset and its summary statistics."""

from __future__ import annotations

from functools import lru_cache

import pandas as pd

from backend.preprocessing import load_cleaned_dataset
from config import DATA_PATH, FEATURE_ORDER
from frontend.crop_catalog import category_for


@lru_cache(maxsize=1)
def get_dataset() -> pd.DataFrame:
    """Load the cleaned dataset once and add display categories.

    The returned frame is shared across reruns. Callers must treat it as
    read-only; use :func:`get_dataset_copy` when a mutation is required.
    """

    frame = load_cleaned_dataset()
    frame = frame.copy()
    frame["crop_category"] = frame["label"].map(category_for)
    return frame


def get_dataset_copy() -> pd.DataFrame:
    return get_dataset().copy()


@lru_cache(maxsize=1)
def dataset_summary() -> dict[str, object]:
    frame = get_dataset()
    return {
        "rows": int(len(frame)),
        "features": len(FEATURE_ORDER),
        "classes": int(frame["label"].nunique()),
        "missing_values": int(frame.isna().sum().sum()),
        "duplicate_rows": int(frame.duplicated().sum()),
        "path": str(DATA_PATH),
    }


@lru_cache(maxsize=1)
def feature_means() -> dict[str, float]:
    frame = get_dataset()
    return {key: float(frame[key].mean()) for key in FEATURE_ORDER}


@lru_cache(maxsize=1)
def feature_statistics() -> pd.DataFrame:
    frame = get_dataset()
    stats = frame.loc[:, FEATURE_ORDER].agg(["mean", "median", "std", "min", "max"]).T
    stats.index.name = "feature_key"
    return stats.reset_index()


@lru_cache(maxsize=1)
def class_statistics() -> pd.DataFrame:
    frame = get_dataset()
    counts = frame.groupby("label").size().rename("records")
    means = frame.groupby("label")[list(FEATURE_ORDER)].mean()
    combined = means.join(counts).reset_index().rename(columns={"label": "crop"})
    return combined


@lru_cache(maxsize=1)
def label_counts() -> pd.DataFrame:
    frame = get_dataset()
    counts = (
        frame["label"]
        .value_counts()
        .rename_axis("Crop")
        .reset_index(name="Records")
        .sort_values("Records", ascending=False)
        .reset_index(drop=True)
    )
    return counts


@lru_cache(maxsize=1)
def correlation_matrix() -> pd.DataFrame:
    return get_dataset().loc[:, FEATURE_ORDER].corr(numeric_only=True)


@lru_cache(maxsize=1)
def feature_ranges() -> dict[str, dict[str, float]]:
    frame = get_dataset()
    return {
        key: {
            "min": float(frame[key].min()),
            "max": float(frame[key].max()),
            "mean": float(frame[key].mean()),
            "median": float(frame[key].median()),
        }
        for key in FEATURE_ORDER
    }
