"""Application entry point.

Run from the project root with:

    streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from config import IMAGES_DIR

st.set_page_config(
    page_title="CropSense AI · Intelligent Crop Recommendation",
    page_icon=str(IMAGES_DIR / "favicon.png"),
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": (
            "Explainable Data Mining-Based Intelligent Crop Recommendation System — "
            "NUTECH CEN4003. Random Forest predictions with SHAP explanations."
        )
    },
)

from components.theme import inject_css, render_footer  # noqa: E402
from components.sidebar import render_sidebar  # noqa: E402
from pages import (  # noqa: E402
    about,
    crop_recommendation,
    dashboard,
    data_insights,
    explainable_ai,
    model_performance,
    user_guide,
)

PAGE_RENDERERS = {
    "dashboard": dashboard.render,
    "crop_recommendation": crop_recommendation.render,
    "explainable_ai": explainable_ai.render,
    "data_insights": data_insights.render,
    "model_performance": model_performance.render,
    "about": about.render,
    "user_guide": user_guide.render,
}


def main() -> None:
    inject_css()
    active_page = render_sidebar()
    renderer = PAGE_RENDERERS.get(active_page, dashboard.render)
    renderer()
    render_footer()


if __name__ == "__main__":
    main()
