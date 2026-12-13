"""Machine Learning Model Evaluation page — real metrics."""

from __future__ import annotations

from html import escape

import pandas as pd
import streamlit as st

from backend.model_evaluation import (
    EvaluationFormatError,
    get_selected_model,
    load_evaluation_results,
)
from components import charts
from components.cards import callout, empty_state, info_card, stat_card
from components.header import render_page_header, section_heading
from components.icons import icon_svg
from components.markup import html_block


METRIC_DEFINITIONS = (
    (
        "Accuracy",
        "Proportion of all crop predictions that are correct.",
        "target",
    ),
    (
        "Precision",
        "Of the records predicted as a crop, how many truly belong to it.",
        "check",
    ),
    (
        "Recall",
        "Of the records that truly belong to a crop, how many were found.",
        "search",
    ),
    (
        "F1-score",
        "A balance between precision and recall in one metric.",
        "performance",
    ),
)


def _models_overview() -> None:
    section_heading(
        "Algorithms Under Comparison",
        "The three classification algorithms evaluated on the held-out test set.",
        icon="brain",
    )
    columns = st.columns(3, gap="medium")
    descriptions = (
        (
            "Decision Tree",
            "A rule-based classifier that splits data into interpretable decision branches.",
            "layout",
            "emerald",
        ),
        (
            "K-Nearest Neighbors",
            "A distance-based classifier that uses the labels of similar training records.",
            "target",
            "blue",
        ),
        (
            "Random Forest",
            "An ensemble of decision trees that combines many weak learners.",
            "crop",
            "forest",
        ),
    )
    for column, (title, description, icon, accent) in zip(columns, descriptions):
        with column:
            info_card(icon, title, description, accent=accent)


def _metric_definitions() -> None:
    section_heading(
        "Evaluation Metrics",
        "Definitions used in the model comparison.",
        icon="guide",
    )
    columns = st.columns(4, gap="medium")
    for column, (title, description, icon) in zip(columns, METRIC_DEFINITIONS):
        with column:
            html_block(
                f"""
                <div class="guide-step-card">
                  <div class="guide-step-number">{icon_svg(icon, 14)}</div>
                  <div><h3>{escape(title)}</h3><p>{escape(description)}</p></div>
                </div>
                """
            )


def _metrics_overview(results) -> None:
    generated = f" Generated {results.generated_at}." if results.generated_at else ""
    callout(
        title="Evaluation results loaded",
        text=(
            "Accuracy, precision, recall and F1-score are read from "
            f"reports/model_metrics.json.{generated}"
        ),
        kind="success",
    )

    rows = []
    for model in results.models:
        rows.append(
            {
                "Model": model.name,
                "Accuracy": f"{model.accuracy * 100:.2f}%",
                "Precision": f"{model.precision * 100:.2f}%",
                "Recall": f"{model.recall * 100:.2f}%",
                "F1-score": f"{model.f1 * 100:.2f}%",
                "Selected": "Yes" if model.is_selected else "",
            }
        )
    table = pd.DataFrame(rows)

    with st.container(border=True, key="panel_glass_model_table"):
        st.markdown("**Model comparison table**")
        st.dataframe(table, width="stretch", hide_index=True)
        st.caption(
            "Macro-averaged precision, recall and F1 across all ten crop classes. "
            "The selected row has the highest test accuracy."
        )
        if results.notes:
            st.info(results.notes, icon=":material/notes:")

    section_heading(
        "Metric Comparison Charts",
        "Side-by-side comparison of the three classification algorithms.",
        icon="chart",
    )
    metric_specs = (
        ("accuracy", "Accuracy"),
        ("precision", "Precision"),
        ("recall", "Recall"),
        ("f1", "F1-score"),
    )
    for index in range(0, 4, 2):
        columns = st.columns(2, gap="large")
        for column, (metric_key, metric_label) in zip(columns, metric_specs[index : index + 2]):
            with column:
                with st.container(border=True, key=f"panel_glass_metric_actual_{metric_key}"):
                    charts.show_chart(
                        charts.metric_comparison_chart(results, metric_key, metric_label),
                        key=f"metric_actual_{metric_key}",
                    )


def _selected_model(results) -> None:
    selected = get_selected_model(results)
    section_heading(
        "Selected Best-Performing Model",
        "The algorithm with the highest held-out accuracy.",
        icon="target",
    )
    if selected is None:
        with st.container(border=True, key="panel_neu_model_no_selection"):
            empty_state(
                title="No model flagged as selected",
                description=(
                    "Metrics are loaded, but the evaluation file does not mark a selected "
                    "model. Add a 'selected_model' field once the comparison is final."
                ),
                icon="performance",
            )
        return

    html_block(
        f"""
        <div class="selected-model-card">
          <div class="selected-model-head">
            <span class="selected-model-icon">{icon_svg('target', 25)}</span>
            <div>
              <span>Selected model</span>
              <h2>{escape(selected.name)}</h2>
            </div>
            <span class="status-pill status-success">Highest test accuracy</span>
          </div>
          <p>
            The Random Forest ensemble produced the strongest overall results on the
            held-out evaluation set and powers the live Crop Recommendation page. Its
            predictions are explained locally with SHAP.
          </p>
        </div>
        """
    )
    columns = st.columns(4, gap="small")
    metric_cards = (
        ("Accuracy", selected.accuracy, "target"),
        ("Precision", selected.precision, "check"),
        ("Recall", selected.recall, "search"),
        ("F1-score", selected.f1, "performance"),
    )
    for column, (label, value, icon) in zip(columns, metric_cards):
        with column:
            stat_card(icon, label, f"{value * 100:.2f}", "%", "Held-out test set", "emerald")


