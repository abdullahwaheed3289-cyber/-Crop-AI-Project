"""Run Member 1's dataset analysis outside Colab.

The notebook used ``/content`` paths and Google Colab downloads. This script
uses the project-relative raw dataset, checks it against the cleaned CSV used
by the app, and only rewrites that CSV when ``--write`` is passed.

Examples::

    python scripts/run_dataset_analysis.py
    python scripts/run_dataset_analysis.py --write
    python scripts/run_dataset_analysis.py --raw-path docs/source_data/pakistan_crop_recommendation.csv
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.dataset_pipeline import (  # noqa: E402
    CROP_LABEL_MAP,
    analysis_summary,
    export_cleaned_dataset,
    pipeline_status,
    verify_against_integrated,
)
from backend.preprocessing import DatasetFormatError, DatasetUnavailableError  # noqa: E402
from config import DATA_PATH  # noqa: E402


def _format_report(
    summary: dict[str, object],
    status: dict[str, object],
    verification: dict[str, object],
    output: Path,
    written: Path | None,
) -> str:
    class_counts = summary["class_counts"]
    lines = [
        "Member 1 dataset analysis",
        f"Raw file        : {summary['raw_path']}",
        f"Rows / features : {summary['rows']} / {summary['features']}",
        f"Crop classes    : {summary['classes']}",
        f"Missing values  : {summary['missing_values']}",
        f"Duplicate rows  : {summary['duplicate_rows']}",
        "Crop counts     : "
        + ", ".join(f"{name} {count}" for name, count in class_counts.items()),
        "Label mapping   : "
        + ", ".join(f"{source} -> {target}" for source, target in CROP_LABEL_MAP.items()),
        f"Integrated file : {verification['integrated_path']} "
        f"(exists={verification['integrated_exists']})",
        f"Matches rebuild : {verification['matches']}",
        f"Model artifact  : {status['model_path']} (exists={status['model_exists']})",
    ]
    if written is not None:
        lines.append(f"Wrote rebuilt dataset to {written}")
    else:
        lines.append("Dry run: pass --write to regenerate the cleaned dataset.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--raw-path",
        type=Path,
        default=None,
        help="Raw Pakistani-label CSV. Defaults to CROP_RAW_DATA_PATH.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DATA_PATH,
        help="Cleaned CSV target. Defaults to config.DATA_PATH.",
    )
    parser.add_argument(
        "--write",
        action="store_true",
        help="Write the rebuilt dataset to --output. Without this, only checks run.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print a machine-readable summary instead of the text report.",
    )
    args = parser.parse_args(argv)

    try:
        summary = analysis_summary(args.raw_path)
        written = (
            export_cleaned_dataset(args.output, args.raw_path) if args.write else None
        )
        verification = verify_against_integrated(args.raw_path, args.output)
        status = pipeline_status()
    except (DatasetUnavailableError, DatasetFormatError) as exc:
        print(f"Dataset pipeline error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(
            json.dumps(
                {
                    "summary": summary,
                    "verification": verification,
                    "status": status,
                    "written": str(written) if written is not None else None,
                },
                indent=2,
            )
        )
    else:
        print(_format_report(summary, status, verification, args.output, written))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
