"""Interactive Plotly chart builders for the integrated application.

Charts are small pure functions: they receive the real dataset, model metrics or
SHAP tables and return a themed Plotly figure.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Mapping, Sequence

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from backend.data_loader import get_dataset
from config import (
    CHART_COLORWAY,
    COLORS,
    CROP_CATEGORY_COLORS,
    FEATURE_ORDER,
    FEATURE_SPECS,
    FIELD_PRESETS,
    PLOTLY_CONFIG,
)

FONT_FAMILY = "Inter, Segoe UI, system-ui, sans-serif"
CHART_GRID = "rgba(74, 222, 128, 0.10)"
CHART_AXIS = "rgba(74, 222, 128, 0.22)"
CHART_TITLE = "#EAFBF0"
CHART_MUTED = "#8FB8A0"


@lru_cache(maxsize=1)
def _crop_medians() -> pd.DataFrame:
    frame = get_dataset()
    return frame.groupby("label")[list(FEATURE_ORDER)].median()


@lru_cache(maxsize=1)
def _dataset_medians() -> pd.Series:
    return get_dataset()[list(FEATURE_ORDER)].median()


def field_profile_label(values: Mapping[str, float]) -> str:
    """Return the matching example profile label, or a custom-input label."""

    for preset in FIELD_PRESETS.values():
        if all(
            abs(float(values[key]) - float(preset["values"][key])) < 1e-6
            for key in FEATURE_ORDER
        ):
            return str(preset["label"])
    return "Current input values"


def _profile_labels() -> list[str]:
    labels: list[str] = []
    for key in FEATURE_ORDER:
        spec = FEATURE_SPECS[key]
        if key == "ph":
            labels.append("Soil pH")
        else:
            labels.append(f"{spec.short_label} ({spec.unit})")
    return labels


def _display_value(key: str, value: float) -> str:
    spec = FEATURE_SPECS[key]
    number = f"{value:.1f}" if spec.step < 1 else f"{value:.0f}"
    unit = spec.unit or ("pH" if key == "ph" else "")
    return f"{number} {unit}".strip()


def _range_percent(key: str, value: float) -> float:
    spec = FEATURE_SPECS[key]
    span = spec.max_value - spec.min_value
    position = (float(value) - spec.min_value) / span * 100.0 if span else 0.0
    return max(0.0, min(100.0, position))


def _axis_title(key: str) -> str:
    spec = FEATURE_SPECS[key]
    return f"{spec.short_label} ({spec.unit})" if spec.unit else spec.short_label


def _style(
    fig: go.Figure,
    height: int = 340,
    showlegend: bool = False,
    margin: dict | None = None,
) -> go.Figure:
    fig.update_layout(
        template=None,
        height=height,
        margin=margin or dict(l=12, r=16, t=52, b=18),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT_FAMILY, size=12, color=COLORS["text"]),
        colorway=CHART_COLORWAY,
        showlegend=showlegend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=11, color=CHART_MUTED),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor="#0B1F14",
            bordercolor=CHART_AXIS,
            font=dict(family=FONT_FAMILY, size=12, color=COLORS["text"]),
        ),
        title=dict(font=dict(size=14, color=CHART_TITLE)),
        modebar=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor=CHART_GRID,
        zeroline=False,
        linecolor=CHART_AXIS,
        tickfont=dict(size=11, color=CHART_MUTED),
        title_font=dict(size=11, color=CHART_MUTED),
        ticks="outside",
        tickcolor=CHART_AXIS,
    )
    fig.update_yaxes(
        showgrid=False,
        zeroline=False,
        linecolor=CHART_AXIS,
        tickfont=dict(size=11, color=CHART_MUTED),
        title_font=dict(size=11, color=CHART_MUTED),
    )
    return fig


def show_chart(fig: go.Figure, key: str | None = None) -> None:
    """Display a Plotly chart with the project's clean configuration."""

    st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG, key=key)


def feature_histogram(df: pd.DataFrame, key: str) -> go.Figure:
    spec = FEATURE_SPECS[key]
    values = pd.to_numeric(df[key], errors="coerce").dropna()
    mean_value = float(values.mean()) if not values.empty else 0.0

    fig = go.Figure(
        go.Histogram(
            x=values,
            nbinsx=26,
            marker=dict(color=COLORS["emerald"], line=dict(color="#07130C", width=1)),
            opacity=0.88,
            hovertemplate=f"{_axis_title(key)}: %{{x}}<br>Records: %{{y}}<extra></extra>",
        )
    )
    fig.add_vline(
        x=mean_value,
        line_width=2,
        line_dash="dash",
        line_color=COLORS["gold"],
        annotation_text=f"Mean {mean_value:g}",
        annotation_position="top right",
        annotation_font=dict(size=10, color=COLORS["gold"]),
    )
    fig.update_layout(
        title=dict(text=f"{_axis_title(key)} distribution", x=0.01),
        bargap=0.05,
        xaxis_title=_axis_title(key),
        yaxis_title="Number of records",
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=True, gridcolor=CHART_GRID)
    return _style(fig, height=300)


