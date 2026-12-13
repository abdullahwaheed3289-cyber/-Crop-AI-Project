"""About Project page."""

from __future__ import annotations

from html import escape

import streamlit as st

from backend.data_loader import dataset_summary
from backend.model_evaluation import get_selected_model, load_evaluation_results
from components.cards import callout, module_card, team_card
from components.header import render_page_header, section_heading
from components.icons import icon_svg
from config import (
    COURSE,
    COURSE_INSTRUCTOR,
    DEPARTMENT,
    FOUNDER_NAME,
    FOUNDER_ROLE,
    PROJECT_DESCRIPTION,
    PROJECT_MODULES,
    PROJECT_REPO_URL,
    PROJECT_TITLE,
    SEMESTER,
    TEAM_MEMBERS,
    UNIVERSITY,
)
from components.markup import html_block


def _project_panel() -> None:
    html_block(
        f"""
        <section class="project-title-panel">
          <div class="project-eyebrow">Complex Engineering Problem · CEN4003</div>
          <h2>{escape(PROJECT_TITLE)}</h2>
          <p>{escape(PROJECT_DESCRIPTION)}</p>
        </section>
        """
    )
    html_block(
        f"""
        <div class="project-meta-grid">
          <div class="project-meta-item">
            <div class="project-meta-label">University</div>
            <div class="project-meta-value">{escape(UNIVERSITY)}</div>
          </div>
          <div class="project-meta-item">
            <div class="project-meta-label">Department</div>
            <div class="project-meta-value">{escape(DEPARTMENT)}</div>
          </div>
          <div class="project-meta-item">
            <div class="project-meta-label">Course</div>
            <div class="project-meta-value">{escape(COURSE)}</div>
          </div>
          <div class="project-meta-item">
            <div class="project-meta-label">Semester</div>
            <div class="project-meta-value">{escape(SEMESTER)}</div>
          </div>
          <div class="project-meta-item">
            <div class="project-meta-label">Instructor</div>
            <div class="project-meta-value">{escape(COURSE_INSTRUCTOR)}</div>
          </div>
          <div class="project-meta-item">
            <div class="project-meta-label">Project type</div>
            <div class="project-meta-value">Complex Engineering Problem (CEP)</div>
          </div>
          <div class="project-meta-item">
            <div class="project-meta-label">Focus</div>
            <div class="project-meta-value">Explainable AI · Data Mining</div>
          </div>
          <div class="project-meta-item">
            <div class="project-meta-label">Application</div>
            <div class="project-meta-value">Python · Streamlit</div>
          </div>
        </div>
        """
    )
    try:
        summary = dataset_summary()
        results = load_evaluation_results()
        selected = get_selected_model(results) if results else None
        records = f"{summary['rows']:,} records"
        crops = f"{summary['classes']} crop classes"
        accuracy = f"{selected.accuracy * 100:.1f}% test accuracy" if selected else "Model integrated"
    except Exception:
        records, crops, accuracy = "Integrated dataset", "10 crop classes", "Model integrated"

    html_block(
        f"""
        <div class="info-strip">
          <span class="info-chip">{escape(records)}</span>
          <span class="info-chip">{escape(crops)}</span>
          <span class="info-chip">{escape(accuracy)}</span>
          <span class="info-chip">Random Forest · SHAP</span>
          <span class="info-chip">SDG 9 · Industry, Innovation and Infrastructure</span>
        </div>
        """
    )


def _scope() -> None:
    section_heading(
        "Project Modules",
        "The three integrated modules that make up the final decision-support system.",
        icon="workflow",
    )
    columns = st.columns(3, gap="medium")
    for column, module in zip(columns, PROJECT_MODULES):
        with column:
            module_card(module)

    callout(
        title="How the modules connect",
        text=(
            "Hassan Nisar prepares and analyses the dataset, M. Saifullah trains and compares "
            "the classifiers, Sarjeel Ahmed explains the selected model with SHAP, and "
            "ABDULLAH WAHEED integrates every output into this Streamlit interface. All four "
            "modules are connected in the current build."
        ),
        kind="success",
        icon="workflow",
    )


def _founder() -> None:
    html_block(
        f"""
        <div class="founder-panel">
          <span class="founder-mark">{icon_svg('shield', 26)}</span>
          <div>
            <div class="founder-label">Founder · Project Coordinator · Member 4</div>
            <h3>{escape(FOUNDER_NAME)}</h3>
            <p>{escape(FOUNDER_ROLE)}</p>
          </div>
        </div>
        """
    )


def _team() -> None:
    section_heading(
        "Project Team",
        "Member 4 is the founder and application lead; team details remain configurable in config.py.",
        icon="users",
    )
    first_row = st.columns(2, gap="medium")
    second_row = st.columns(2, gap="medium")
    columns = list(first_row) + list(second_row)
    for column, member in zip(columns, TEAM_MEMBERS):
        with column:
            team_card(member)

    callout(
        title=f"{FOUNDER_NAME} — {FOUNDER_ROLE}",
        text=(
            "This deliverable covers the Streamlit interface, integration layer, testing, "
            "repository management and demonstration readiness. It connects the real "
            "dataset, the saved Random Forest classifier, the evaluation metrics and the "
            "SHAP explainer into one application."
        ),
        kind="success",
        icon="layout",
    )


def _deliverables() -> None:
    section_heading(
        "Expected Project Deliverables",
        "The four outputs defined in the CEP brief.",
        icon="shield",
    )
    with st.container(border=True, key="panel_neu_deliverables"):
        deliverables = (
            (
                "01",
                "Preprocessed dataset and EDA report",
                "Cleaned data, feature analysis and visualisations from Hassan Nisar.",
            ),
            (
                "02",
                "Trained crop classification models",
                "Decision Tree, KNN and Random Forest comparison from M. Saifullah.",
            ),
            (
                "03",
                "Explainable AI module",
                "Global and local SHAP explanations from Sarjeel Ahmed.",
            ),
            (
                "04",
                "Interactive application and report",
                "This Streamlit decision-support system and the final project report.",
            ),
        )
        for number, title, description in deliverables:
            html_block(
                f"""
                <div class="deliverable-row">
                  <span class="deliverable-number">{escape(number)}</span>
                  <div><strong>{escape(title)}</strong><span>{escape(description)}</span></div>
                </div>
                """
            )


def _resources() -> None:
    section_heading(
        "Project Resources",
        f"Repository and demonstration resources managed by {FOUNDER_NAME}.",
        icon="github",
    )
    if PROJECT_REPO_URL:
        st.link_button(
            "Open project repository",
            PROJECT_REPO_URL,
            icon=":material/github:",
        )
    else:
        html_block(
            f"""
            <div class="resource-card">
              <span class="resource-icon">{icon_svg('github', 22)}</span>
              <div>
                <strong>Repository URL not configured</strong>
                <span>Add the final GitHub URL to <code>PROJECT_REPO_URL</code> in config.py.</span>
              </div>
            </div>
            """
        )
    st.caption(
        "The integrated build includes setup instructions, real evaluation results and a "
        "downloadable prediction report."
    )


def render() -> None:
    render_page_header(
        title="About the Project",
        subtitle=(
            "Project scope, system modules, team responsibilities and academic context."
        ),
        eyebrow="NUTECH · Computer Engineering",
        badge="Team project",
        badge_kind="info",
    )
    _project_panel()
    _scope()
    _founder()
    _team()
    _deliverables()
    _resources()
