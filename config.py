"""Central configuration for the CropSense AI application.

Paths, feature metadata, example profiles, team information and theme constants
live here so page modules stay focused on presentation. The feature bounds and
example profiles are derived from the integrated 1,000-row Pakistan crop dataset.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

# ---------------------------------------------------------------------------
# Project identity
# ---------------------------------------------------------------------------
APP_NAME = "Intelligent Crop Recommendation System"
APP_SHORT_NAME = "CropSense AI"
APP_TAGLINE = "Crop recommendations from soil and weather data, with SHAP explanations"
PROJECT_TITLE = "Explainable Data Mining-Based Intelligent Crop Recommendation System"
UNIVERSITY = "National University of Technology (NUTECH)"
DEPARTMENT = "Department of Computer Engineering"
COURSE = "CEN4003 – Data Warehousing and Mining"
SEMESTER = "Fall 2026"
COURSE_INSTRUCTOR = "Madiha Arshad"
VERSION = "2.0.0 · Integrated"
BUILD_STAGE = "Integrated application"
FOUNDER_NAME = "ABDULLAH WAHEED"
FOUNDER_ROLE = (
    "Founder & Lead Application Developer (Member 4 — Streamlit UI & Integration)"
)
FOUNDER_CREDIT = "Founded & Developed by ABDULLAH WAHEED · NUTECH CEN4003 (Fall 2026)"

PROJECT_DESCRIPTION = (
    "This project develops an intelligent agricultural decision support system using "
    "data mining and Explainable Artificial Intelligence. It analyzes seven soil and "
    "environmental parameters to recommend suitable crops and explain the factors "
    "influencing the model's predictions."
)

# Leave blank until the repository URL is confirmed; the About page handles this.
PROJECT_REPO_URL = ""

# ---------------------------------------------------------------------------
# Filesystem paths (override with environment variables if needed)
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
ICONS_DIR = ASSETS_DIR / "icons"
DATA_DIR = ROOT_DIR / "data"
MODELS_DIR = ROOT_DIR / "models"
REPORTS_DIR = ROOT_DIR / "reports"
DOCS_DIR = ROOT_DIR / "docs"
STYLES_PATH = ASSETS_DIR / "styles.css"

# ---------------------------------------------------------------------------
# Runtime and deployment configuration
# ---------------------------------------------------------------------------
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8501"))

# Reserved for deployments that add a separate HTTP frontend. The current UI
# calls the backend services in-process, so this is intentionally optional.
FRONTEND_API_BASE_URL = os.environ.get("FRONTEND_API_BASE_URL", "").rstrip("/")


def _resolve_config_path(value: str | Path | None, default: Path) -> Path:
    """Resolve a configured path relative to the project root when not absolute."""

    if value is None or str(value).strip() == "":
        return default
    path = Path(value)
    return path if path.is_absolute() else ROOT_DIR / path


DATA_PATH = _resolve_config_path(
    os.environ.get("CROP_DATA_PATH", "data/crop_recommendation.csv"),
    DATA_DIR / "crop_recommendation.csv",
)
RAW_DATA_PATH = _resolve_config_path(
    os.environ.get(
        "CROP_RAW_DATA_PATH", "docs/source_data/pakistan_crop_recommendation.csv"
    ),
    DOCS_DIR / "source_data" / "pakistan_crop_recommendation.csv",
)
MODEL_PATH = _resolve_config_path(
    os.environ.get("CROP_MODEL_PATH", "models/best_crop_model.pkl"),
    MODELS_DIR / "best_crop_model.pkl",
)
EVALUATION_RESULTS_PATH = _resolve_config_path(
    os.environ.get("CROP_EVALUATION_PATH", "reports/model_metrics.json"),
    REPORTS_DIR / "model_metrics.json",
)

# ---------------------------------------------------------------------------
# Agricultural feature schema
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class FeatureSpec:
    """UI and validation metadata for one agricultural input feature."""

    key: str
    label: str
    short_label: str
    unit: str
    min_value: float
    max_value: float
    step: float
    default: float
    typical_min: float
    typical_max: float
    help_text: str
    description: str
    material_icon: str
    asset_icon: str


# The hard limits are the observed minimum and maximum in
# data/crop_recommendation.csv. The typical range is the central 5th-95th
# percentile band used to warn about unusual but still valid field conditions.
FEATURE_SPECS: dict[str, FeatureSpec] = {
    "N": FeatureSpec(
        key="N",
        label="Nitrogen (N)",
        short_label="Nitrogen",
        unit="kg/ha",
        min_value=0.0,
        max_value=140.0,
        step=1.0,
        default=72.0,
        typical_min=9.95,
        typical_max=126.62,
        help_text="Nitrogen available in the soil, measured in kg per hectare.",
        description="Supports leafy growth and protein formation in plants.",
        material_icon=":material/eco:",
        asset_icon="nitrogen",
    ),
    "P": FeatureSpec(
        key="P",
        label="Phosphorus (P)",
        short_label="Phosphorus",
        unit="kg/ha",
        min_value=30.0,
        max_value=80.0,
        step=1.0,
        default=55.0,
        typical_min=36.0,
        typical_max=77.0,
        help_text="Phosphorus available in the soil, measured in kg per hectare.",
        description="Supports root development, flowering and energy transfer.",
        material_icon=":material/science:",
        asset_icon="phosphorus",
    ),
    "K": FeatureSpec(
        key="K",
        label="Potassium (K)",
        short_label="Potassium",
        unit="kg/ha",
        min_value=15.0,
        max_value=99.9,
        step=0.1,
        default=42.0,
        typical_min=16.0,
        typical_max=84.0,
        help_text="Potassium available in the soil, measured in kg per hectare.",
        description="Supports water regulation, stress tolerance and crop quality.",
        material_icon=":material/water_drop:",
        asset_icon="potassium",
    ),
    "temperature": FeatureSpec(
        key="temperature",
        label="Temperature",
        short_label="Temperature",
        unit="°C",
        min_value=10.07,
        max_value=37.79,
        step=0.1,
        default=22.4,
        typical_min=13.6,
        typical_max=31.2,
        help_text="Average ambient growing temperature in degrees Celsius.",
        description="Affects germination, growth rate and crop suitability.",
        material_icon=":material/device_thermostat:",
        asset_icon="temperature",
    ),
    "humidity": FeatureSpec(
        key="humidity",
        label="Humidity",
        short_label="Humidity",
        unit="%",
        min_value=14.26,
        max_value=89.996,
        step=0.1,
        default=61.9,
        typical_min=16.7,
        typical_max=85.9,
        help_text="Relative humidity of the growing environment (0–100%).",
        description="Influences transpiration and moisture availability.",
        material_icon=":material/water:",
        asset_icon="humidity",
    ),
    "ph": FeatureSpec(
        key="ph",
        label="Soil pH",
        short_label="pH",
        unit="",
        min_value=5.005,
        max_value=8.869,
        step=0.1,
        default=6.7,
        typical_min=5.72,
        typical_max=7.79,
        help_text="Soil acidity or alkalinity on a scale from 0 (acidic) to 14 (alkaline).",
        description="Controls nutrient availability to plant roots.",
        material_icon=":material/science:",
        asset_icon="ph",
    ),
    "rainfall": FeatureSpec(
        key="rainfall",
        label="Rainfall",
        short_label="Rainfall",
        unit="mm",
        min_value=35.03,
        max_value=1497.78,
        step=1.0,
        default=297.0,
        typical_min=42.19,
        typical_max=1266.15,
        help_text="Expected rainfall for the growing period, measured in millimetres.",
        description="A major driver of water availability and crop selection.",
        material_icon=":material/rainy:",
        asset_icon="rainfall",
    ),
}

FEATURE_ORDER: tuple[str, ...] = ("N", "P", "K", "temperature", "humidity", "ph", "rainfall")
SOIL_FEATURES: tuple[str, ...] = ("N", "P", "K", "ph")
ENVIRONMENTAL_FEATURES: tuple[str, ...] = ("temperature", "humidity", "rainfall")


# ---------------------------------------------------------------------------
# Example profiles based on median conditions for real crops in the dataset
# ---------------------------------------------------------------------------
FIELD_PRESETS: dict[str, dict] = {
    "rice": {
        "label": "Rice field",
        "caption": "Warm, humid conditions with high rainfall",
        "icon": "wheat",
        "values": {
            "N": 80.0,
            "P": 47.0,
            "K": 40.0,
            "temperature": 23.7,
            "humidity": 82.2,
            "ph": 6.4,
            "rainfall": 233.0,
        },
    },
    "wheat": {
        "label": "Wheat field",
        "caption": "Cooler, drier conditions with moderate rainfall",
        "icon": "wheat",
        "values": {
            "N": 100.0,
            "P": 67.0,
            "K": 39.0,
            "temperature": 17.0,
            "humidity": 44.6,
            "ph": 7.0,
            "rainfall": 319.0,
        },
    },
    "cotton": {
        "label": "Cotton field",
        "caption": "Warm, humid conditions with lower rainfall",
        "icon": "cashcrop",
        "values": {
            "N": 117.0,
            "P": 46.0,
            "K": 19.0,
            "temperature": 24.0,
            "humidity": 80.0,
            "ph": 6.8,
            "rainfall": 80.0,
        },
    },
    "sugarcane": {
        "label": "Sugarcane field",
        "caption": "Warm conditions with very high rainfall",
        "icon": "wheat",
        "values": {
            "N": 107.8,
            "P": 43.0,
            "K": 60.7,
            "temperature": 31.2,
            "humidity": 63.4,
            "ph": 6.8,
            "rainfall": 1268.0,
        },
    },
    "maize": {
        "label": "Maize field",
        "caption": "Moderate warmth with balanced nutrients",
        "icon": "crop",
        "values": {
            "N": 76.0,
            "P": 48.5,
            "K": 20.0,
            "temperature": 22.8,
            "humidity": 65.3,
            "ph": 6.3,
            "rainfall": 83.5,
        },
    },
    "potato": {
        "label": "Potato field",
        "caption": "Cooler conditions with high potassium",
        "icon": "soil",
        "values": {
            "N": 78.8,
            "P": 65.4,
            "K": 79.2,
            "temperature": 18.6,
            "humidity": 65.9,
            "ph": 6.1,
            "rainfall": 476.4,
        },
    },
    "mustard": {
        "label": "Mustard field",
        "caption": "Cool, drier conditions with moderate rainfall",
        "icon": "crop",
        "values": {
            "N": 81.8,
            "P": 54.6,
            "K": 40.6,
            "temperature": 14.7,
            "humidity": 50.2,
            "ph": 6.7,
            "rainfall": 352.3,
        },
    },
    "chickpea": {
        "label": "Chickpea field",
        "caption": "Cool, dry conditions with high potassium",
        "icon": "pulses",
        "values": {
            "N": 39.0,
            "P": 68.0,
            "K": 79.0,
            "temperature": 18.9,
            "humidity": 16.7,
            "ph": 7.4,
            "rainfall": 79.7,
        },
    },
    "lentil": {
        "label": "Lentil field",
        "caption": "Mild conditions with low nitrogen",
        "icon": "pulses",
        "values": {
            "N": 16.5,
            "P": 68.0,
            "K": 19.0,
            "temperature": 24.9,
            "humidity": 64.1,
            "ph": 7.0,
            "rainfall": 46.6,
        },
    },
    "mungbean": {
        "label": "Mungbean field",
        "caption": "Warm, humid conditions with low rainfall",
        "icon": "pulses",
        "values": {
            "N": 22.0,
            "P": 47.0,
            "K": 20.0,
            "temperature": 28.4,
            "humidity": 86.0,
            "ph": 6.7,
            "rainfall": 49.0,
        },
    },
}

# ---------------------------------------------------------------------------
# Navigation
# ---------------------------------------------------------------------------
NAV_PAGES: tuple[dict[str, str], ...] = (
    {
        "key": "dashboard",
        "label": "Dashboard",
        "icon": ":material/space_dashboard:",
        "description": "Project overview, dataset facts and workflow",
    },
    {
        "key": "crop_recommendation",
        "label": "Crop Recommendation",
        "icon": ":material/agriculture:",
        "description": "Enter soil and environmental conditions",
    },
    {
        "key": "explainable_ai",
        "label": "Explainable AI (SHAP)",
        "icon": ":material/psychology:",
        "description": "Global and individual model explanations",
    },
    {
        "key": "data_insights",
        "label": "Agricultural Data Insights",
        "icon": ":material/analytics:",
        "description": "EDA distributions, relationships and outliers",
    },
    {
        "key": "model_performance",
        "label": "Model Performance",
        "icon": ":material/model_training:",
        "description": "Classification model comparison",
    },
    {
        "key": "about",
        "label": "About Project",
        "icon": ":material/info:",
        "description": "Scope, modules and project team",
    },
    {
        "key": "user_guide",
        "label": "Help / User Guide",
        "icon": ":material/help:",
        "description": "Step-by-step instructions and FAQ",
    },
)

PAGE_KEYS = tuple(page["key"] for page in NAV_PAGES)
PAGE_BY_KEY = {page["key"]: page for page in NAV_PAGES}
PAGE_LABEL_BY_KEY = {page["key"]: page["label"] for page in NAV_PAGES}
PAGE_KEY_BY_LABEL = {page["label"]: page["key"] for page in NAV_PAGES}

# ---------------------------------------------------------------------------
# Team (names are intentionally configurable)
# ---------------------------------------------------------------------------
TEAM_MEMBERS: tuple[dict, ...] = (
    {
        "member": "Member 1",
        "name": "Hassan Nisar",
        "role": "Data Analyst",
        "module": "FADP Module",
        "responsibilities": [
            "Dataset collection and understanding",
            "Data cleaning, missing values and duplicates",
            "Preprocessing and feature analysis",
            "Exploratory data analysis and visualisations",
        ],
        "icon": "database",
        "accent": "emerald",
        "highlight": False,
        "status": "Integrated",
    },
    {
        "member": "Member 2",
        "name": "M. Saifullah",
        "role": "Machine Learning Engineer",
        "module": "CE Module",
        "responsibilities": [
            "Decision Tree, KNN and Random Forest models",
            "Training, evaluation and model comparison",
            "Best-performing model selection",
            "Prediction pipeline and saved model artefacts",
        ],
        "icon": "brain",
        "accent": "forest",
        "highlight": False,
        "status": "Integrated",
    },
    {
        "member": "Member 3",
        "name": "Sarjeel Ahmed",
        "role": "Explainable AI Engineer",
        "module": "CE Module",
        "responsibilities": [
            "SHAP explainer integration",
            "Global feature importance analysis",
            "SHAP summary visualisations",
            "Individual prediction interpretation",
        ],
        "icon": "target",
        "accent": "gold",
        "highlight": False,
        "status": "Integrated",
    },
    {
        "member": "Member 4",
        "name": "ABDULLAH WAHEED",
        "role": "Founder & Lead Application Developer (Member 4 — Streamlit UI & Integration)",
        "module": "UI Module",
        "responsibilities": [
            "Project Coordination",
            "UI/UX Architecture",
            "Streamlit Frontend Development",
            "System Integration",
            "Application Testing",
            "GitHub Repository Management",
            "Final Project Demonstration",
            "Frontend Architecture and Component Development",
        ],
        "icon": "layout",
        "accent": "emerald",
        "highlight": True,
        "badge": "Founder",
        "status": "Integrated",
    },
)

PROJECT_MODULES: tuple[dict, ...] = (
    {
        "code": "FADP",
        "name": "Feature Analysis and Data Preprocessing",
        "description": (
            "Cleans and prepares the Pakistan crop dataset through missing-value "
            "handling, duplicate removal, feature analysis and exploratory data analysis."
        ),
        "owner": "Hassan Nisar",
        "icon": "database",
    },
    {
        "code": "CE",
        "name": "Classification and Explanation",
        "description": (
            "Compares Decision Tree, K-Nearest Neighbors and Random Forest, selects the "
            "best model and uses SHAP to explain global and individual predictions."
        ),
        "owner": "M. Saifullah & Sarjeel Ahmed",
        "icon": "brain",
    },
    {
        "code": "UI",
        "name": "Streamlit-Based User Interface",
        "description": (
            "Provides the interactive decision-support workspace where users enter "
            "conditions, receive recommendations and explore explanations."
        ),
        "owner": "ABDULLAH WAHEED (Member 4)",
        "icon": "layout",
    },
)

# ---------------------------------------------------------------------------
# Visualisation
# ---------------------------------------------------------------------------
COLORS = {
    "forest": "#4ADE80",
    "emerald": "#22C55E",
    "emerald_light": "#4ADE80",
    "mint": "#0F2E1B",
    "background": "#060D08",
    "card": "rgba(30, 63, 32, 0.25)",
    "text": "#DDF6E5",
    "muted": "#8FB8A0",
    "border": "rgba(74, 222, 128, 0.18)",
    "gold": "#EAB308",
    "gold_light": "#3A2E08",
    "danger": "#F87171",
    "danger_light": "#3A1414",
    "blue": "#38BDF8",
    "blue_light": "#0C2A3A",
}

PLOTLY_CONFIG = {
    "displayModeBar": False,
    "responsive": True,
    "scrollZoom": False,
}

CHART_COLORWAY = (
    "#22C55E",
    "#EAB308",
    "#4ADE80",
    "#38BDF8",
    "#A3E635",
    "#F472B6",
    "#F97316",
    "#14B8A6",
)

CROP_CATEGORY_COLORS = {
    "Cereals": "#EAB308",
    "Pulses": "#22C55E",
    "Fibre & Cash Crops": "#A3E635",
    "Oilseeds": "#38BDF8",
    "Tubers": "#F97316",
}
