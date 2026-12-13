"""SHAP helpers for the integrated crop classifier.

The original project helper is preserved in a clean, emoji-free form. The
Streamlit interface uses :mod:`backend.shap_explainer`, which wraps these
functions and caches the explainer.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
NAMES = {
    "N": "Nitrogen (N)",
    "P": "Phosphorus (P)",
    "K": "Potassium (K)",
    "temperature": "Temperature (°C)",
    "humidity": "Humidity (%)",
    "ph": "Soil pH",
    "rainfall": "Rainfall (mm)",
}
UNITS = {
    "N": "",
    "P": "",
    "K": "",
    "temperature": "°C",
    "humidity": "%",
    "ph": "",
    "rainfall": "mm",
}


def get_explainer(model):
    """Create a SHAP TreeExplainer for the fitted tree ensemble."""

    return shap.TreeExplainer(model)


def shap_array(explainer, rows: pd.DataFrame) -> np.ndarray:
    """Return SHAP values as an array with shape (rows, features, classes)."""

    values = explainer.shap_values(rows)
    array = np.stack(values, axis=-1) if isinstance(values, list) else np.asarray(values)
    if array.ndim == 2:
        array = array[:, :, np.newaxis]
    return array


def simple_explanation(model, explainer, row: pd.DataFrame) -> tuple[str, plt.Figure, list[str]]:
    """Return the predicted crop, a clean local SHAP figure and text reasons."""

    classes = [str(label) for label in model.classes_]
    predicted = str(model.predict(row)[0])
    class_index = classes.index(predicted)
    array = shap_array(explainer, row)
    contributions = pd.Series(array[0, :, class_index], index=FEATURES)
    contributions = contributions.reindex(contributions.abs().sort_values().index)

    labels = [
        f"{NAMES[feature].split(' (')[0]} = {row.iloc[0][feature]:.1f}{UNITS[feature]}"
        for feature in contributions.index
    ]
    colors = ["#22C55E" if value > 0 else "#F87171" for value in contributions.values]

    figure, axis = plt.subplots(figsize=(8, 4.5))
    axis.barh(labels, contributions.values, color=colors)
    axis.axvline(0, color="#DDF6E5", lw=0.8)
    axis.set_xlabel("Against  <-  ->  Support")
    axis.set_title(f"Why {predicted.upper()}?", fontweight="bold")
    axis.spines[["top", "right"]].set_visible(False)
    figure.tight_layout()

    lines: list[str] = []
    for feature, value in contributions.sort_values(key=abs, ascending=False).head(3).items():
        name = NAMES[feature].split(" (")[0]
        entered = f"{row.iloc[0][feature]:.1f}{UNITS[feature]}"
        direction = "supported" if value > 0 else "worked against"
        lines.append(f"{name} ({entered}) {direction} {predicted}.")
    return predicted, figure, lines
