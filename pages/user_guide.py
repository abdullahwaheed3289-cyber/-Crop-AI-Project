"""Help / User Guide page."""

from __future__ import annotations

from html import escape

import pandas as pd
import streamlit as st

from components.cards import callout
from components.header import render_page_header, section_heading
from components.icons import icon_svg
from components.markup import html_block
from components.sidebar import navigate_to
from config import FEATURE_ORDER, FEATURE_SPECS


QUICK_START = (
    (
        "Open the application",
        "Run `streamlit run app.py` in the project folder, then open the local address shown in the terminal.",
        "layout",
    ),
    (
        "Choose a starting point",
        "Load a rice, wheat or cotton example profile, or enter your own nitrogen, phosphorus, potassium and pH values.",
        "soil",
    ),
    (
        "Add environmental values",
        "Enter temperature, humidity and rainfall with the units shown next to each field.",
        "temperature",
    ),
    (
        "Check for warnings",
        "Values outside the central dataset range produce a warning. Correct any red error messages.",
        "warning",
    ),
    (
        "Generate the recommendation",
        "Select “Generate Crop Recommendation” to run the Random Forest and review model confidence.",
        "crop",
    ),
    (
        "Explore the explanation",
        "Open “View SHAP Explanation” to see which inputs pushed the recommended crop's score up or down.",
        "shap",
    ),
)

FAQ_ITEMS = (
    (
        "What is nitrogen?",
        (
            "Nitrogen is a soil nutrient that helps plants grow leaves, stems and proteins. "
            "The input is the amount available in the soil, measured in kilograms per hectare "
            "(kg/ha)."
        ),
    ),
    (
        "Why are phosphorus and potassium important?",
        (
            "Phosphorus supports roots, flowering and energy transfer. Potassium helps with "
            "water regulation, stress tolerance and crop quality. Their available amounts in "
            "the soil are entered separately."
        ),
    ),
    (
        "What does soil pH mean?",
        (
            "Soil pH describes how acidic or alkaline the soil is on a scale from 0 to 14. "
            "A value near 7 is neutral. Below 7 is acidic; above 7 is alkaline. pH affects "
            "how easily plant roots can take up nutrients."
        ),
    ),
    (
        "What is crop recommendation?",
        (
            "Crop recommendation is a decision-support task. It uses soil and environmental "
            "information to suggest crops that may suit the field conditions. A recommendation "
            "is guidance, not a guarantee or a replacement for local agronomic advice."
        ),
    ),
    (
        "What is machine learning?",
        (
            "Machine learning is a way of building a computer model from examples. In this "
            "project, classification models learn patterns from agricultural records that "
            "contain the seven input values and a known crop label."
        ),
    ),
    (
        "What is SHAP?",
        (
            "SHAP stands for SHapley Additive exPlanations. It is an Explainable AI method "
            "that estimates how much each input feature contributed to a particular model "
            "output. It helps show why a model leaned toward one crop rather than another."
        ),
    ),
    (
        "Why does the system explain its predictions?",
        (
            "Agricultural decisions can affect resources and livelihoods. Explanations make "
            "the model easier to inspect, help users notice unexpected behaviour and support "
            "more informed decision-making. A prediction without context is difficult to trust."
        ),
    ),
    (
        "Are the results real model predictions?",
        (
            "Yes. The recommendation comes from the saved Random Forest classifier trained on "
            "the integrated 1,000-record Pakistan crop dataset, and the explanations are SHAP "
            "values computed from that model. Confidence is a class probability, not a guarantee "
            "of field success."
        ),
    ),
)


def _quick_start() -> None:
    section_heading(
        "Quick Start",
        "Follow these six steps to explore the application.",
        icon="guide",
    )
    for start in range(0, len(QUICK_START), 3):
        columns = st.columns(3, gap="medium")
        for offset, (column, (title, text, _icon)) in enumerate(
            zip(columns, QUICK_START[start : start + 3])
        ):
            with column:
                html_block(
                    f"""
                    <div class="guide-step-card">
                      <div class="guide-step-number">{start + offset + 1:02d}</div>
                      <div><h3>{escape(title)}</h3><p>{escape(text)}</p></div>
                    </div>
                    """
                )

    action_left, action_right, _ = st.columns([1, 1, 1.2], gap="small")
    with action_left:
        if st.button(
            "Open Crop Recommendation",
            key="guide_open_crop",
            type="primary",
            icon=":material/agriculture:",
            width="stretch",
        ):
            navigate_to("crop_recommendation")
    with action_right:
        if st.button(
            "Open SHAP Guide",
            key="guide_open_shap",
            icon=":material/psychology:",
            width="stretch",
        ):
            navigate_to("explainable_ai")


