"""Real prediction-result presentation."""

from __future__ import annotations

from html import escape
from typing import Mapping

import pandas as pd
import streamlit as st

from components import charts
from components.cards import callout, empty_state, status_pill
from components.icons import icon_svg
from components.sidebar import navigate_to
from config import FEATURE_ORDER
from frontend.crop_catalog import CATEGORY_ICON
from frontend.report import build_report, report_filename
from frontend.validation import inputs_dataframe
from components.markup import html_block


def _toggle_input_summary() -> None:
    st.session_state["show_input_summary"] = not st.session_state.get(
        "show_input_summary", False
    )


def _leading_reason(explanation: pd.DataFrame | None) -> str:
    if explanation is None or explanation.empty:
        return "Model probabilities drive this recommendation."
    row = explanation.sort_values("abs_contribution", ascending=False).iloc[0]
    direction = "raised" if float(row["contribution"]) >= 0 else "lowered"
    return (
        f"{row['feature']} ({row['display_value']}) {direction} the predicted crop's "
        "model score most."
    )


def _result_card_html(result: dict, explanation: pd.DataFrame | None) -> str:
    category = result.get("category", "")
    crop_icon = CATEGORY_ICON.get(category, "crop")
    confidence = float(result.get("confidence", float(result.get("score", 0.0)) / 100.0))
    confidence = max(0.0, min(1.0, confidence))
    model_name = result.get("model_name", "Random Forest")
    top_reason = _leading_reason(explanation)

    return f"""
    <section class="result-card">
      <div class="result-accent"></div>
      <div class="result-main">
        <div class="crop-emblem">{icon_svg(crop_icon, 50)}</div>
        <div class="result-copy">
          <div class="result-eyebrow">
            {status_pill("MODEL PREDICTION", "success")}
            <span class="result-source">{escape(model_name)} classifier</span>
          </div>
          <h2>{escape(result.get('crop', ''))}</h2>
          <p>{escape(result.get('description', ''))}</p>
          <div class="result-tags">
            <span class="data-tag">{escape(category)}</span>
            <span class="data-tag">{escape(result.get('season', ''))}</span>
            <span class="data-tag">{escape(model_name)}</span>
          </div>
        </div>
        <div class="result-score">
          <div class="score-ring" style="--score:{confidence * 100:.1f}">
            <div class="score-ring-inner">
              <strong>{confidence * 100:.1f}%</strong>
              <span>model<br>confidence</span>
            </div>
          </div>
          <span class="score-caption">Class probability</span>
        </div>
      </div>
      <div class="result-insight">
        <span class="result-insight-icon">{icon_svg('insights', 18)}</span>
        <div><strong>Strongest signal:</strong> {escape(top_reason)}</div>
      </div>
      <div class="result-disclaimer">
        {icon_svg('info', 15)}
        <span>Statistical model guidance. Confirm with local soil tests and agronomic advice before planting.</span>
      </div>
    </section>
    """


def _reason_sentence(row: pd.Series) -> str:
    value = float(row["contribution"])
    direction = "increased" if value >= 0 else "decreased"
    return (
        f"{row['feature']} ({row['display_value']}) {direction} the "
        f"{row['crop']} score (SHAP {value:+.3f})."
    )


def _why_html(explanation: pd.DataFrame | None, crop: str) -> str:
    if explanation is None or explanation.empty:
        return f"""
        <div class="why-card">
          <div class="why-header">
            <span class="why-icon">{icon_svg('brain', 19)}</span>
            <div><h3>Why is this crop recommended?</h3><span>SHAP explanation unavailable</span></div>
          </div>
          <p class="why-intro">
            The prediction is valid, but the SHAP explainer could not be loaded for this
            session. Open the Explainable AI page for the full explanation interface.
          </p>
        </div>
        """

    top = explanation.sort_values("abs_contribution", ascending=False).head(3).copy()
    top["crop"] = crop
    reasons = "".join(
        f"""
        <li>
          <span class="reason-check">{icon_svg('check', 14)}</span>
          <span>{escape(_reason_sentence(row))}</span>
        </li>
        """
        for _, row in top.iterrows()
    )
    return f"""
    <div class="why-card">
      <div class="why-header">
        <span class="why-icon">{icon_svg('brain', 19)}</span>
        <div>
          <h3>Why is this crop recommended?</h3>
          <span>Top SHAP contributions for {escape(crop)}</span>
        </div>
      </div>
      <p class="why-intro">
        SHAP values measure how each entered condition shifted this crop's model score
        relative to the model's expected output. Positive values support the prediction;
        negative values work against it.
      </p>
      <ul class="reason-list">{reasons}</ul>
      <div class="why-pending">
        {icon_svg('check', 15)}
        <span>Computed from the integrated Random Forest model</span>
      </div>
    </div>
    """


