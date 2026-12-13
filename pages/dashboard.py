"""Home / Dashboard page."""

from __future__ import annotations

import streamlit as st

from backend.data_loader import dataset_summary, feature_means, get_dataset
from backend.model_evaluation import get_selected_model, load_evaluation_results
from components import charts
from components.cards import (
    callout,
    feature_progress_rows,
    info_card,
    stat_card,
    workflow_steps,
)
from components.header import render_page_header, section_heading
from components.icons import icon_svg
from components.markup import html_block
from components.sidebar import navigate_to
from config import (
    APP_NAME,
    APP_TAGLINE,
    COURSE,
    FEATURE_SPECS,
    IMAGES_DIR,
    SEMESTER,
    UNIVERSITY,
)
from frontend.crop_catalog import CROP_NAMES


WORKFLOW_STEPS = (
    {
        "title": "Enter soil and environmental parameters",
        "description": "Provide nitrogen, phosphorus, potassium, temperature, humidity, pH and rainfall.",
        "icon": "layout",
    },
    {
        "title": "Validate the seven input values",
        "description": "Check numeric bounds and flag values outside the dataset's central range.",
        "icon": "cpu",
    },
    {
        "title": "Score all crop classes",
        "description": "The trained Random Forest returns a probability for each of the ten crops.",
        "icon": "brain",
    },
    {
        "title": "Generate a crop recommendation",
        "description": "Return the highest-probability crop with the full ranking of alternatives.",
        "icon": "crop",
    },
    {
        "title": "Explain the prediction with SHAP",
        "description": "Show which inputs pushed the recommended crop's score up or down.",
        "icon": "shap",
    },
    {
        "title": "Support agricultural decision-making",
        "description": "Combine prediction, probability and explanations for informed crop planning.",
        "icon": "shield",
    },
)


def _selected_accuracy() -> tuple[float | None, str]:
    try:
        results = load_evaluation_results()
    except Exception:
        return None, "—"
    if results is None:
        return None, "—"
    selected = get_selected_model(results)
    if selected is None:
        return None, "—"
    return selected.accuracy, f"{selected.accuracy * 100:.1f}%"


def _hero() -> None:
    left, right = st.columns([1.25, 1], gap="large", vertical_alignment="center")
    with left:
        html_block(
            f"""
            <div class="hero-panel">
              <span class="hero-kicker">{icon_svg('leaf', 13)} Welcome to CropSense AI</span>
              <h2>Use soil and weather data to choose a crop with confidence.</h2>
              <p>
                This workspace uses soil nutrients and weather conditions to recommend a
                suitable crop, then shows the SHAP values behind the model's choice.
              </p>
              <div class="hero-chips">
                <span class="hero-chip">{icon_svg('database', 13)} 1,000 field records</span>
                <span class="hero-chip">{icon_svg('crop', 13)} 10 crop classes</span>
                <span class="hero-chip">{icon_svg('shap', 13)} Local SHAP explanations</span>
              </div>
              <div class="hero-footnote">
                {icon_svg('check', 13)} Random Forest model connected · SHAP explainer active
              </div>
            </div>
            """
        )
        html_block('<div class="result-actions-spacer"></div>')
        if st.button(
            "Start Crop Recommendation",
            key="dashboard_start_cta",
            type="primary",
            icon=":material/agriculture:",
            width="stretch",
        ):
            navigate_to("crop_recommendation")
        st.caption(
            "Open the input workspace to run the trained model and inspect its explanation."
        )

    with right:
        hero_path = IMAGES_DIR / "hero-agriculture.svg"
        st.image(str(hero_path), width="stretch")