def correlation_heatmap(df: pd.DataFrame) -> go.Figure:
    corr = df.loc[:, FEATURE_ORDER].corr(numeric_only=True)
    labels = [_axis_title(key) for key in FEATURE_ORDER]
    fig = go.Figure(
        go.Heatmap(
            z=corr.values,
            x=labels,
            y=labels,
            zmin=-1,
            zmax=1,
            colorscale=[
                [0.0, "#F97316"],
                [0.5, "#08140D"],
                [1.0, "#22C55E"],
            ],
            text=corr.round(2).values,
            texttemplate="%{text}",
            textfont=dict(size=10, color="#DDF6E5"),
            hovertemplate="%{x}<br>%{y}<br>Correlation: %{z:.2f}<extra></extra>",
            colorbar=dict(
                title=dict(text="r", font=dict(size=11)),
                thickness=10,
                len=0.7,
                tickfont=dict(size=10),
                outlinewidth=0,
            ),
        )
    )
    fig.update_layout(title=dict(text="Feature correlation heatmap", x=0.01))
    fig.update_xaxes(tickangle=-35, showgrid=False)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_layout(margin=dict(l=12, r=12, t=52, b=70))
    return _style(fig, height=400)


def feature_boxplot(df: pd.DataFrame, key: str) -> go.Figure:
    values = pd.to_numeric(df[key], errors="coerce").dropna()
    fig = go.Figure(
        go.Box(
            y=values,
            name=FEATURE_SPECS[key].short_label,
            boxpoints="outliers",
            jitter=0.35,
            pointpos=0,
            marker=dict(color=COLORS["gold"], size=4, opacity=0.75),
            line=dict(color=COLORS["emerald"], width=2),
            fillcolor="rgba(22, 163, 74, 0.12)",
            hovertemplate=f"{_axis_title(key)}: %{{y}}<extra></extra>",
        )
    )
    fig.update_layout(
        title=dict(text=f"{_axis_title(key)} spread and outliers", x=0.01),
        yaxis_title=_axis_title(key),
        showlegend=False,
    )
    fig.update_yaxes(showgrid=True, gridcolor=CHART_GRID)
    fig.update_xaxes(showgrid=False, showticklabels=False)
    return _style(fig, height=280)


def crop_category_donut(df: pd.DataFrame) -> go.Figure:
    counts = df["crop_category"].value_counts()
    labels = counts.index.tolist()
    values = counts.values.tolist()
    colors = [CROP_CATEGORY_COLORS.get(label, COLORS["emerald"]) for label in labels]
    total = int(sum(values))

    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.6,
            sort=False,
            marker=dict(colors=colors, line=dict(color="#07130C", width=3)),
            textinfo="percent",
            textfont=dict(size=11, color="#FFFFFF"),
            hovertemplate="<b>%{label}</b><br>%{value} records<br>%{percent}<extra></extra>",
        )
    )
    fig.add_annotation(
        text=f"<b>{total:,}</b><br><span style='font-size:10px;color:#8FB8A0'>records</span>",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=18, color=COLORS["forest"]),
    )
    fig.update_layout(
        title=dict(text="Crop category distribution", x=0.01),
        showlegend=True,
        legend=dict(orientation="v", y=0.5, x=1.02, font=dict(size=10)),
        margin=dict(l=4, r=12, t=52, b=10),
    )
    return _style(fig, height=340, showlegend=True)


def crop_label_distribution(df: pd.DataFrame) -> go.Figure:
    counts = df["label"].value_counts().sort_values(ascending=True)
    fig = go.Figure(
        go.Bar(
            x=counts.values,
            y=counts.index,
            orientation="h",
            marker=dict(
                color=counts.values,
                colorscale=[[0, "#14532D"], [1, "#4ADE80"]],
                line=dict(width=0),
            ),
            text=[f"{value:,}" for value in counts.values],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>Records: %{x:,}<extra></extra>",
        )
    )
    fig.update_layout(
        title=dict(text="Records per crop class", x=0.01),
        xaxis_title="Number of records",
        margin=dict(l=12, r=40, t=52, b=18),
    )
    fig.update_xaxes(showgrid=True, gridcolor=CHART_GRID, range=[0, counts.max() * 1.25])
    return _style(fig, height=360)


