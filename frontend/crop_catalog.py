"""Reference metadata for the ten crop classes used by the trained model.

Only descriptive metadata lives here. Actual predictions, probabilities and
SHAP values come from the trained model and explainer in ``backend``.
"""

from __future__ import annotations

CROP_CATALOG: dict[str, dict] = {
    "Chickpea": {
        "category": "Pulses",
        "season": "Rabi",
        "description": (
            "A cool-season pulse grown in drier, neutral soils. It is valued for "
            "protein and for improving soil nitrogen."
        ),
    },
    "Cotton": {
        "category": "Fibre & Cash Crops",
        "season": "Kharif",
        "description": (
            "A long-season fibre crop that performs well in warm, humid conditions "
            "with moderate nutrient and water supply."
        ),
    },
    "Lentil": {
        "category": "Pulses",
        "season": "Rabi",
        "description": (
            "A cool-season pulse suited to moderate temperatures and well-drained "
            "soil. It is an important source of plant protein."
        ),
    },
    "Maize": {
        "category": "Cereals",
        "season": "Kharif / Spring",
        "description": (
            "A versatile cereal that grows across a range of warm climates and "
            "responds well to balanced soil nutrients."
        ),
    },
    "Mung Bean": {
        "category": "Pulses",
        "season": "Kharif / Zaid",
        "description": (
            "A short-duration pulse that grows in warm, humid conditions and adds "
            "nitrogen to the soil."
        ),
    },
    "Mustard": {
        "category": "Oilseeds",
        "season": "Rabi",
        "description": (
            "A cool-season oilseed crop grown for edible oil and seed meal, with "
            "moderate nutrient and rainfall requirements."
        ),
    },
    "Potato": {
        "category": "Tubers",
        "season": "Rabi",
        "description": (
            "A tuber crop that prefers cooler temperatures, fertile soil and "
            "reliable moisture during tuber formation."
        ),
    },
    "Rice": {
        "category": "Cereals",
        "season": "Kharif",
        "description": (
            "A water-intensive cereal commonly grown in warm, humid conditions with "
            "high rainfall and fertile soil."
        ),
    },
    "Sugarcane": {
        "category": "Fibre & Cash Crops",
        "season": "Kharif / Perennial",
        "description": (
            "A high-biomass cash crop that requires a long warm growing season and "
            "substantial water supply."
        ),
    },
    "Wheat": {
        "category": "Cereals",
        "season": "Rabi",
        "description": (
            "A major cool-season cereal crop that performs well in fertile soil with "
            "moderate rainfall and lower humidity."
        ),
    },
}

CROP_NAMES: tuple[str, ...] = tuple(CROP_CATALOG)
CROP_CATEGORIES: tuple[str, ...] = tuple(
    dict.fromkeys(crop["category"] for crop in CROP_CATALOG.values())
)

CATEGORY_ICON = {
    "Cereals": "wheat",
    "Pulses": "pulses",
    "Fibre & Cash Crops": "cashcrop",
    "Oilseeds": "cashcrop",
    "Tubers": "crop",
}


def crop_metadata(name: str) -> dict:
    """Return display metadata for a crop label with a safe fallback."""

    return CROP_CATALOG.get(
        name,
        {
            "category": "Other",
            "season": "Not specified",
            "description": "Crop label present in the trained model.",
        },
    )


def category_for(name: str) -> str:
    return str(crop_metadata(name)["category"])
