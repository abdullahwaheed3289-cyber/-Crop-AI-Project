"""Model-generated SHAP explanations for the integrated Random Forest model."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Mapping, Sequence

import numpy as np
import pandas as pd

from backend.data_loader import get_dataset
from backend.explain import FEATURES, UNITS, get_explainer, shap_array
from backend.prediction import load_model, model_display_name
from config import FEATURE_ORDER, FEATURE_SPECS


class ShapUnavailableError(RuntimeError):
    """Raised when a model explanation cannot be generated."""


@dataclass
class GlobalImportanceResult:
    """Global feature importance returned to the SHAP page."""

    frame: pd.DataFrame
    model_name: str = ""
    sample_size: int = 0
    method: str = "mean_abs_shap"
    note: str = ""


@dataclass
class IndividualExplanation:
    """One prediction's local explanation."""

    crop: str
    base_value: float | None
    contributions: pd.DataFrame
    expected_value_note: str = ""
    model_name: str = ""
    probability: float | None = None
    method: str = "shap"


@lru_cache(maxsize=1)
def _explainer_bundle():
    model = load_model()
    explainer = get_explainer(model)
    return model, explainer


@lru_cache(maxsize=1)
def background_sample() -> pd.DataFrame:
    frame = get_dataset()
    sample_size = min(240, len(frame))
    return (
        frame.loc[:, list(FEATURE_ORDER)]
        .sample(n=sample_size, random_state=42)
        .reset_index(drop=True)
    )


@lru_cache(maxsize=1)
def _global_payload() -> tuple[pd.DataFrame, pd.DataFrame, str, str, int]:
    model, explainer = _explainer_bundle()
    rows = background_sample()
    try:
        values = shap_array(explainer, rows)
        classes = [str(label) for label in model.classes_]
        predicted = [str(label) for label in model.predict(rows)]
        class_index = np.array([classes.index(label) for label in predicted])
        selected = values[np.arange(len(rows)), :, class_index]
        importance = pd.DataFrame(
            {
                "feature_key": list(FEATURE_ORDER),
                "importance": np.abs(selected).mean(axis=0),
            }
        )
        importance["feature"] = importance["feature_key"].map(
            lambda key: FEATURE_SPECS[key].short_label
        )
        importance["unit"] = importance["feature_key"].map(
            lambda key: FEATURE_SPECS[key].unit
        )
        importance = importance.sort_values("importance", ascending=False).reset_index(drop=True)

        summary_rows = []
        for position in range(len(rows)):
            for feature_position, key in enumerate(FEATURE_ORDER):
                spec = FEATURE_SPECS[key]
                summary_rows.append(
                    {
                        "feature_key": key,
                        "feature": spec.short_label,
                        "feature_value": float(rows.iloc[position][key]),
                        "shap_value": float(selected[position, feature_position]),
                    }
                )
        summary = pd.DataFrame(summary_rows)
        note = (
            "Mean absolute SHAP value for the predicted class, computed on a "
            f"{len(rows)}-row sample of the integrated dataset."
        )
        return importance, summary, "mean_abs_shap", note, len(rows)
    except Exception as exc:  # pragma: no cover - depends on SHAP internals
        importances = getattr(model, "feature_importances_", None)
        if importances is None:
            raise ShapUnavailableError(f"SHAP explanation failed: {exc}") from exc
        importance = pd.DataFrame(
            {
                "feature_key": list(FEATURE_ORDER),
                "importance": [float(value) for value in importances],
            }
        )
        importance["feature"] = importance["feature_key"].map(
            lambda key: FEATURE_SPECS[key].short_label
        )
        importance["unit"] = importance["feature_key"].map(lambda key: FEATURE_SPECS[key].unit)
        importance = importance.sort_values("importance", ascending=False).reset_index(drop=True)
        return (
            importance,
            pd.DataFrame(columns=["feature_key", "feature", "feature_value", "shap_value"]),
            "model_feature_importance",
            f"SHAP values could not be computed ({exc}); the model's built-in feature importance is shown instead.",
            0,
        )