def soil_nutrient_summary(df: pd.DataFrame) -> go.Figure:
    labels = ["Nitrogen", "Phosphorus", "Potassium"]
    keys = ["N", "P", "K"]
    values = [float(df[key].mean()) for key in keys]
    colors = [COLORS["gold"], COLORS["emerald"], COLORS["forest"]]
    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=[f"{value:.1f} kg/ha" for value in values],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>Dataset mean: %{x:.1f} kg/ha<extra></extra>",
        )
    )
    fig.update_layout(
        title=dict(text="Average soil nutrients", x=0.01),
        xaxis_title="kg/ha",
        margin=dict(l=12, r=90, t=52, b=18),
    )
    fig.update_xaxes(showgrid=True, gridcolor=CHART_GRID, range=[0, max(values) * 1.3])
    fig.update_yaxes(autorange="reversed")
    return _style(fig, height=250)


def global_importance_chart(importance: pd.DataFrame) -> go.Figure:
    frame = importance.sort_values("importance", ascending=True)
    max_value = float(frame["importance"].max()) if not frame.empty else 0.2
    fig = go.Figure(
        go.Bar(
            x=frame["importance"],
            y=frame["feature"],
            orientation="h",
            marker=dict(
                color=frame["importance"],
                colorscale=[[0, "#14532D"], [1, "#4ADE80"]],
                line=dict(width=0),
            ),
            text=[f"{value:.3f}" for value in frame["importance"]],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>Mean |SHAP|: %{x:.3f}<extra></extra>",
        )
    )
    fig.update_layout(
        title=dict(text="Global feature importance", x=0.01),
        xaxis_title="Mean absolute SHAP value",
        margin=dict(l=12, r=56, t=52, b=18),
    )
    fig.update_xaxes(showgrid=True, gridcolor=CHART_GRID, range=[0, max_value * 1.3])
    return _style(fig, height=360)


def shap_summary_chart(shap_df: pd.DataFrame) -> go.Figure:
    importance = (
        shap_df.groupby("feature_key")["shap_value"]
        .apply(lambda series: float(series.abs().mean()))
        .sort_values(ascending=True)
    )
    order = importance.index.tolist()
    fig = go.Figure()

    for position, key in enumerate(order):
        subset = shap_df[shap_df["feature_key"] == key]
        feature_values = subset["feature_value"].astype(float)
        denominator = feature_values.max() - feature_values.min()
        normalised = (
            (feature_values - feature_values.min()) / denominator
            if denominator
            else pd.Series(0.5, index=feature_values.index)
        )
        jitter = pd.Series(
            [((index % 7) - 3) * 0.045 for index in range(len(subset))],
            index=subset.index,
        )
        fig.add_trace(
            go.Scatter(
                x=subset["shap_value"],
                y=[position + offset for offset in jitter],
                mode="markers",
                marker=dict(
                    size=7,
                    opacity=0.78,
                    color=normalised,
                    colorscale=[[0, "#EAB308"], [1, "#22C55E"]],
                    showscale=False,
                    line=dict(width=0.5, color="rgba(6,13,8,.65)"),
                ),
                customdata=subset[["feature", "feature_value", "shap_value"]].values,
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>Value: %{customdata[1]:.1f}<br>"
                    "SHAP: %{customdata[2]:+.3f}<extra></extra>"
                ),
                showlegend=False,
            )
        )

    fig.add_vline(x=0, line_width=1, line_color=CHART_AXIS)
    labels = [FEATURE_SPECS[key].short_label for key in order]
    fig.update_yaxes(
        tickmode="array",
        tickvals=list(range(len(order))),
        ticktext=labels,
        showgrid=False,
    )
    fig.update_layout(
        title=dict(text="SHAP summary (predicted class)", x=0.01),
        xaxis_title="SHAP value (probability units)",
        yaxis_title="",
        margin=dict(l=12, r=18, t=52, b=18),
    )
    fig.update_xaxes(showgrid=True, gridcolor=CHART_GRID)
    return _style(fig, height=380)