def _per_class(results) -> None:
    if not results.per_class:
        return
    section_heading(
        "Per-Class Performance",
        "How the selected model performs for each crop class.",
        icon="crop",
    )
    table_column, chart_column = st.columns([1.05, 1.25], gap="large")
    with table_column:
        with st.container(border=True, key="panel_glass_per_class_table"):
            rows = []
            for entry in results.per_class:
                rows.append(
                    {
                        "Crop": entry.get("label", ""),
                        "Precision": f"{float(entry.get('precision', 0)) * 100:.1f}%",
                        "Recall": f"{float(entry.get('recall', 0)) * 100:.1f}%",
                        "F1-score": f"{float(entry.get('f1', 0)) * 100:.1f}%",
                        "Support": int(entry.get("support", 0)),
                    }
                )
            st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
            st.caption(
                "Support is the number of held-out records for each crop. "
                "Mustard and Sugarcane are the only classes below perfect precision."
            )
    with chart_column:
        with st.container(border=True, key="panel_glass_per_class_chart"):
            charts.show_chart(
                charts.per_class_metric_chart(results.per_class),
                key="per_class_metrics",
            )


def _confusion_matrix(results) -> None:
    if not results.confusion_matrix or not results.class_labels:
        return
    section_heading(
        "Confusion Matrix",
        "Actual versus predicted crop classes on the 200 held-out records.",
        icon="chart",
    )
    with st.container(border=True, key="panel_glass_confusion_matrix"):
        charts.show_chart(
            charts.confusion_matrix_heatmap(
                results.class_labels, results.confusion_matrix
            ),
            key="confusion_matrix",
        )
        st.caption(
            "Diagonal cells are correct predictions. Off-diagonal cells show where the "
            "model confused one crop with another."
        )


def _method_notes(results) -> None:
    dataset = results.dataset or {}
    with st.expander("Evaluation methodology", icon=":material/hub:"):
        st.markdown(
            f"""
            **Dataset:** {dataset.get('rows', 1000):,} records · {dataset.get('features', 7)} features ·
            {dataset.get('classes', 10)} crop classes

            **Split:** {dataset.get('split', '80/20 stratified, random_state=42')}
            ({dataset.get('train_rows', 800):,} train · {dataset.get('test_rows', 200):,} test records)

            **Test file:** `{dataset.get('x_test_file', 'data/X_test.csv')}` matches the
            held-out partition exactly.

            **Metrics:** Accuracy plus macro-averaged precision, recall and F1. Per-class
            scores and the confusion matrix are stored in `reports/model_metrics.json`.
            """
        )
        if results.generated_at:
            st.caption(f"Metrics generated {results.generated_at}.")


def render() -> None:
    try:
        results = load_evaluation_results()
        load_error = None
    except EvaluationFormatError as exc:
        results = None
        load_error = str(exc)

    selected = get_selected_model(results) if results else None
    badge = f"{selected.accuracy * 100:.1f}% accuracy" if selected else "Metrics unavailable"

    render_page_header(
        title="Machine Learning Model Evaluation",
        subtitle=(
            "Compare Decision Tree, K-Nearest Neighbors and Random Forest using "
            "accuracy, precision, recall and F1-score on the held-out test set."
        ),
        eyebrow="Classification module",
        badge=badge,
        badge_kind="success" if results else "info",
    )

    _models_overview()

    if load_error:
        callout(
            title="Evaluation file could not be read",
            text=(
                f"{load_error} Restore reports/model_metrics.json to reconnect the "
                "model comparison."
            ),
            kind="info",
        )
        return

    if results is None:
        callout(
            title="Evaluation results not found",
            text=(
                "reports/model_metrics.json is missing, so no metric values are shown. "
                "Regenerate the evaluation file from the integrated model to reconnect this page."
            ),
            kind="info",
        )
        with st.container(border=True, key="panel_neu_model_missing"):
            empty_state(
                title="Metrics file missing",
                description=(
                    "Run the evaluation script against data/crop_recommendation.csv to "
                    "recreate the comparison."
                ),
                icon="performance",
            )
        return

    _metrics_overview(results)
    _selected_model(results)
    _per_class(results)
    _confusion_matrix(results)
    _metric_definitions()
    _method_notes(results)
