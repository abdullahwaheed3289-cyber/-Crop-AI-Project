"""Agricultural Data Insights page — real dataset exploration."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from backend.data_loader import (
    class_statistics,
    dataset_summary,
    get_dataset,
    label_counts,
)
from backend.preprocessing import DatasetFormatError, DatasetUnavailableError, dataset_status
from components import charts
from components.cards import callout, stat_card
from components.header import render_page_header, section_heading
from config import FEATURE_ORDER, FEATURE_SPECS


def _overview(frame: pd.DataFrame) -> None:
    section_heading(
        "Dataset Overview",
        "Shape and quality indicators for the integrated Pakistan crop dataset.",
        icon="database",
    )
    cards = st.columns(5, gap="small")
    values = (
        ("Rows", f"{len(frame):,}", "database", "Field records"),
        ("Input features", "7", "layout", "Agricultural parameters"),
        ("Crop labels", f"{frame['label'].nunique():,}", "crop", "Distinct crop classes"),
        ("Missing values", f"{int(frame.isna().sum().sum()):,}", "warning", "Blank cells"),
        ("Duplicate rows", f"{int(frame.duplicated().sum()):,}", "shield", "Exact duplicates"),
    )
    accents = ("emerald", "forest", "gold", "blue", "emerald")
    for column, (label, value, icon, description), accent in zip(cards, values, accents):
        with column:
            stat_card(icon, label, value, "", description, accent)
    st.caption("Computed from data/crop_recommendation.csv in the project workspace.")


def _distributions(frame: pd.DataFrame) -> None:
    section_heading(
        "Feature Distributions",
        "Histograms and boxplots show the spread and central tendency of every feature.",
        icon="insights",
    )
    for index in range(0, len(FEATURE_ORDER), 2):
        columns = st.columns(2, gap="large")
        for column, key in zip(columns, FEATURE_ORDER[index : index + 2]):
            with column:
                with st.container(border=True, key=f"panel_neu_hist_{key}"):
                    charts.show_chart(
                        charts.feature_histogram(frame, key), key=f"data_hist_{key}"
                    )
                    spec = FEATURE_SPECS[key]
                    st.caption(
                        f"{spec.short_label}: mean {frame[key].mean():.2f}"
                        + (f" {spec.unit}" if spec.unit else "")
                        + f", median {frame[key].median():.2f}"
                        + (f" {spec.unit}." if spec.unit else ".")
                    )


def _relationships(frame: pd.DataFrame) -> None:
    section_heading(
        "Relationships and Crop Balance",
        "Correlation, category composition and per-class record counts.",
        icon="chart",
    )
    heatmap_column, category_column = st.columns([1.2, 1], gap="large")
    with heatmap_column:
        with st.container(border=True, key="panel_glass_data_heatmap"):
            charts.show_chart(
                charts.correlation_heatmap(frame), key="data_correlation_heatmap"
            )
            st.caption("Pearson correlation ranges from -1 to +1.")
    with category_column:
        with st.container(border=True, key="panel_glass_data_donut"):
            charts.show_chart(
                charts.crop_category_donut(frame), key="data_category_donut"
            )
            st.caption("Crop labels grouped into five agricultural categories.")

    with st.container(border=True, key="panel_glass_data_labels"):
        charts.show_chart(
            charts.crop_label_distribution(frame), key="data_label_distribution"
        )
        st.caption("The dataset is balanced: each crop class contains 100 records.")

    with st.expander("Crop class profiles", icon=":material/list_alt:"):
        stats = class_statistics().copy()
        for key in FEATURE_ORDER:
            stats[key] = stats[key].round(2)
        st.dataframe(
            stats.rename(columns={"crop": "Crop", "records": "Records"}),
            width="stretch",
            hide_index=True,
        )
        st.caption("Mean feature values per crop class across the integrated dataset.")

    with st.expander("Crop label counts", icon=":material/table_rows:"):
        st.dataframe(label_counts(), width="stretch", hide_index=True)


def _outliers(frame: pd.DataFrame) -> None:
    section_heading(
        "Outlier Inspection",
        "Boxplots use 1.5 x IQR whiskers; points beyond them are potential outliers.",
        icon="warning",
    )
    for index in range(0, len(FEATURE_ORDER), 2):
        columns = st.columns(2, gap="large")
        for column, key in zip(columns, FEATURE_ORDER[index : index + 2]):
            with column:
                with st.container(border=True, key=f"panel_neu_box_{key}"):
                    charts.show_chart(
                        charts.feature_boxplot(frame, key), key=f"data_box_{key}"
                    )
                    st.caption(
                        "Potential outliers are kept in the dataset; "
                        "tree-based models are less sensitive to feature scale."
                    )


def _dataset_tab(frame: pd.DataFrame) -> None:
    section_heading(
        "Dataset Preview and Schema",
        "A quick view of the records and columns feeding the application.",
        icon="database",
    )
    preview_column, schema_column = st.columns([1.5, 1], gap="large")
    with preview_column:
        with st.container(border=True, key="panel_neu_data_preview"):
            st.markdown("**First 15 records**")
            st.dataframe(frame.head(15), width="stretch", hide_index=True)

    with schema_column:
        with st.container(border=True, key="panel_neu_data_schema"):
            st.markdown("**Column schema**")
            schema_rows = []
            for key in FEATURE_ORDER:
                schema_rows.append(
                    {
                        "Column": key,
                        "Meaning": FEATURE_SPECS[key].short_label,
                        "Unit": FEATURE_SPECS[key].unit or "—",
                    }
                )
            schema_rows.extend(
                [
                    {"Column": "label", "Meaning": "Crop target", "Unit": "—"},
                    {"Column": "crop_category", "Meaning": "Display grouping", "Unit": "—"},
                ]
            )
            st.dataframe(pd.DataFrame(schema_rows), width="stretch", hide_index=True)

    st.download_button(
        "Download dataset (CSV)",
        data=frame.to_csv(index=False).encode("utf-8"),
        file_name="crop_recommendation_cleaned.csv",
        mime="text/csv",
        icon=":material/download:",
        help="Download the cleaned dataset currently loaded by the application.",
    )

    with st.expander("Data provenance and split", icon=":material/hub:"):
        summary = dataset_summary()
        st.markdown(
            f"""
            **Source file:** `{summary['path']}`
            **Rows:** {summary['rows']:,} · **Features:** {summary['features']} ·
            **Classes:** {summary['classes']}
            **Missing values:** {summary['missing_values']} · **Duplicates:** {summary['duplicate_rows']}

            The evaluation uses a deterministic 80/20 stratified split
            (`random_state=42`, `stratify=label`). The 200-row test partition is also
            stored at `data/X_test.csv` and matches the saved model's evaluation rows.
            """
        )
        st.json(dataset_status())


def render() -> None:
    render_page_header(
        title="Agricultural Data Insights",
        subtitle=(
            "Exploratory analysis of the integrated Pakistan crop dataset: soil and "
            "environmental feature distributions, relationships and class balance."
        ),
        eyebrow="Exploratory data analysis",
        badge="Live dataset",
        badge_kind="success",
    )

    try:
        frame = get_dataset()
    except (DatasetUnavailableError, DatasetFormatError) as exc:
        callout(
            title="Dataset could not be loaded",
            text=(
                f"{exc} Restore data/crop_recommendation.csv to reconnect the data "
                "insights and model pages."
            ),
            kind="info",
        )
        return

    summary = dataset_summary()
    callout(
        title="Integrated dataset connected",
        text=(
            f"{summary['rows']:,} records, {summary['features']} features and "
            f"{summary['classes']} crop classes loaded from the project workspace. "
            "All charts below are computed from this file."
        ),
        kind="success",
    )

    _overview(frame)

    distributions_tab, relationships_tab, outliers_tab, dataset_tab = st.tabs(
        ["Distributions", "Relationships", "Outliers", "Dataset preview"]
    )
    with distributions_tab:
        _distributions(frame)
    with relationships_tab:
        _relationships(frame)
    with outliers_tab:
        _outliers(frame)
    with dataset_tab:
        _dataset_tab(frame)
