"""Crop Recommendation page — real inference and SHAP explanation."""

from __future__ import annotations

import streamlit as st

from backend.prediction import (
    PredictionUnavailableError,
    artifact_status,
    predict_crop,
)
from backend.shap_explainer import ShapUnavailableError, explain_prediction
from components.cards import callout
from components.forms import render_recommendation_form
from components.header import render_page_header, section_heading
from components.markup import html_block
from components.result_display import render_empty_result, render_result
from config import FEATURE_ORDER, MODEL_PATH
from frontend.validation import validate_inputs


def _generate_recommendation(values: dict[str, float]) -> tuple[dict, object]:
    """Run the trained classifier and compute its local SHAP explanation."""

    result = predict_crop(values)
    try:
        explanation = explain_prediction(values, result.crop)
        contributions = explanation.contributions
    except ShapUnavailableError:
        contributions = None
    return result.as_dict(), contributions


def render() -> None:
    render_page_header(
        title="Crop Recommendation",
        subtitle=(
            "Enter soil and environmental conditions to receive a recommendation from "
            "the trained Random Forest classifier, with a SHAP explanation."
        ),
        eyebrow="Crop recommendation workspace",
        badge="Model connected",
        badge_kind="success",
    )

    callout(
        title="Trained model active",
        text=(
            "Predictions come from the integrated Random Forest classifier "
            "(models/best_crop_model.pkl) and class probabilities are shown for the top "
            "five crops. SHAP values explain the recommended crop."
        ),
        kind="success",
    )

    values, generate_clicked = render_recommendation_form()

    if generate_clicked:
        validation = validate_inputs(values)
        if validation.errors:
            for error in validation.errors:
                st.error(error, icon=":material/error:")
        else:
            try:
                result, explanation = _generate_recommendation(values)
            except PredictionUnavailableError as exc:
                st.error(f"The trained model could not be used: {exc}", icon=":material/error:")
            else:
                st.session_state["recommendation_result"] = result
                st.session_state["recommendation_explanation"] = explanation
                st.session_state["show_input_summary"] = False
                st.session_state["shap_crop_select"] = result["crop"]

    result = st.session_state.get("recommendation_result")
    explanation = st.session_state.get("recommendation_explanation")

    section_heading(
        "Recommendation Result",
        (
            "The model's highest-probability crop, the probability ranking across "
            "classes, and the SHAP signals behind the prediction."
        ),
        icon="crop",
    )

    if result:
        render_result(result, explanation=explanation, current_values=values)
    else:
        render_empty_result()

    html_block('<div class="result-actions-spacer"></div>')
    with st.expander("Model and explanation details", icon=":material/hub:"):
        status = artifact_status()
        st.markdown(
            f"""
            **Model file:** `{MODEL_PATH.name}`
            **Estimator:** {status.get('estimator', 'Random Forest')}
            **Classes:** {len(status.get('classes', []))} crop labels
            **Input order:** `{", ".join(FEATURE_ORDER)}`

            The prediction pipeline passes the seven raw values directly to the saved
            scikit-learn pipeline. `backend.shap_explainer` wraps `shap.TreeExplainer`
            and caches the explainer and background sample for fast reruns.
            """
        )

    st.caption(
        "Inputs and the last recommendation persist while you move between pages."
    )