def _overview() -> None:
    section_heading(
        "Agricultural Overview",
        "Dataset-wide soil and climate statistics with the crop category balance.",
        icon="insights",
    )
    dataset = get_dataset()
    means = feature_means()

    soil_column, environment_column = st.columns([1.05, 1], gap="large")
    with soil_column:
        with st.container(border=True, key="panel_neu_dashboard_soil"):
            st.markdown("**Average soil nutrients**")
            charts.show_chart(
                charts.soil_nutrient_summary(dataset), key="dashboard_soil_summary"
            )
            max_values = {
                "N": FEATURE_SPECS["N"].max_value,
                "P": FEATURE_SPECS["P"].max_value,
                "K": FEATURE_SPECS["K"].max_value,
            }
            feature_progress_rows(
                [
                    {
                        "label": spec.short_label,
                        "value": f"{means[key]:.1f} kg/ha",
                        "percent": means[key] / max_values[key] * 100,
                    }
                    for key, spec in (
                        ("N", FEATURE_SPECS["N"]),
                        ("P", FEATURE_SPECS["P"]),
                        ("K", FEATURE_SPECS["K"]),
                    )
                ]
            )
            st.caption("Means computed from data/crop_recommendation.csv.")

    with environment_column:
        with st.container(border=True, key="panel_neu_dashboard_env"):
            st.markdown("**Environmental conditions overview**")
            top_left, top_right = st.columns(2, gap="small")
            with top_left:
                stat_card(
                    "temperature",
                    "Temperature",
                    f"{means['temperature']:.1f}",
                    "°C",
                    "Dataset average",
                    "gold",
                )
            with top_right:
                stat_card(
                    "humidity",
                    "Humidity",
                    f"{means['humidity']:.1f}",
                    "%",
                    "Dataset average",
                    "blue",
                )
            bottom_left, bottom_right = st.columns(2, gap="small")
            with bottom_left:
                stat_card(
                    "rainfall",
                    "Rainfall",
                    f"{means['rainfall']:.0f}",
                    "mm",
                    "Dataset average",
                    "emerald",
                )
            with bottom_right:
                stat_card(
                    "ph",
                    "Soil pH",
                    f"{means['ph']:.2f}",
                    "",
                    "Dataset average",
                    "forest",
                )
            st.caption("Computed from the integrated 1,000-record dataset.")

    category_column, correlation_column = st.columns([1, 1.16], gap="large")
    with category_column:
        with st.container(border=True, key="panel_glass_dashboard_category"):
            charts.show_chart(
                charts.crop_category_donut(dataset), key="dashboard_category_distribution"
            )
            st.caption("Crop labels grouped into pulses, cereals, cash crops, oilseeds and tubers.")
    with correlation_column:
        with st.container(border=True, key="panel_glass_dashboard_correlation"):
            charts.show_chart(
                charts.correlation_heatmap(dataset), key="dashboard_correlation_heatmap"
            )
            st.caption("Pearson correlation between the seven numeric features.")


def render() -> None:
    render_page_header(
        title=APP_NAME,
        subtitle=APP_TAGLINE,
        eyebrow=f"{UNIVERSITY} · {COURSE} · {SEMESTER}",
        badge="Integrated build",
        badge_kind="success",
    )

    callout(
        title="Integrated application",
        text=(
            "The dashboard, data explorer, model metrics and SHAP explanations are "
            "connected to the real Pakistan crop dataset and the saved Random Forest "
            "classifier. No synthetic preview data is used."
        ),
        kind="success",
    )

    _hero()

    summary = dataset_summary()
    accuracy, accuracy_text = _selected_accuracy()

    section_heading(
        "Project at a Glance",
        "Dataset, model and explanation facts from the integrated artefacts.",
        icon="dashboard",
    )
    card_columns = st.columns(4, gap="medium")
    card_content = (
        (
            "database",
            "Field Records",
            "Cleaned Pakistan crop dataset records used to train and evaluate the models.",
            f"{summary['rows']:,}",
            "emerald",
        ),
        (
            "crop",
            "Crop Classes",
            "Distinct crop labels predicted by the classifier: "
            + ", ".join(CROP_NAMES[:5])
            + " and more.",
            f"{summary['classes']}",
            "gold",
        ),
        (
            "brain",
            "Models Compared",
            "Decision Tree, K-Nearest Neighbors and Random Forest were trained and compared.",
            "3",
            "forest",
        ),
        (
            "performance",
            "Random Forest Test Accuracy",
            "Held-out accuracy on the deterministic 80/20 stratified test split.",
            accuracy_text,
            "blue",
        ),
    )
    for column, (icon, title, description, value, accent) in zip(card_columns, card_content):
        with column:
            info_card(icon, title, description, value=value, accent=accent)

    _overview()

    section_heading(
        "How the System Works",
        "The steps behind each recommendation.",
        icon="workflow",
    )
    workflow_steps(WORKFLOW_STEPS)

    section_heading(
        "Ready to Explore?",
        "The crop recommendation workspace is the central feature of this application.",
        icon="crop",
    )
    with st.container(border=True, key="panel_glass_dashboard_cta"):
        text_column, action_column = st.columns([1.7, 1], vertical_alignment="center")
        with text_column:
            st.markdown(
                """
                **Enter your field conditions and receive a model-backed recommendation.**

                You can load an example profile, adjust all seven values, validate the
                inputs, inspect class probabilities, download a report and continue to the
                SHAP explanation interface.
                """
            )
        with action_column:
            if st.button(
                "Start Crop Recommendation",
                key="dashboard_bottom_cta",
                type="primary",
                icon=":material/arrow_forward:",
                width="stretch",
            ):
                navigate_to("crop_recommendation")
        st.caption(
            "Predictions are statistical guidance and should be confirmed with local soil tests."
        )
