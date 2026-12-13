"""Explainable AI (SHAP) page — real global and local explanations."""

from __future__ import annotations

from html import escape

import pandas as pd
import streamlit as st

from backend.prediction import PredictionUnavailableError, predict_crop
from backend.shap_explainer import (
    ShapUnavailableError,
    explain_prediction,
    get_global_importance,
    get_shap_summary,
)
from components import charts
from components.cards import callout, empty_state
from components.header import render_page_header, section_heading
from components.icons import icon_svg
from components.markup import html_block
from config import FEATURE_ORDER, FEATURE_SPECS
from frontend.crop_catalog import CROP_NAMES
from frontend.validation import inputs_dataframe


def _input_value_grid(values: dict[str, float]) -> str:
    items = []
    for key in FEATURE_ORDER:
        spec = FEATURE_SPECS[key]
        unit = f" {spec.unit}" if spec.unit else ""
        items.append(
            f"""
            <div class="input-value-item">
              <span>{escape(spec.short_label)}</span>
              <strong>{float(values[key]):g}{escape(unit)}</strong>
            </div>
            """
        )
    return f'<div class="input-value-grid">{"".join(items)}</div>'


def _contribution_list(frame: pd.DataFrame, positive: bool) -> str:
    subset = frame[frame["contribution"] > 0] if positive else frame[frame["contribution"] < 0]
    subset = subset.sort_values("contribution", ascending=not positive)
    if subset.empty:
        message = (
            "No feature pushed this crop's score upward."
            if positive
            else "No feature pushed this crop's score downward."
        )
        return f'<p class="contribution-empty">{escape(message)}</p>'

    rows = []
    for _, row in subset.iterrows():
        value = float(row["contribution"])
        rows.append(
            f"""
            <div class="contribution-row">
              <div class="contribution-feature">
                <span class="contribution-dot {'dot-positive' if positive else 'dot-negative'}"></span>
                <div>
                  <strong>{escape(row['feature'])}</strong>
                  <span>Entered: {escape(row['display_value'])}</span>
                </div>
              </div>
              <span class="contribution-value {'value-positive' if positive else 'value-negative'}">{value:+.3f}</span>
            </div>
            """
        )
    return "".join(rows)


def _global_tab() -> None:
    try:
        importance = get_global_importance()
        summary = get_shap_summary()
    except Exception as exc:
        callout(
            title="Global explanation unavailable",
            text=f"The SHAP explainer could not be initialised: {exc}",
            kind="info",
        )
        return

    callout(
        title="Model-generated global importance",
        text=(
            f"Mean absolute SHAP values for the predicted class, computed on a "
            f"{importance.sample_size}-row sample of the integrated dataset. "
            f"Model: {importance.model_name}."
        ),
        kind="success",
    )
    importance_column, summary_column = st.columns([1, 1.15], gap="large")

    with importance_column:
        with st.container(border=True, key="panel_glass_shap_global"):
            charts.show_chart(
                charts.global_importance_chart(importance.frame),
                key="shap_global_importance",
            )
            st.caption(importance.note)

    with summary_column:
        with st.container(border=True, key="panel_glass_shap_summary"):
            charts.show_chart(
                charts.shap_summary_chart(summary),
                key="shap_summary",
            )
            st.caption(
                "Each point is one record. Colour encodes the feature value (yellow = lower, "
                "green = higher); horizontal position is the SHAP contribution."
            )

    section_heading(
        "Reading Global Feature Importance",
        "How to interpret mean absolute SHAP values.",
        icon="guide",
    )
    guide_columns = st.columns(3, gap="medium")
    guide_items = (
        (
            "What it measures",
            "The average absolute SHAP contribution of each feature across many predictions. "
            "Larger values indicate greater overall influence.",
            "chart",
        ),
        (
            "What it does not measure",
            "Importance is not a universal agronomic ranking. It depends on the selected "
            "model, dataset and background sample.",
            "warning",
        ),
        (
            "Why it matters",
            "It gives farmers and evaluators a global view of which soil and climate "
            "conditions the model relies on most.",
            "target",
        ),
    )
    for column, (title, text, icon) in zip(guide_columns, guide_items):
        with column:
            html_block(
                f"""
                <div class="guide-step-card">
                  <div class="guide-step-number">{icon_svg(icon, 14)}</div>
                  <div><h3>{escape(title)}</h3><p>{escape(text)}</p></div>
                </div>
                """
            )


