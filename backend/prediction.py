"""Real inference with the trained Random Forest crop classifier."""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from typing import Mapping, Sequence

import joblib
import pandas as pd

from config import FEATURE_ORDER, MODEL_PATH
from frontend.crop_catalog import crop_metadata


class PredictionUnavailableError(RuntimeError):
    """Raised when the saved model cannot be loaded or used."""


@dataclass
class PredictionResult:
    """Normalised prediction object consumed by the Streamlit interface."""

    crop: str
    confidence: float
    probabilities: dict[str, float]
    model_name: str
    top_alternatives: Sequence[dict] = field(default_factory=tuple)
    inputs: dict[str, float] = field(default_factory=dict)
    category: str = ""
    season: str = ""
    description: str = ""
    estimator_class: str = ""

    def as_dict(self) -> dict:
        candidates = list(self.top_alternatives)
        return {
            "crop": self.crop,
            "confidence": float(self.confidence),
            "score": float(self.confidence) * 100.0,
            "probabilities": dict(self.probabilities),
            "model_name": self.model_name,
            "estimator_class": self.estimator_class,
            "candidates": candidates,
            "top_alternatives": candidates,
            "inputs": dict(self.inputs),
            "category": self.category,
            "season": self.season,
            "description": self.description,
            "source": f"{self.model_name} classifier",
        }


EXPECTED_INPUT_KEYS: tuple[str, ...] = FEATURE_ORDER


def model_display_name(estimator: object) -> str:
    name = type(estimator).__name__
    mapping = {
        "RandomForestClassifier": "Random Forest",
        "DecisionTreeClassifier": "Decision Tree",
        "KNeighborsClassifier": "K-Nearest Neighbors",
    }
    return mapping.get(name, name)


@lru_cache(maxsize=1)
def load_model():
    """Load and validate the saved classifier once per process."""

    if not MODEL_PATH.exists():
        raise PredictionUnavailableError(
            f"The trained model was not found at {MODEL_PATH}."
        )
    try:
        model = joblib.load(MODEL_PATH)
    except Exception as exc:  # pragma: no cover - depends on external artefact
        raise PredictionUnavailableError(f"Could not load the trained model: {exc}") from exc

    if not hasattr(model, "predict") or not hasattr(model, "predict_proba"):
        raise PredictionUnavailableError(
            "The saved artefact does not expose predict and predict_proba."
        )
    if not hasattr(model, "classes_"):
        raise PredictionUnavailableError("The saved model does not expose class labels.")
    return model


def is_available() -> bool:
    try:
        load_model()
    except PredictionUnavailableError:
        return False
    return True


def artifact_status() -> dict[str, object]:
    try:
        model = load_model()
    except PredictionUnavailableError as exc:
        return {
            "model_file_present": MODEL_PATH.exists(),
            "model_path": str(MODEL_PATH),
            "loaded": False,
            "error": str(exc),
        }
    return {
        "model_file_present": MODEL_PATH.exists(),
        "model_path": str(MODEL_PATH),
        "loaded": True,
        "estimator": type(model).__name__,
        "classes": list(model.classes_),
        "feature_names": list(getattr(model, "feature_names_in_", FEATURE_ORDER)),
    }


def validation_errors(features: Mapping[str, float]) -> list[str]:
    errors: list[str] = []
    missing = [key for key in FEATURE_ORDER if key not in features]
    if missing:
        errors.append("Missing required input(s): " + ", ".join(missing))
    for key in FEATURE_ORDER:
        if key not in features:
            continue
        try:
            value = float(features[key])
        except (TypeError, ValueError):
            errors.append(f"{key} must be numeric.")
            continue
        if not pd.notna(value):
            errors.append(f"{key} must be a finite number.")
    return errors


def predict_crop(features: Mapping[str, float]) -> PredictionResult:
    """Predict a crop and return calibrated class probabilities."""

    errors = validation_errors(features)
    if errors:
        raise ValueError(" ".join(errors))

    model = load_model()
    values = {key: float(features[key]) for key in FEATURE_ORDER}
    row = pd.DataFrame([[values[key] for key in FEATURE_ORDER]], columns=list(FEATURE_ORDER))

    classes = [str(label) for label in model.classes_]
    probabilities = [float(value) for value in model.predict_proba(row)[0]]
    ranking = sorted(
        (
            {
                "crop": label,
                "probability": probability,
                "score": probability * 100.0,
            }
            for label, probability in zip(classes, probabilities)
        ),
        key=lambda item: item["probability"],
        reverse=True,
    )
    for item in ranking:
        metadata = crop_metadata(item["crop"])
        item["category"] = metadata["category"]
        item["season"] = metadata["season"]

    top = ranking[0]
    metadata = crop_metadata(top["crop"])
    return PredictionResult(
        crop=top["crop"],
        confidence=top["probability"],
        probabilities=dict(zip(classes, probabilities)),
        model_name=model_display_name(model),
        top_alternatives=tuple(ranking[:5]),
        inputs=values,
        category=metadata["category"],
        season=metadata["season"],
        description=metadata["description"],
        estimator_class=type(model).__name__,
    )