def field_profile_chart(
    values: Mapping[str, float], profile_label: str | None = None
) -> go.Figure:
    """Show all seven entered parameters with units and dataset-range context."""

    label = profile_label or field_profile_label(values)
    labels = _profile_labels()
    display = [_display_value(key, float(values[key])) for key in FEATURE_ORDER]
    positions = [_range_percent(key, float(values[key])) for key in FEATURE_ORDER]

    fig = go.Figure(
        go.Bar(
            x=positions,
            y=labels,
            orientation="h",
            marker=dict(
                color=positions,
                colorscale=[[0, "#14532D"], [1, "#4ADE80"]],
                line=dict(width=0),
            ),
            text=display,
            textposition="outside",
            cliponaxis=False,
            customdata=display,
            hovertemplate="<b>%{y}</b><br>Entered value: %{customdata}<extra></extra>",
        )
    )
    fig.update_layout(
        title=dict(text=f"Field profile · {label}", x=0.01),
        xaxis_title="Position within dataset range (%)",
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor=CHART_GRID,
        range=[0, 112],
        automargin=True,
        ticklabelstandoff=10,
        title_standoff=20,
    )
    fig.update_yaxes(
        autorange="reversed",
        automargin=True,
        ticklabelstandoff=10,
        ticklabelposition="outside",
    )
    return _style(fig, height=380, margin=dict(l=168, r=104, t=56, b=78))


def profile_comparison_chart(
    values: Mapping[str, float],
    crop: str | None = None,
    profile_label: str | None = None,
) -> go.Figure:
    """Compare current inputs with dataset medians for the recommended crop."""

    label = profile_label or field_profile_label(values)
    medians = _crop_medians()
    if crop and crop in medians.index:
        baseline = medians.loc[crop]
        baseline_name = f"{crop} median"
    else:
        baseline = _dataset_medians()
        baseline_name = "Dataset median"

    labels = _profile_labels()
    current_values = [float(values[key]) for key in FEATURE_ORDER]
    median_values = [float(baseline[key]) for key in FEATURE_ORDER]
    fig = go.Figure()

    for name, numbers, color in (
        ("Current values", current_values, COLORS["emerald"]),
        (baseline_name, median_values, COLORS["gold"]),
    ):
        display = [_display_value(key, value) for key, value in zip(FEATURE_ORDER, numbers)]
        positions = [
            _range_percent(key, value) for key, value in zip(FEATURE_ORDER, numbers)
        ]
        fig.add_trace(
            go.Bar(
                x=positions,
                y=labels,
                orientation="h",
                name=name,
                marker=dict(color=color, line=dict(width=0)),
                cliponaxis=False,
                customdata=display,
                hovertemplate=(
                    f"<b>{name}</b><br>%{{y}}<br>Value: %{{customdata}}"
                    "<br>Dataset range position: %{x:.1f}%<extra></extra>"
                ),
            )
        )

    fig.update_layout(
        title=dict(text=f"{label} vs {baseline_name}", x=0.01),
        barmode="group",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor=CHART_GRID,
        range=[0, 112],
        automargin=True,
        ticklabelstandoff=10,
        title_standoff=20,
        title="Position within dataset range (%)",
    )
    fig.update_yaxes(
        autorange="reversed",
        automargin=True,
        ticklabelstandoff=10,
        ticklabelposition="outside",
    )
    return _style(fig, height=400, margin=dict(l=168, r=104, t=72, b=78))


def contribution_chart(contributions: pd.DataFrame, crop: str | None = None) -> go.Figure:
    frame = contributions.sort_values("contribution", ascending=True)
    colors = [
        COLORS["emerald"] if value >= 0 else COLORS["danger"]
        for value in frame["contribution"]
    ]
    title = f"SHAP contributions for {crop}" if crop else "SHAP feature contributions"
    fig = go.Figure(
        go.Bar(
            x=frame["contribution"],
            y=frame["feature"],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=[f"{value:+.3f}" for value in frame["contribution"]],
            textposition="outside",
            cliponaxis=False,
            customdata=frame[["display_value"]].values,
            hovertemplate=(
                "<b>%{y}</b><br>Entered value: %{customdata[0]}<br>"
                "SHAP contribution: %{x:+.3f}<extra></extra>"
            ),
        )
    )
    fig.add_vline(x=0, line_width=1.5, line_color=CHART_AXIS)
    max_abs = float(frame["contribution"].abs().max()) if not frame.empty else 1.0
    fig.update_layout(
        title=dict(text=title, x=0.01),
        xaxis_title="Lower crop score   ·   Higher crop score",
        yaxis_title="",
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor=CHART_GRID,
        range=[-max_abs * 1.4, max_abs * 1.4],
        automargin=True,
        ticklabelstandoff=10,
        title_standoff=20,
    )
    fig.update_yaxes(
        automargin=True,
        ticklabelstandoff=10,
        ticklabelposition="outside",
    )
    return _style(fig, height=400, margin=dict(l=132, r=64, t=56, b=80))


