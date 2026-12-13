"""Streamlit AppTest smoke and interaction tests.

Run with::

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from config import FEATURE_ORDER, FEATURE_SPECS, PAGE_KEYS
from components.markup import _compact_markup
from frontend.crop_catalog import CROP_NAMES

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def make_app() -> AppTest:
    return AppTest.from_file(str(APP_PATH), default_timeout=90).run()


def button_by_label(at: AppTest, label: str):
    for button in at.button:
        if button.label == label:
            return button
    raise AssertionError(f"Button not found: {label} (found: {[b.label for b in at.button]})")


def number_input_by_key(at: AppTest, key: str):
    for widget in at.number_input:
        if widget.key == key:
            return widget
    raise AssertionError(f"Number input not found: {key}")


def html_text(at: AppTest) -> str:
    """Concatenate the body of every HTML-bearing block on the page.

    Trusted HTML is rendered through ``st.markdown`` so inline SVG icons are
    preserved, so both markdown and html blocks contribute page copy.
    """

    blocks = list(at.get("html")) + list(at.get("markdown"))
    return " ".join(str(getattr(block.proto, "body", "")) for block in blocks)


class MarkupHelperTests(unittest.TestCase):
    def test_html_blank_lines_are_removed(self) -> None:
        markup = '<div class="grid">\n  <p>First</p>\n\n  <p>Second</p>\n</div>'
        compact = _compact_markup(markup)
        self.assertNotIn("\n\n", compact)
        self.assertIn("<p>First</p>", compact)
        self.assertIn("<p>Second</p>", compact)
        self.assertEqual(compact, compact.lstrip())


class AppSmokeTests(unittest.TestCase):
    def test_app_starts_on_dashboard(self) -> None:
        at = make_app()
        self.assertEqual(list(at.exception), [])
        self.assertEqual(at.session_state["active_page"], "dashboard")
        self.assertEqual(len(at.sidebar.button), 7)

    def test_every_page_renders_without_exception(self) -> None:
        at = make_app()
        for page in PAGE_KEYS:
            with self.subTest(page=page):
                at.session_state["active_page"] = page
                at.run()
                self.assertEqual(
                    list(at.exception),
                    [],
                    msg=f"Page {page} raised: {[str(e.value) for e in at.exception]}",
                )
                self.assertEqual(at.session_state["active_page"], page)

    def test_sidebar_navigation_changes_page(self) -> None:
        at = make_app()
        button_by_label(at, "Crop Recommendation").click().run()
        self.assertEqual(list(at.exception), [])
        self.assertEqual(at.session_state["active_page"], "crop_recommendation")


class CropRecommendationFlowTests(unittest.TestCase):
    def _open_page(self) -> AppTest:
        at = make_app()
        at.session_state["active_page"] = "crop_recommendation"
        at.run()
        return at

    def test_seven_inputs_use_defaults(self) -> None:
        at = self._open_page()
        widgets = {widget.key: widget for widget in at.number_input}
        self.assertEqual(len(widgets), 7)
        for key in FEATURE_ORDER:
            self.assertIn(f"input_{key}", widgets)
            self.assertAlmostEqual(
                float(widgets[f"input_{key}"].value), FEATURE_SPECS[key].default
            )

    def test_generate_produces_result_and_report(self) -> None:
        at = self._open_page()
        button_by_label(at, "Generate Crop Recommendation").click().run()
        self.assertEqual(list(at.exception), [])
        result = at.session_state["recommendation_result"]
        self.assertIsNotNone(result)
        self.assertIn(result["crop"], CROP_NAMES)
        downloads = at.get("download_button")
        self.assertEqual(len(downloads), 1)
        self.assertEqual(downloads[0].label, "Download Report")

    def test_view_shap_navigates_to_explanation_page(self) -> None:
        at = self._open_page()
        button_by_label(at, "Generate Crop Recommendation").click().run()
        button_by_label(at, "View SHAP Explanation").click().run()
        self.assertEqual(list(at.exception), [])
        self.assertEqual(at.session_state["active_page"], "explainable_ai")

    def test_reset_restores_defaults_and_clears_result(self) -> None:
        at = self._open_page()
        number_input_by_key(at, "input_N").set_value(130.0).run()
        button_by_label(at, "Generate Crop Recommendation").click().run()
        self.assertIsNotNone(at.session_state["recommendation_result"])

        button_by_label(at, "Reset Inputs").click().run()
        self.assertEqual(list(at.exception), [])
        self.assertIsNone(at.session_state["recommendation_result"])
        self.assertAlmostEqual(
            float(at.session_state["input_N"]), FEATURE_SPECS["N"].default
        )

    def test_out_of_typical_range_shows_warning_but_allows_generation(self) -> None:
        at = self._open_page()
        number_input_by_key(at, "input_rainfall").set_value(1300.0).run()
        self.assertTrue(any("outside" in warning.value for warning in at.warning))
        button_by_label(at, "Generate Crop Recommendation").click().run()
        self.assertEqual(list(at.exception), [])
        self.assertIsNotNone(at.session_state["recommendation_result"])

    def test_input_summary_toggle(self) -> None:
        at = self._open_page()
        button_by_label(at, "Generate Crop Recommendation").click().run()
        button_by_label(at, "View Input Summary").click().run()
        self.assertEqual(list(at.exception), [])
        self.assertTrue(at.session_state["show_input_summary"])
        self.assertGreaterEqual(len(at.dataframe), 1)


class PageContentTests(unittest.TestCase):
    def _page(self, key: str) -> AppTest:
        at = make_app()
        at.session_state["active_page"] = key
        at.run()
        return at

    def test_explainable_ai_has_global_and_individual_tabs(self) -> None:
        at = self._page("explainable_ai")
        self.assertEqual(list(at.exception), [])
        labels = [tab.label for tab in at.tabs]
        self.assertEqual(
            labels,
            ["Global feature importance", "Individual prediction", "Method"],
        )
        self.assertTrue(len(at.selectbox) >= 1)

    def test_data_insights_renders_dataset_and_download(self) -> None:
        at = self._page("data_insights")
        self.assertEqual(list(at.exception), [])
        downloads = at.get("download_button")
        self.assertEqual(downloads[0].label, "Download dataset (CSV)")
        self.assertGreaterEqual(len(at.dataframe), 1)

    def test_model_performance_shows_real_metrics(self) -> None:
        at = self._page("model_performance")
        self.assertEqual(list(at.exception), [])
        self.assertGreaterEqual(len(at.dataframe), 1)
        table = at.dataframe[0].value
        self.assertFalse((table.astype(str) == "Pending").any().any())
        self.assertIn("Random Forest", table.astype(str).to_string())
        self.assertIn("98.00%", table.astype(str).to_string())
        self.assertIn("Evaluation results loaded", html_text(at))

    def test_about_shows_team_and_modules(self) -> None:
        at = self._page("about")
        self.assertEqual(list(at.exception), [])
        rendered = html_text(at)
        for text in ("FADP", "CE", "UI", "Member 4"):
            self.assertIn(text, rendered)

    def test_user_guide_shows_tabs_and_faq(self) -> None:
        at = self._page("user_guide")
        self.assertEqual(list(at.exception), [])
        labels = [tab.label for tab in at.tabs]
        self.assertEqual(
            labels,
            ["Getting started", "Parameter guide", "Results & SHAP", "FAQ"],
        )
        self.assertIn("Frequently Asked Questions", html_text(at))
        self.assertGreaterEqual(len(at.dataframe), 1)


if __name__ == "__main__":
    unittest.main()
