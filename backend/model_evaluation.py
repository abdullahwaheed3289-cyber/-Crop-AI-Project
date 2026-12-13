"""Load the real model-evaluation results produced from the integrated model."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from config import EVALUATION_RESULTS_PATH

METRIC_KEYS = ("accuracy", "precision", "recall", "f1")
REQUIRED_MODELS = ("Decision Tree", "K-Nearest Neighbors", "Random Forest")


class EvaluationFormatError(ValueError):
    """Raised when the supplied evaluation file does not match the contract."""


@dataclass
class ModelMetrics:
    name: str
    accuracy: float
    precision: float
    recall: float
    f1: float
    is_selected: bool = False


@dataclass
class EvaluationResults:
    models: list[ModelMetrics]
    selected_model: str | None = None
    generated_at: str | None = None
    notes: str | None = None
    dataset: dict = field(default_factory=dict)
    class_labels: list[str] = field(default_factory=list)
    per_class: list[dict] = field(default_factory=list)
    confusion_matrix: list[list[int]] = field(default_factory=list)
    macro_average: dict[str, float] = field(default_factory=dict)
    weighted_average: dict[str, float] = field(default_factory=dict)
    estimator_class: str | None = None


def _normalise_metric(value: object, metric: str, model: str) -> float:
    try:
        numeric = float(value)
    except (TypeError, ValueError) as exc:
        raise EvaluationFormatError(f"{model}: {metric} must be numeric.") from exc
    if 0.0 <= numeric <= 1.0:
        return numeric
    if 1.0 < numeric <= 100.0:
        return numeric / 100.0
    raise EvaluationFormatError(f"{model}: {metric} must be between 0 and 1 (or 0–100).")


def _optional_dict(payload: object) -> dict:
    return payload if isinstance(payload, dict) else {}


def _optional_list(payload: object) -> list:
    return payload if isinstance(payload, list) else []


def load_evaluation_results(path: str | Path | None = None) -> EvaluationResults | None:
    """Load real evaluation results, or return ``None`` when the file is absent."""

    results_path = Path(path) if path is not None else EVALUATION_RESULTS_PATH
    if not results_path.exists():
        return None

    try:
        payload = json.loads(results_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise EvaluationFormatError(f"Could not read evaluation results: {exc}") from exc

    models_payload = payload.get("models")
    if not isinstance(models_payload, list) or not models_payload:
        raise EvaluationFormatError("The evaluation file must contain a non-empty 'models' list.")

    models: list[ModelMetrics] = []
    for entry in models_payload:
        if not isinstance(entry, dict) or not entry.get("name"):
            raise EvaluationFormatError("Each model entry must include a 'name'.")
        name = str(entry["name"])
        metrics = {
            metric: _normalise_metric(entry.get(metric), metric, name) for metric in METRIC_KEYS
        }
        models.append(ModelMetrics(name=name, **metrics))

    selected_model = payload.get("selected_model")
    if selected_model is not None:
        selected_model = str(selected_model)
        for model in models:
            model.is_selected = model.name == selected_model

    return EvaluationResults(
        models=models,
        selected_model=selected_model,
        generated_at=payload.get("generated_at"),
        notes=payload.get("notes"),
        dataset=_optional_dict(payload.get("dataset")),
        class_labels=[str(label) for label in _optional_list(payload.get("class_labels"))],
        per_class=[entry for entry in _optional_list(payload.get("per_class")) if isinstance(entry, dict)],
        confusion_matrix=[
            [int(value) for value in row]
            for row in _optional_list(payload.get("confusion_matrix"))
            if isinstance(row, list)
        ],
        macro_average=_optional_dict(payload.get("macro_average")),
        weighted_average=_optional_dict(payload.get("weighted_average")),
        estimator_class=payload.get("estimator_class"),
    )


def get_selected_model(results: EvaluationResults) -> ModelMetrics | None:
    if results.selected_model:
        for model in results.models:
            if model.name == results.selected_model:
                return model
    return None


def evaluation_contract() -> dict[str, object]:
    return {
        "path": str(EVALUATION_RESULTS_PATH),
        "required_models": list(REQUIRED_MODELS),
        "metric_keys": list(METRIC_KEYS),
        "accepted_metric_range": "0–1 or 0–100 (normalised by the loader)",
        "selection_rule": "The evaluation file identifies the selected model.",
    }
