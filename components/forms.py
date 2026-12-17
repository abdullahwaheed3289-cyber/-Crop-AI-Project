"""Interactive agricultural input form and state helpers."""

from __future__ import annotations

from typing import Mapping

import streamlit as st

from components.header import section_heading
from components.icons import icon_svg
from config import (
    ENVIRONMENTAL_FEATURES,
    FEATURE_ORDER,
    FEATURE_SPECS,
    FIELD_PRESETS,
    SOIL_FEATURES,
)
from frontend.validation import validate_inputs
from components.markup import html_block


def input_state_key(key: str) -> str:
    return f"input_{key}"


def init_input_state() -> None:
    """Initialise persistent widget values exactly once."""

    for key in FEATURE_ORDER:
        st.session_state.setdefault(input_state_key(key), FEATURE_SPECS[key].default)
    st.session_state.setdefault("recommendation_result", None)
    st.session_state.setdefault("show_input_summary", False)


def current_inputs() -> dict[str, float]:
    """Read the current widget values, falling back to configured defaults."""

    values: dict[str, float] = {}
    for key in FEATURE_ORDER:
        value = st.session_state.get(input_state_key(key), FEATURE_SPECS[key].default)
        values[key] = float(value)
    return values


def _set_inputs(values: Mapping[str, float]) -> None:
    for key in FEATURE_ORDER:
        st.session_state[input_state_key(key)] = float(values[key])


def _clear_result_state() -> None:
    st.session_state["recommendation_result"] = None
    st.session_state["recommendation_explanation"] = None
    st.session_state["show_input_summary"] = False


def apply_preset_callback(preset_key: str) -> None:
    preset = FIELD_PRESETS[preset_key]
    _set_inputs(preset["values"])
    _clear_result_state()
    st.session_state["form_notice"] = f"Loaded the “{preset['label']}” example profile."


def reset_inputs_callback() -> None:
    defaults = {key: FEATURE_SPECS[key].default for key in FEATURE_ORDER}
    _set_inputs(defaults)
    _clear_result_state()
    st.session_state["form_notice"] = "All inputs were reset to the dataset averages."


def clear_result_callback() -> None:
    _clear_result_state()
    st.session_state["form_notice"] = "The recommendation result was cleared."


def _render_presets() -> None:
    html_block(
        """
        <div class="preset-heading">
          <span class="preset-title">Example field profiles</span>
          <span class="preset-caption">Median conditions for real crops in the dataset. Load one, then adjust.</span>
        </div>
        """
    )
    presets = list(FIELD_PRESETS.items())
    row_size = 5
    for start in range(0, len(presets), row_size):
        row = presets[start : start + row_size]
        columns = st.columns(len(row), gap="small")
        for column, (key, preset) in zip(columns, row):
            with column:
                st.button(
                    preset["label"],
                    key=f"preset_{key}",
                    help=preset["caption"],
                    on_click=apply_preset_callback,
                    args=(key,),
                    icon=":material/tune:",
                    width="stretch",
                )
                st.caption(preset["caption"])


def _render_feature_input(key: str) -> None:
    spec = FEATURE_SPECS[key]
    icon = spec.material_icon
    if key == "ph":
        st.number_input(
            f"{spec.label}",
            min_value=spec.min_value,
            max_value=spec.max_value,
            step=spec.step,
            format="%.1f",
            key=input_state_key(key),
            help=spec.help_text,
            icon=icon,
        )
        st.caption("0 = strongly acidic · 7 = neutral · 14 = strongly alkaline")
    else:
        st.number_input(
            f"{spec.label} ({spec.unit})",
            min_value=spec.min_value,
            max_value=spec.max_value,
            step=spec.step,
            format="%.1f" if spec.step < 1 else "%.0f",
            key=input_state_key(key),
            help=spec.help_text,
            icon=icon,
        )
        st.caption(spec.description)


def _render_validation_summary(values: Mapping[str, float]) -> None:
    validation = validate_inputs(values)
    if validation.errors:
        for error in validation.errors:
            st.error(error, icon=":material/error:")
    elif validation.warnings:
        for warning in validation.warnings:
            st.warning(warning, icon=":material/warning:")
    else:
        html_block(
            f"""
            <div class="validation-ok">
              <span class="validation-check">{icon_svg('check', 14)}</span>
              All seven values are within the central dataset range.
            </div>
            """
        )
    return validation


def render_recommendation_form() -> tuple[dict[str, float], bool]:
    """Render the complete input interface and return values + generate state."""

    init_input_state()

    notice = st.session_state.pop("form_notice", None)
    if notice:
        st.success(notice, icon=":material/check_circle:")

    _render_presets()

    section_heading(
        "Soil Chemical Parameters",
        "Chemical conditions available to the crop. N, P and K use kg/ha; pH is unitless.",
        icon="soil",
    )
    with st.container(border=True, key="panel_neu_soil_params"):
        soil_columns = st.columns(len(SOIL_FEATURES), gap="medium")
        for column, key in zip(soil_columns, SOIL_FEATURES):
            with column:
                _render_feature_input(key)

    section_heading(
        "Environmental Parameters",
        "Climate and water conditions for the growing environment.",
        icon="temperature",
    )
    with st.container(border=True, key="panel_neu_env_params"):
        env_columns = st.columns(len(ENVIRONMENTAL_FEATURES), gap="medium")
        for column, key in zip(env_columns, ENVIRONMENTAL_FEATURES):
            with column:
                _render_feature_input(key)

    values = current_inputs()
    validation = _render_validation_summary(values)

    html_block('<div class="form-actions-spacer"></div>')
    generate_column, reset_column, clear_column = st.columns([2.1, 1, 1], gap="small")
    with generate_column:
        generate_clicked = st.button(
            "Generate Crop Recommendation",
            key="generate_recommendation",
            type="primary",
            icon=":material/agriculture:",
            width="stretch",
            disabled=not validation.valid,
            help="Run the trained Random Forest model using the current conditions.",
        )
    with reset_column:
        st.button(
            "Reset Inputs",
            key="reset_inputs",
            icon=":material/restart_alt:",
            on_click=reset_inputs_callback,
            width="stretch",
            help="Restore the dataset-average default values.",
        )
    with clear_column:
        st.button(
            "Clear Result",
            key="clear_result",
            icon=":material/backspace:",
            on_click=clear_result_callback,
            width="stretch",
            disabled=st.session_state.get("recommendation_result") is None,
            help="Remove the current recommendation without changing the inputs.",
        )

    if not validation.valid:
        st.caption("Fix the highlighted values to enable recommendation generation.")
    else:
        st.caption(
            "The trained Random Forest classifier scores all ten crop classes and "
            "returns the highest-probability recommendation."
        )

    return values, generate_clicked
