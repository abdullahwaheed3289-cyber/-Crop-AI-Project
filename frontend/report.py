"""Downloadable crop recommendation report generation."""

from __future__ import annotations

from datetime import datetime

import pandas as pd

from config import FEATURE_ORDER, FEATURE_SPECS, SEMESTER


def build_report(result: dict, explanation: pd.DataFrame | None = None) -> str:
    """Build a Markdown report for a real model prediction.

    ``result`` is the dictionary produced by
    :meth:`backend.prediction.PredictionResult.as_dict`. ``explanation`` is the
    optional local SHAP contribution table from
    :func:`backend.shap_explainer.explain_prediction`.
    """

    generated_at = datetime.now().strftime("%d %B %Y, %I:%M %p")
    confidence = float(result.get("confidence", result.get("score", 0.0) / 100.0))
    lines = [
        "# Crop Recommendation Report",
        "",
        f"**Generated:** {generated_at}",
        f"**Model:** {result.get('model_name', 'Random Forest')} classifier",
        f"**Recommended crop:** {result['crop']}",
        f"**Model confidence:** {confidence * 100:.1f}%",
        f"**Crop category:** {result.get('category', '—')}",
        f"**Growing season:** {result.get('season', '—')}",
        "",
        "## Entered agricultural conditions",
        "",
        "| Parameter | Value | Unit |",
        "|---|---:|---|",
    ]

    for key in FEATURE_ORDER:
        spec = FEATURE_SPECS[key]
        lines.append(
            f"| {spec.short_label} | {float(result['inputs'][key]):g} | {spec.unit or '—'} |"
        )

    lines.extend(
        [
            "",
            "## Crop description",
            "",
            result.get("description", ""),
            "",
            "## Class probability ranking",
            "",
            "| Crop | Category | Model probability |",
            "|---|---|---:|",
        ]
    )
    for candidate in result.get("top_alternatives", result.get("candidates", [])):
        probability = float(candidate.get("probability", candidate.get("score", 0.0) / 100.0))
        lines.append(
            f"| {candidate['crop']} | {candidate.get('category', '—')} | "
            f"{probability * 100:.2f}% |"
        )

    if explanation is not None and not explanation.empty:
        ordered = explanation.sort_values("abs_contribution", ascending=False)
        lines.extend(
            [
                "",
                "## Local SHAP explanation",
                "",
                "Positive values push the predicted crop score upward; negative values push",
                "it downward. Direction is relative to the model output, not a universal",
                "agronomic judgement.",
                "",
                "| Feature | Entered value | SHAP contribution | Direction |",
                "|---|---:|---:|---|",
            ]
        )
        for _, row in ordered.iterrows():
            lines.append(
                f"| {row['feature']} | {row['display_value']} | "
                f"{float(row['contribution']):+.3f} | {row['direction']} |"
            )

    lines.extend(
        [
            "",
            "## Interpretation notes",
            "",
            "- The recommendation is a statistical prediction from the trained model.",
            "- Confidence is the model's class probability, not a guarantee of field success.",
            "- Validate the recommendation against local soil tests, water availability and",
            "  agronomic guidance before making planting decisions.",
            "",
            "---",
            "National University of Technology (NUTECH) · CEN4003 Data Warehousing and Mining",
            "Explainable Data Mining-Based Intelligent Crop Recommendation System · " + SEMESTER,
            "",
        ]
    )
    return "\n".join(lines)


def report_filename() -> str:
    return f"crop_recommendation_{datetime.now():%Y%m%d_%H%M}.md"