def _individual_tab() -> None:
    result = st.session_state.get("recommendation_result")
    if result:
        values = {key: float(result["inputs"][key]) for key in FEATURE_ORDER}
        default_crop = result.get("crop", CROP_NAMES[0])
        source_text = (
            f"Inputs from your latest recommendation: <strong>{escape(default_crop)}</strong>"
        )
    else:
        values = {key: float(FEATURE_SPECS[key].default) for key in FEATURE_ORDER}
        try:
            prediction = predict_crop(values)
        except PredictionUnavailableError as exc:
            callout(
                title="Model unavailable",
                text=str(exc),
                kind="info",
            )
            return
        default_crop = prediction.crop
        source_text = (
            "No recommendation has been generated yet, so the dataset-average input "
            "profile is shown."
        )

    html_block(
        f"""
        <div class="explain-source">
          {icon_svg('info', 16)}
          <span>{source_text}</span>
        </div>
        """
    )

    if st.session_state.get("shap_crop_select") not in CROP_NAMES:
        st.session_state["shap_crop_select"] = default_crop

    control_column, crop_column = st.columns([1, 1.2], vertical_alignment="bottom")
    with control_column:
        crop = st.selectbox(
            "Crop to explain",
            options=list(CROP_NAMES),
            key="shap_crop_select",
            help="Choose a crop class. SHAP contributions are regenerated for this crop.",
        )
    with crop_column:
        html_block(
            f"""
            <div class="selected-crop-pill">
              <span class="selected-crop-icon">{icon_svg('crop', 17)}</span>
              <div><span>Selected crop</span><strong>{escape(crop)}</strong></div>
            </div>
            """
        )

    with st.container(border=True, key="panel_neu_shap_inputs"):
        st.markdown("**Input feature values**")
        html_block(_input_value_grid(values))
        st.caption(
            "The SHAP page uses these stored values. Change them on the Crop Recommendation "
            "page to explore another scenario."
        )

    try:
        explanation = explain_prediction(values, crop)
    except ShapUnavailableError as exc:
        callout(
            title="Local explanation unavailable",
            text=str(exc),
            kind="info",
        )
        return

    contributions = explanation.contributions
    probability_text = (
        f"{explanation.probability * 100:.2f}%" if explanation.probability is not None else "—"
    )
    html_block(
        f"""
        <div class="explain-source">
          {icon_svg('target', 16)}
          <span>
            Model probability for <strong>{escape(crop)}</strong>: {probability_text}
          </span>
        </div>
        """
    )

    chart_column, summary_column = st.columns([1.35, 1], gap="large")
    with chart_column:
        with st.container(border=True, key="panel_glass_shap_local"):
            charts.show_chart(
                charts.contribution_chart(contributions, crop=crop),
                key="shap_individual_contribution",
            )
            st.caption(
                "SHAP values shift this crop's model score relative to the model's "
                "expected output. Positive values support the prediction."
            )
    with summary_column:
        html_block(
            f"""
            <div class="contribution-card contribution-positive-card">
              <div class="contribution-card-header">
                {icon_svg('arrow_right', 16)}
                <div><h3>Positive contributions</h3><span>Push the selected crop score upward</span></div>
              </div>
              <div class="contribution-list">
                {_contribution_list(contributions, positive=True)}
              </div>
            </div>
            <div class="contribution-card contribution-negative-card">
              <div class="contribution-card-header">
                {icon_svg('arrow_right', 16)}
                <div><h3>Negative contributions</h3><span>Push the selected crop score downward</span></div>
              </div>
              <div class="contribution-list">
                {_contribution_list(contributions, positive=False)}
              </div>
            </div>
            """
        )

    callout(
        title="How to read the direction",
        text=(
            "Positive and negative contributions are relative to the selected model output, "
            "not universally good or bad agricultural conditions. A negative value for one "
            "crop class can still be a perfectly normal field condition."
        ),
        kind="info",
    )

    with st.expander("Full contribution table", icon=":material/table_rows:"):
        display = contributions.copy()
        display = display.sort_values(
            "abs_contribution", ascending=False
        ).reset_index(drop=True)
        display["Feature"] = display["feature"]
        display["Entered value"] = display["display_value"]
        display["SHAP contribution"] = display["contribution"].map(
            lambda value: f"{value:+.4f}"
        )
        display["Direction"] = display["direction"]
        st.dataframe(
            display[["Feature", "Entered value", "SHAP contribution", "Direction"]],
            width="stretch",
            hide_index=True,
        )

    with st.expander("Input summary table", icon=":material/tune:"):
        st.dataframe(inputs_dataframe(values), width="stretch", hide_index=True)