def class_probability_chart(candidates: Sequence[dict]) -> go.Figure:
    frame = pd.DataFrame(candidates).head(5)
    if "probability" in frame.columns:
        frame["score"] = frame["probability"].astype(float) * 100.0
    frame = frame.sort_values("score", ascending=True)
    colors = [
        COLORS["gold"] if index == len(frame) - 1 else COLORS["emerald_light"]
        for index in range(len(frame))
    ]
    fig = go.Figure(
        go.Bar(
            x=frame["score"],
            y=frame["crop"],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=[f"{value:.1f}%" for value in frame["score"]],
            textposition="outside",
            cliponaxis=False,
            customdata=frame[["category"]].values,
            hovertemplate=(
                "<b>%{y}</b><br>%{customdata[0]}<br>"
                "Model probability: %{x:.2f}%<extra></extra>"
            ),
        )
    )
    fig.update_layout(
        title=dict(text="Top class probabilities", x=0.01),
        xaxis_title="Model probability (%)",
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor=CHART_GRID,
        range=[0, 110],
        automargin=True,
        ticklabelstandoff=10,
        title_standoff=20,
    )
    fig.update_yaxes(
        automargin=True,
        ticklabelstandoff=10,
        ticklabelposition="outside",
    )
    return _style(fig, height=320, margin=dict(l=132, r=58, t=56, b=76))


def metric_comparison_chart(results, metric_key: str, metric_label: str) -> go.Figure:
    names = [model.name for model in results.models]
    values = [getattr(model, metric_key) * 100 for model in results.models]
    colors = [
        COLORS["gold"] if results.selected_model and model.name == results.selected_model else COLORS["emerald"]
        for model in results.models
    ]
    fig = go.Figure(
        go.Bar(
            x=names,
            y=values,
            marker=dict(color=colors, line=dict(width=0)),
            text=[f"{value:.2f}%" for value in values],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="<b>%{x}</b><br>" + metric_label + ": %{y:.2f}%<extra></extra>",
        )
    )
    fig.update_layout(
        title=dict(text=f"{metric_label} comparison", x=0.01),
        yaxis=dict(range=[0, 105], title=f"{metric_label} (%)"),
        margin=dict(l=12, r=16, t=52, b=18),
    )
    return _style(fig, height=300)


def per_class_metric_chart(per_class: Sequence[dict]) -> go.Figure:
    frame = pd.DataFrame(per_class)
    frame = frame.sort_values("f1", ascending=True)
    labels = frame["label"].tolist()
    fig = go.Figure()
    for metric_key, label, color in (
        ("precision", "Precision", COLORS["emerald"]),
        ("recall", "Recall", COLORS["emerald_light"]),
        ("f1", "F1-score", COLORS["gold"]),
    ):
        fig.add_trace(
            go.Bar(
                x=frame[metric_key].astype(float) * 100,
                y=labels,
                orientation="h",
                name=label,
                marker=dict(color=color, line=dict(width=0)),
                hovertemplate=f"<b>%{{y}}</b><br>{label}: %{{x:.2f}}%<extra></extra>",
            )
        )
    fig.update_layout(
        title=dict(text="Per-class performance", x=0.01),
        barmode="group",
        xaxis_title="Score (%)",
        yaxis_title="",
        margin=dict(l=12, r=16, t=52, b=18),
    )
    fig.update_xaxes(showgrid=True, gridcolor=CHART_GRID, range=[0, 105])
    return _style(fig, height=430, showlegend=True)


def confusion_matrix_heatmap(labels: Sequence[str], matrix: Sequence[Sequence[int]]) -> go.Figure:
    fig = go.Figure(
        go.Heatmap(
            z=matrix,
            x=list(labels),
            y=list(labels),
            colorscale=[[0, "#08140D"], [0.5, "#166534"], [1, "#4ADE80"]],
            text=matrix,
            texttemplate="%{text}",
            textfont=dict(size=10, color="#EAFFF0"),
            hovertemplate="Actual: %{y}<br>Predicted: %{x}<br>Records: %{z}<extra></extra>",
            colorbar=dict(
                title=dict(text="Records", font=dict(size=11)),
                thickness=10,
                len=0.7,
                tickfont=dict(size=10),
                outlinewidth=0,
            ),
        )
    )
    fig.update_layout(
        title=dict(text="Confusion matrix (held-out test set)", x=0.01),
        margin=dict(l=12, r=12, t=52, b=70),
    )
    fig.update_xaxes(tickangle=-35, showgrid=False)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    return _style(fig, height=470)
