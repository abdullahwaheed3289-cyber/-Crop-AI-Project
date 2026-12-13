"""Pure-logic tests: configuration, validation, data, model and explanation layers.

Run with::

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from backend.data_loader import dataset_summary, feature_means, get_dataset, label_counts
from backend.model_evaluation import (
    EvaluationFormatError,
    get_selected_model,
    load_evaluation_results,
)
from backend.prediction import artifact_status, predict_crop, validation_errors
from backend.preprocessing import (
    DatasetFormatError,
    DatasetUnavailableError,
    load_cleaned_dataset,
)
from backend.shap_explainer import explain_prediction, get_global_importance, get_shap_summary
from config import (
    ENVIRONMENTAL_FEATURES,
    FEATURE_ORDER,
    FEATURE_SPECS,
    FIELD_PRESETS,
    NAV_PAGES,
    PAGE_KEYS,
    SOIL_FEATURES,
)
from frontend.crop_catalog import CROP_NAMES
from frontend.report import build_report, report_filename
from frontend.validation import inputs_dataframe, validate_inputs

RICE_INPUTS = FIELD_PRESETS["rice"]["values"]
WHEAT_INPUTS = FIELD_PRESETS["wheat"]["values"]
COTTON_INPUTS = FIELD_PRESETS["cotton"]["values"]


class ConfigTests(unittest.TestCase):
    def test_exactly_seven_features_in_order(self) -> None:
        self.assertEqual(len(FEATURE_ORDER), 7)
        self.assertEqual(set(FEATURE_ORDER), set(FEATURE_SPECS))
        self.assertEqual(len(SOIL_FEATURES) + len(ENVIRONMENTAL_FEATURES), 7)
        for key in FEATURE_ORDER:
            spec = FEATURE_SPECS[key]
            self.assertLess(spec.min_value, spec.max_value)
            self.assertGreaterEqual(spec.default, spec.min_value)
            self.assertLessEqual(spec.default, spec.max_value)
            self.assertTrue(spec.label and spec.help_text)

    def test_seven_navigation_pages(self) -> None:
        self.assertEqual(len(NAV_PAGES), 7)
        self.assertEqual(len(set(PAGE_KEYS)), 7)
        self.assertIn("crop_recommendation", PAGE_KEYS)
        self.assertIn("explainable_ai", PAGE_KEYS)

    def test_field_presets_cover_every_feature(self) -> None:
        for preset in FIELD_PRESETS.values():
            self.assertEqual(set(preset["values"]), set(FEATURE_ORDER))
            for key, value in preset["values"].items():
                self.assertGreaterEqual(value, FEATURE_SPECS[key].min_value)
                self.assertLessEqual(value, FEATURE_SPECS[key].max_value)


class ValidationTests(unittest.TestCase):
    def _defaults(self) -> dict[str, float]:
        return {key: FEATURE_SPECS[key].default for key in FEATURE_ORDER}

    def test_defaults_valid_without_warnings(self) -> None:
        result = validate_inputs(self._defaults())
        self.assertTrue(result.valid)
        self.assertEqual(result.errors, [])
        self.assertEqual(result.warnings, [])

    def test_out_of_bounds_is_an_error(self) -> None:
        values = self._defaults()
        values["N"] = -5.0
        values["humidity"] = 150.0
        result = validate_inputs(values)
        self.assertFalse(result.valid)
        self.assertEqual(len(result.errors), 2)

    def test_outside_typical_range_is_only_a_warning(self) -> None:
        values = self._defaults()
        values["rainfall"] = 1300.0
        result = validate_inputs(values)
        self.assertTrue(result.valid)
        self.assertEqual(len(result.warnings), 1)
        self.assertIn("Rainfall", result.warnings[0])

    def test_non_numeric_is_an_error(self) -> None:
        values = self._defaults()
        values["ph"] = "not-a-number"
        result = validate_inputs(values)
        self.assertFalse(result.valid)
        self.assertTrue(any("must be a number" in error for error in result.errors))

    def test_inputs_dataframe_has_seven_rows(self) -> None:
        frame = inputs_dataframe(self._defaults())
        self.assertEqual(len(frame), 7)
        self.assertEqual(list(frame.columns), ["Parameter", "Value", "Unit", "Typical range"])


class DatasetTests(unittest.TestCase):
    def test_real_dataset_shape_and_columns(self) -> None:
        dataset = get_dataset()
        self.assertEqual(len(dataset), 1000)
        for column in (*FEATURE_ORDER, "label", "crop_category"):
            self.assertIn(column, dataset.columns)
        self.assertEqual(dataset["label"].nunique(), 10)
        self.assertEqual(dataset.isna().sum().sum(), 0)
        self.assertEqual(dataset.duplicated().sum(), 0)

    def test_dataset_summary_and_means(self) -> None:
        summary = dataset_summary()
        self.assertEqual(summary["rows"], 1000)
        self.assertEqual(summary["features"], 7)
        self.assertEqual(summary["classes"], 10)
        self.assertEqual(summary["missing_values"], 0)
        means = feature_means()
        self.assertEqual(set(means), set(FEATURE_ORDER))
        self.assertTrue(all(isinstance(value, float) for value in means.values()))

    def test_labels_are_balanced(self) -> None:
        counts = label_counts()
        self.assertEqual(len(counts), 10)
        self.assertTrue((counts["Records"] == 100).all())

    def test_missing_dataset_raises_unavailable(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            missing = Path(temp_dir) / "missing.csv"
            with self.assertRaises(DatasetUnavailableError):
                load_cleaned_dataset(missing)

    def test_alias_columns_load_and_canonicalise(self) -> None:
        frame = pd.DataFrame(
            {
                "n": [90, 40],
                "P": [42, 68],
                "K": [43, 80],
                "temp": [26, 19],
                "Humidity": [82, 18],
                "pH": [6.5, 7.2],
                "rainfall": [220, 80],
                "crop": ["Rice", "Chickpea"],
            }
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "dataset.csv"
            frame.to_csv(path, index=False)
            loaded = load_cleaned_dataset(path)
        self.assertEqual(list(loaded.columns), [*FEATURE_ORDER, "label"])
        self.assertEqual(sorted(loaded["label"].tolist()), ["Chickpea", "Rice"])

    def test_missing_column_raises_format_error(self) -> None:
        frame = pd.DataFrame({"N": [90], "P": [42], "K": [43], "label": ["Rice"]})
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "dataset.csv"
            frame.to_csv(path, index=False)
            with self.assertRaises(DatasetFormatError):
                load_cleaned_dataset(path)


class PredictionTests(unittest.TestCase):
    def test_model_artifact_loads(self) -> None:
        status = artifact_status()
        self.assertTrue(status["model_file_present"])
        self.assertTrue(status["loaded"])
        self.assertEqual(status["estimator"], "RandomForestClassifier")
        self.assertEqual(list(status["feature_names"]), list(FEATURE_ORDER))

    def test_model_predicts_real_crops_from_presets(self) -> None:
        for inputs, expected in (
            (RICE_INPUTS, "Rice"),
            (WHEAT_INPUTS, "Wheat"),
            (COTTON_INPUTS, "Cotton"),
        ):
            with self.subTest(expected=expected):
                result = predict_crop(inputs)
                self.assertEqual(result.crop, expected)
                self.assertIn(result.crop, CROP_NAMES)
                self.assertTrue(0.0 <= result.confidence <= 1.0)
                self.assertEqual(len(result.probabilities), 10)
                self.assertAlmostEqual(sum(result.probabilities.values()), 1.0, places=6)
                self.assertEqual(len(result.top_alternatives), 5)
                self.assertEqual(set(result.inputs), set(FEATURE_ORDER))

    def test_prediction_is_deterministic(self) -> None:
        first = predict_crop(WHEAT_INPUTS)
        second = predict_crop(WHEAT_INPUTS)
        self.assertEqual(first.crop, second.crop)
        self.assertEqual(first.confidence, second.confidence)

    def test_validation_errors_detect_missing_and_non_numeric(self) -> None:
        self.assertTrue(validation_errors({"N": 1.0}))
        complete = {key: FEATURE_SPECS[key].default for key in FEATURE_ORDER}
        self.assertEqual(validation_errors(complete), [])


class ExplanationTests(unittest.TestCase):
    def test_global_importance_covers_all_features(self) -> None:
        importance = get_global_importance()
        self.assertEqual(set(importance.frame["feature_key"]), set(FEATURE_ORDER))
        self.assertTrue((importance.frame["importance"] > 0).all())
        self.assertEqual(importance.sample_size, 240)
        self.assertEqual(importance.method, "mean_abs_shap")

    def test_shap_summary_long_form(self) -> None:
        summary = get_shap_summary()
        self.assertTrue(set(summary["feature_key"]).issubset(set(FEATURE_ORDER)))
        self.assertEqual(
            list(summary.columns),
            ["feature_key", "feature", "feature_value", "shap_value"],
        )
        self.assertEqual(len(summary), 240 * 7)

    def test_local_contributions_cover_features(self) -> None:
        explanation = explain_prediction(RICE_INPUTS, "Rice")
        contributions = explanation.contributions
        self.assertEqual(len(contributions), 7)
        self.assertEqual(set(contributions["feature_key"]), set(FEATURE_ORDER))
        self.assertEqual(explanation.crop, "Rice")
        self.assertIsNotNone(explanation.probability)
        self.assertTrue((contributions["contribution"] != 0).any())


class ReportTests(unittest.TestCase):
    def test_report_contains_prediction_and_explanation(self) -> None:
        result = predict_crop(WHEAT_INPUTS).as_dict()
        explanation = explain_prediction(WHEAT_INPUTS, result["crop"]).contributions
        report = build_report(result, explanation)
        self.assertIn("Crop Recommendation Report", report)
        self.assertIn(result["crop"], report)
        self.assertIn("Model confidence", report)
        self.assertIn("Local SHAP explanation", report)
        self.assertNotIn("DEMO", report)
        for key in FEATURE_ORDER:
            self.assertIn(FEATURE_SPECS[key].short_label, report)
        self.assertTrue(report_filename().startswith("crop_recommendation_"))


class EvaluationLoaderTests(unittest.TestCase):
    def test_missing_file_returns_none(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            self.assertIsNone(load_evaluation_results(Path(temp_dir) / "none.json"))

    def test_real_metrics_are_loaded(self) -> None:
        results = load_evaluation_results()
        self.assertIsNotNone(results)
        assert results is not None
        self.assertEqual(results.selected_model, "Random Forest")
        selected = get_selected_model(results)
        assert selected is not None
        self.assertAlmostEqual(selected.accuracy, 0.98, places=4)
        self.assertEqual(len(results.models), 3)
        self.assertEqual(len(results.per_class), 10)
        self.assertEqual(len(results.confusion_matrix), 10)
        self.assertEqual(results.dataset.get("test_rows"), 200)

    def test_metrics_are_normalised_and_selected(self) -> None:
        payload = {
            "generated_at": "2026-12-01",
            "selected_model": "Random Forest",
            "models": [
                {"name": "Decision Tree", "accuracy": 97, "precision": 0.96,
                 "recall": 0.95, "f1": 0.955},
                {"name": "Random Forest", "accuracy": 0.99, "precision": 0.98,
                 "recall": 0.99, "f1": 0.985},
            ],
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "metrics.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            results = load_evaluation_results(path)
        self.assertIsNotNone(results)
        assert results is not None
        self.assertEqual(results.selected_model, "Random Forest")
        selected = get_selected_model(results)
        assert selected is not None
        self.assertAlmostEqual(selected.accuracy, 0.99)
        self.assertAlmostEqual(results.models[0].accuracy, 0.97)
        self.assertTrue(selected.is_selected)

    def test_invalid_metric_raises(self) -> None:
        payload = {
            "models": [
                {"name": "Random Forest", "accuracy": 150, "precision": 0.9,
                 "recall": 0.9, "f1": 0.9}
            ]
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "metrics.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaises(EvaluationFormatError):
                load_evaluation_results(path)


class ChartTests(unittest.TestCase):
    def test_all_charts_build_figures(self) -> None:
        import plotly.graph_objects as go

        from components import charts

        dataset = get_dataset()
        result = predict_crop(RICE_INPUTS)
        explanation = explain_prediction(RICE_INPUTS, result.crop)
        results = load_evaluation_results()
        assert results is not None

        figures = [
            charts.feature_histogram(dataset, "N"),
            charts.correlation_heatmap(dataset),
            charts.feature_boxplot(dataset, "rainfall"),
            charts.crop_category_donut(dataset),
            charts.crop_label_distribution(dataset),
            charts.soil_nutrient_summary(dataset),
            charts.global_importance_chart(get_global_importance().frame),
            charts.shap_summary_chart(get_shap_summary()),
            charts.contribution_chart(explanation.contributions, crop=result.crop),
            charts.class_probability_chart(result.as_dict()["top_alternatives"]),
            charts.metric_comparison_chart(results, "accuracy", "Accuracy"),
            charts.per_class_metric_chart(results.per_class),
            charts.confusion_matrix_heatmap(results.class_labels, results.confusion_matrix),
        ]
        for figure in figures:
            self.assertIsInstance(figure, go.Figure)
            self.assertGreater(len(figure.data), 0)


if __name__ == "__main__":
    unittest.main()