def _method_tab() -> None:
    callout(
        title="How the explanations are produced",
        text=(
            "SHAP TreeExplainer computes exact Shapley values for the Random Forest. "
            "Values are cached per process and computed against a representative "
            "background sample from the integrated dataset."
        ),
        kind="success",
    )
    section_heading(
        "Method and Interpretation",
        "Technical details behind the global and individual views.",
        icon="shap",
    )
    method_columns = st.columns(3, gap="medium")
    method_items = (
        (
            "Global importance",
            "For a 240-row background sample, the explainer returns a SHAP value per "
            "feature and class. The chart averages absolute values for each record's "
            "predicted class.",
            "chart",
        ),
        (
            "Local explanation",
            "For one input row, SHAP reports how each feature moved the selected crop's "
            "score away from the classifier's expected output for that class.",
            "target",
        ),
        (
            "Direction",
            "A positive contribution supports the crop; a negative contribution works "
            "against it. Values are in probability units, so they are additive with the "
            "base value.",
            "guide",
        ),
    )
    for column, (title, text, icon) in zip(method_columns, method_items):
        with column:
            html_block(
                f"""
                <div class="guide-step-card">
                  <div class="guide-step-number">{icon_svg(icon, 14)}</div>
                  <div><h3>{escape(title)}</h3><p>{escape(text)}</p></div>
                </div>
                """
            )

    st.markdown(
        """
        **Artifacts**

        - Model: `models/best_crop_model.pkl` (Random Forest, 100 trees)
        - Explainer: `backend/explain.py` wraps `shap.TreeExplainer`
        - Wrapper: `backend/shap_explainer.py` caches the explainer and background sample
        - Background rows: 240-record deterministic sample from
          `data/crop_recommendation.csv` (`random_state=42`)
        """
    )


def render() -> None:
    render_page_header(
        title="Explainable Artificial Intelligence",
        subtitle=(
            "Understand why the trained Random Forest recommends a particular crop, "
            "globally across the dataset and locally for one prediction."
        ),
        eyebrow="SHAP · Global and local explanations",
        badge="SHAP connected",
        badge_kind="success",
    )

    callout(
        title="Explanations generated from the saved model",
        text=(
            "Global importance and per-prediction contributions are computed with SHAP "
            "from the integrated Random Forest classifier."
        ),
        kind="success",
    )

    global_tab, individual_tab, method_tab = st.tabs(
        ["Global feature importance", "Individual prediction", "Method"]
    )
    with global_tab:
        _global_tab()
    with individual_tab:
        _individual_tab()
    with method_tab:
        _method_tab()