def is_available() -> bool:
    try:
        _explainer_bundle()
    except Exception:
        return False
    return True


def get_global_importance(model=None, background_data: pd.DataFrame | None = None) -> GlobalImportanceResult:
    """Return model-generated global feature importance.

    Optional arguments are accepted for API compatibility but the cached
    integrated model and dataset are used by the application.
    """

    importance, _summary, method, note, sample_size = _global_payload()
    estimator = load_model()
    return GlobalImportanceResult(
        frame=importance.copy(),
        model_name=model_display_name(estimator),
        sample_size=sample_size,
        method=method,
        note=note,
    )


def get_shap_summary() -> pd.DataFrame:
    """Return long-form SHAP values for the summary plot."""

    _importance, summary, _method, _note, _sample = _global_payload()
    return summary.copy()


def explain_prediction(
    features: Mapping[str, float],
    predicted_crop: str | None = None,
    model=None,
    explainer=None,
) -> IndividualExplanation:
    """Return local SHAP contributions for one crop and one input set."""

    estimator, default_explainer = _explainer_bundle()
    active_explainer = explainer or default_explainer
    row = pd.DataFrame(
        [[float(features[key]) for key in FEATURE_ORDER]], columns=list(FEATURE_ORDER)
    )

    classes = [str(label) for label in estimator.classes_]
    crop = predicted_crop or str(estimator.predict(row)[0])
    if crop not in classes:
        raise ShapUnavailableError(f"Unknown crop class: {crop}")
    class_index = classes.index(crop)

    try:
        values = shap_array(active_explainer, row)
    except Exception as exc:  # pragma: no cover - depends on SHAP internals
        raise ShapUnavailableError(f"Could not compute SHAP values: {exc}") from exc

    contributions = pd.DataFrame(
        {
            "feature_key": list(FEATURE_ORDER),
            "feature": [FEATURE_SPECS[key].short_label for key in FEATURE_ORDER],
            "value": [float(features[key]) for key in FEATURE_ORDER],
            "contribution": [float(value) for value in values[0, :, class_index]],
        }
    )
    contributions["display_value"] = contributions.apply(
        lambda item: (
            f"{item['value']:g}"
            + (f" {FEATURE_SPECS[item['feature_key']].unit}" if FEATURE_SPECS[item['feature_key']].unit else "")
        ),
        axis=1,
    )
    contributions["direction"] = np.where(
        contributions["contribution"] >= 0, "Positive", "Negative"
    )
    contributions["abs_contribution"] = contributions["contribution"].abs()
    contributions = contributions.sort_values("abs_contribution", ascending=True).reset_index(drop=True)

    expected = getattr(active_explainer, "expected_value", None)
    if expected is None:
        base_value = None
    else:
        expected_array = np.asarray(expected)
        base_value = (
            float(expected_array[class_index])
            if expected_array.ndim
            else float(expected_array)
        )

    probability = None
    try:
        probability = float(estimator.predict_proba(row)[0][class_index])
    except Exception:
        pass

    return IndividualExplanation(
        crop=crop,
        base_value=base_value,
        contributions=contributions,
        expected_value_note=(
            "SHAP values shift the model output for this crop relative to its expected value."
        ),
        model_name=model_display_name(estimator),
        probability=probability,
    )


def shap_contract() -> dict[str, object]:
    return {
        "feature_order": list(FEATURE_ORDER),
        "required_global_columns": ["feature_key", "feature", "importance"],
        "required_local_columns": ["feature_key", "feature", "value", "contribution"],
        "interpretation_rule": (
            "Positive SHAP values push the selected crop probability upward; negative "
            "values push it downward. Direction is relative to the model output, not a "
            "universal agronomic judgement."
        ),
    }