def _parameter_guide() -> None:
    section_heading(
        "Understanding the Seven Inputs",
        "Descriptions, units and dataset ranges for every agricultural parameter.",
        icon="soil",
    )
    rows = []
    for key in FEATURE_ORDER:
        spec = FEATURE_SPECS[key]
        range_unit = f" {spec.unit}" if spec.unit else ""
        rows.append(
            {
                "Parameter": spec.short_label,
                "Unit": spec.unit or "—",
                "What it describes": spec.description,
                "Typical range": (
                    f"{spec.typical_min:g} – {spec.typical_max:g}{range_unit}"
                ),
            }
        )
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    st.caption(
        "Typical ranges are the central 5th-95th percentile band of the integrated "
        "dataset. Hard input bounds are the observed dataset minimum and maximum."
    )

    columns = st.columns(3, gap="medium")
    guidance = (
        (
            "Soil nutrients",
            "Nitrogen, phosphorus and potassium are entered in kg/ha. Use values from a soil "
            "test where possible rather than guessing.",
            "soil",
        ),
        (
            "Climate conditions",
            "Temperature is in °C, humidity is a percentage from 0 to 100, and rainfall is "
            "in millimetres for the growing period.",
            "temperature",
        ),
        (
            "Soil pH",
            "Use the 0–14 scale. Around 7 is neutral; lower values are acidic and higher "
            "values are alkaline.",
            "ph",
        ),
    )
    for column, (title, text, icon) in zip(columns, guidance):
        with column:
            html_block(
                f"""
                <div class="guide-step-card">
                  <div class="guide-step-number">{icon_svg(icon, 14)}</div>
                  <div><h3>{escape(title)}</h3><p>{escape(text)}</p></div>
                </div>
                """
            )


def _results_guide() -> None:
    section_heading(
        "Understanding Results and Explanations",
        "What each part of the interface means.",
        icon="target",
    )
    columns = st.columns(2, gap="large")
    with columns[0]:
        with st.container(border=True, key="panel_neu_guide_recommendation"):
            st.markdown("#### Reading the recommendation")
            st.markdown(
                """
                - **Recommended crop** is the highest-probability class from the Random Forest.
                - **Model confidence** is that class's predicted probability.
                - **Top class probabilities** compare the five strongest crop classes.
                - **Why is this crop recommended?** lists the three largest SHAP contributions.
                - **Download Report** saves the prediction, probabilities and SHAP table.
                """
            )
    with columns[1]:
        with st.container(border=True, key="panel_neu_guide_shap"):
            st.markdown("#### Reading SHAP explanations")
            st.markdown(
                """
                - **Global importance** ranks features by mean absolute SHAP value.
                - **Local contributions** explain one selected crop and one input set.
                - **Positive** means the feature pushes that crop's output upward.
                - **Negative** means it pushes the output downward.
                - Direction is relative to the selected model output — it does not mean a
                  field condition is universally good or bad.
                """
            )

    callout(
        title="Model and explanation are both live",
        text=(
            "The Random Forest classifier produces predictions and class probabilities. "
            "SHAP values from the same model explain both global importance and individual "
            "recommendations."
        ),
        kind="success",
    )


def _faq() -> None:
    section_heading(
        "Frequently Asked Questions",
        "Straightforward answers for first-time users and project evaluators.",
        icon="guide",
    )
    for question, answer in FAQ_ITEMS:
        with st.expander(question, icon=":material/help_outline:"):
            st.write(answer)


def _troubleshooting() -> None:
    section_heading(
        "Troubleshooting",
        "Common issues and what to check.",
        icon="warning",
    )
    items = (
        (
            "The Generate button is disabled",
            "One or more input values are missing or outside the allowed range. Read the red "
            "message below the form and correct the value.",
        ),
        (
            "The model could not be loaded",
            "Confirm that models/best_crop_model.pkl exists and that scikit-learn and joblib "
            "are installed from requirements.txt.",
        ),
        (
            "The dataset is not shown",
            "Confirm that data/crop_recommendation.csv exists and contains the columns "
            "N, P, K, temperature, humidity, ph, rainfall and label.",
        ),
        (
            "Streamlit does not start",
            "Confirm the dependencies from requirements.txt are installed, then run "
            "`streamlit run app.py` from the project folder.",
        ),
    )
    for question, answer in items:
        with st.expander(question, icon=":material/build:"):
            st.write(answer)


def render() -> None:
    render_page_header(
        title="Help and User Guide",
        subtitle=(
            "A beginner-friendly guide to entering agricultural conditions, reading results "
            "and understanding SHAP explanations."
        ),
        eyebrow="User guide",
        badge="Start here",
        badge_kind="info",
    )
    callout(
        title="This guide matches the integrated build",
        text=(
            "The screens are fully interactive and connected to the real dataset, trained "
            "Random Forest model, evaluation metrics and SHAP explainer."
        ),
        kind="success",
    )

    getting_started, parameters, results, faq = st.tabs(
        ["Getting started", "Parameter guide", "Results & SHAP", "FAQ"]
    )
    with getting_started:
        _quick_start()
        _troubleshooting()
    with parameters:
        _parameter_guide()
    with results:
        _results_guide()
    with faq:
        _faq()
