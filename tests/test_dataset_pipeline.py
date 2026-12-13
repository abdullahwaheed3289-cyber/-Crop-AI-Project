"""Tests for the Member 1 dataset pipeline ported from the analysis notebook."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from backend.dataset_pipeline import (
    CROP_LABEL_MAP,
    analysis_summary,
    build_clean_dataset,
    export_cleaned_dataset,
    load_raw_dataset,
    pipeline_status,
    translate_labels,
    verify_against_integrated,
)
from backend.preprocessing import (
    DatasetFormatError,
    DatasetUnavailableError,
    load_cleaned_dataset,
)
from config import FEATURE_ORDER, RAW_DATA_PATH
from frontend.crop_catalog import CROP_NAMES


class DatasetPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.frame = build_clean_dataset()

    def test_raw_dataset_is_available(self) -> None:
        self.assertTrue(RAW_DATA_PATH.exists())
        raw = load_raw_dataset()
        self.assertEqual(len(raw), 1000)
        self.assertEqual(set(raw["label"]), set(CROP_LABEL_MAP))

    def test_labels_translate_to_model_classes(self) -> None:
        self.assertEqual(len(CROP_LABEL_MAP), 10)
        self.assertEqual(set(self.frame["label"]), set(CROP_NAMES))

    def test_clean_dataset_shape_and_quality(self) -> None:
        self.assertEqual(self.frame.shape, (1000, 8))
        self.assertEqual(list(self.frame.columns), [*FEATURE_ORDER, "label"])
        self.assertEqual(int(self.frame.isna().sum().sum()), 0)
        self.assertEqual(int(self.frame.duplicated().sum()), 0)

    def test_analysis_summary_matches_dataset(self) -> None:
        summary = analysis_summary()
        self.assertEqual(summary["rows"], 1000)
        self.assertEqual(summary["classes"], 10)
        self.assertEqual(summary["missing_values"], 0)
        self.assertEqual(summary["duplicate_rows"], 0)
        self.assertEqual(sum(summary["class_counts"].values()), 1000)

    def test_rebuild_matches_integrated_dataset(self) -> None:
        verification = verify_against_integrated()
        self.assertTrue(verification["integrated_exists"])
        self.assertTrue(verification["matches"])

    def test_unknown_label_is_rejected(self) -> None:
        frame = pd.DataFrame({"label": ["Chawal", "Unknown"]})
        with self.assertRaises(DatasetFormatError):
            translate_labels(frame)

    def test_missing_raw_file_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.csv"
            with self.assertRaises(DatasetUnavailableError):
                load_raw_dataset(missing)

    def test_export_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "rebuilt.csv"
            written = export_cleaned_dataset(target)
            self.assertEqual(written, target)
            self.assertTrue(target.exists())
            rebuilt = load_cleaned_dataset(target)
            self.assertTrue(rebuilt.equals(self.frame))

    def test_pipeline_status_reports_sync(self) -> None:
        status = pipeline_status()
        self.assertTrue(status["raw_exists"])
        self.assertTrue(status["integrated_exists"])
        self.assertTrue(status["model_exists"])
        self.assertTrue(status["integrated_matches_rebuild"])
        self.assertIsNone(status["error"])


if __name__ == "__main__":
    unittest.main()