def render_result(
    result: dict,
    explanation: pd.DataFrame | None = None,
    current_values: Mapping[str, float] | None = None,
) -> None:
    """Render the full prediction result, explanations and download controls."""

    if current_values is not None:
        changed = any(
            abs(float(current_values[key]) - float(result["inputs"][key])) > 1e-9
            for key in FEATURE_ORDER
        )
        if changed:
            st.info(
                "The input values have changed since this prediction was generated. "
                "Select “Generate Crop Recommendation” to refresh the result.",
                icon=":material/sync:",
            )

    html_block(_result_card_html(result, explanation))

    chart_column, reason_column = st.columns([1.05, 1], gap="large")
    with chart_column:
        with st.container(border=True, key="panel_glass_result_candidates"):
            charts.show_chart(
                charts.class_probability_chart(result.get("top_alternatives", [])),
                key="result_class_probabilities",
            )
            st.caption(
                "Predicted class probabilities from the Random Forest classifier. "
                "The five highest-scoring classes are shown."
            )
    with reason_column:
        html_block(_why_html(explanation, result["crop"]))

    html_block('<div class="result-actions-spacer"></div>')
    shap_column, summary_column, download_column = st.columns([1.15, 1, 1], gap="small")
    with shap_column:
        if st.button(
            "View SHAP Explanation",
            key="view_shap_explanation",
            icon=":material/psychology:",
            type="primary",
            width="stretch",
            help="Open the Explainable AI page using this prediction's inputs.",
        ):
            st.session_state["shap_crop_select"] = result["crop"]
            navigate_to("explainable_ai")
    with summary_column:
        st.button(
            "View Input Summary",
            key="toggle_input_summary",
            icon=":material/table_rows:",
            on_click=_toggle_input_summary,
            width="stretch",
        )
    with download_column:
        st.download_button(
            "Download Report",
            data=build_report(result, explanation),
            file_name=report_filename(),
            mime="text/markdown",
            key="download_report",
            icon=":material/download:",
            width="stretch",
            help="Download the prediction, probability ranking and SHAP explanation as Markdown.",
        )

    if st.session_state.get("show_input_summary", False):
        html_block('<div class="result-actions-spacer-small"></div>')
        with st.container(border=True, key="panel_neu_input_summary"):
            st.markdown("#### Input summary")
            summary = inputs_dataframe(result["inputs"])
            st.dataframe(summary, width="stretch", hide_index=True)
            st.caption(
                "Values stored with this prediction. Typical ranges are the central "
                "5th-95th percentile band of the integrated dataset."
            )

    with st.expander("How to read this result", icon=":material/lightbulb:"):
        st.markdown(
            """
            **Prediction source:** the saved Random Forest classifier in
            `models/best_crop_model.pkl`, trained on the integrated Pakistan crop dataset.

            **Confidence:** the model's probability for the selected crop. A high value
            means the forest's trees agree, not that the crop is guaranteed to succeed.

            **Explanation:** `backend.shap_explainer.explain_prediction` computes SHAP
            values for the predicted class. Positive values push that class upward;
            negative values push it downward.

            Always combine the recommendation with local soil tests, water availability
            and agronomic guidance.
            """
        )


def render_empty_result() -> None:
    empty_state(
        title="Your recommendation will appear here",
        description=(
            "Enter the seven soil and environmental values, then select "
            "“Generate Crop Recommendation” to run the trained model."
        ),
        note="Random Forest classifier · 10 crop classes · SHAP explanation included",
        illustration=True,
    )
