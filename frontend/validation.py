"""Pure input validation for the seven agricultural features."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Mapping

import pandas as pd

from config import FEATURE_ORDER, FEATURE_SPECS


@dataclass
class ValidationResult:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return not self.errors


def _format_number(value: float) -> str:
    return f"{value:g}"


def validate_inputs(values: Mapping[str, object]) -> ValidationResult:
    """Validate every feature and return user-facing messages.

    Errors block recommendation generation. Warnings tell the user that a value
    sits outside the central 5th-95th percentile band observed in the integrated
    dataset; the model can still score such a value.
    """

    result = ValidationResult()

    for key in FEATURE_ORDER:
        spec = FEATURE_SPECS[key]
        value = values.get(key)

        if value is None or value == "":
            result.errors.append(f"{spec.label} is required.")
            continue

        try:
            numeric = float(value)
        except (TypeError, ValueError):
            result.errors.append(f"{spec.label} must be a number.")
            continue

        if not math.isfinite(numeric):
            result.errors.append(f"{spec.label} must be a finite number.")
            continue

        if numeric < spec.min_value or numeric > spec.max_value:
            unit = f" {spec.unit}" if spec.unit else ""
            result.errors.append(
                f"{spec.label} must be between {_format_number(spec.min_value)} and "
                f"{_format_number(spec.max_value)}{unit}."
            )
            continue

        if numeric < spec.typical_min or numeric > spec.typical_max:
            unit = f" {spec.unit}" if spec.unit else ""
            result.warnings.append(
                f"{spec.short_label} ({_format_number(numeric)}{unit}) is outside the "
                f"central dataset range of {_format_number(spec.typical_min)}–"
                f"{_format_number(spec.typical_max)}{unit}. The model can still score this "
                "value, but it is less represented in the training data."
            )

    return result


def inputs_dataframe(values: Mapping[str, float]) -> pd.DataFrame:
    """Convert an input mapping into a readable summary table."""

    rows = []
    for key in FEATURE_ORDER:
        spec = FEATURE_SPECS[key]
        value = values.get(key)
        unit = spec.unit or "—"
        range_unit = f" {spec.unit}" if spec.unit else ""
        rows.append(
            {
                "Parameter": spec.short_label,
                "Value": f"{float(value):g}" if value is not None else "—",
                "Unit": unit,
                "Typical range": (
                    f"{spec.typical_min:g} – {spec.typical_max:g}{range_unit}"
                ),
            }
        )
    return pd.DataFrame(rows)
