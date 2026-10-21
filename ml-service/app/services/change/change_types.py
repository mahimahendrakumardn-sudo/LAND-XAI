from typing import Dict, List, Any

# Standard 5 Change Types for LAND-XAI
CHANGE_TYPES: List[Dict[str, Any]] = [
    {
        "id": 1,
        "name": "sudden",
        "display_name": "Sudden Abrupt Transformation",
        "description": "Rapid categorical land conversion occurring within a single seasonal cycle (< 180 days).",
        "criteria": "Single-step class transition accompanied by sharp spectral index displacement (|ΔNDVI| > 0.30 or |ΔNDBI| > 0.25).",
        "badge_color": "#EA4335"
    },
    {
        "id": 2,
        "name": "gradual",
        "display_name": "Gradual Progressive Transition",
        "description": "Progressive, multi-year conversion exhibiting continuous monotonic vegetation decrease or built-up increase across >= 2 years.",
        "criteria": "Monotonic trend in spectral indices over 3+ consecutive epochs with progressive intermediate states (e.g. Cropland -> Bare clearing -> Construction -> Built-up).",
        "badge_color": "#FBBC04"
    },
    {
        "id": 3,
        "name": "seasonal",
        "display_name": "Seasonal Cyclical Variation",
        "description": "Regular intra-annual oscillation between agricultural vegetative and dry/fallow bare soil states without permanent structural change.",
        "criteria": "Cyclical alternation (A -> B -> A -> B) correlating with monsoon/dry cycles; long-term net structural shift is zero.",
        "badge_color": "#34A853"
    },
    {
        "id": 4,
        "name": "persistent",
        "display_name": "Verified Persistent Change",
        "description": "Permanent physical land transformation verified across consecutive multi-year observations with high certainty.",
        "criteria": "New land cover state maintained continuously for >= 3 consecutive observation epochs with mean class probability >= 0.70.",
        "badge_color": "#7B1FA2"
    },
    {
        "id": 5,
        "name": "anomalous",
        "display_name": "Ephemeral Anomaly / Sensor Outlier",
        "description": "Short-lived deviation or unconfirmed aberration returning to original state in the subsequent epoch.",
        "criteria": "Single-observation deviation (A -> B -> A) without persistent spectral support; often attributable to cloud shadows, standing water, or harvest.",
        "badge_color": "#70757A"
    }
]

# Standard 5 Persistence Levels
PERSISTENCE_LEVELS: List[Dict[str, Any]] = [
    {
        "level": "stable",
        "display_name": "Stable / Unchanged",
        "description": "Spatial unit remains in identical class throughout entire multi-year temporal sequence.",
        "threshold": "100% temporal class agreement across all observations"
    },
    {
        "level": "seasonal",
        "display_name": "Seasonal Oscillation",
        "description": "Periodic alternating pattern between two known seasonal phases (e.g. Cropland and Bare soil).",
        "threshold": "Oscillation index >= 0.60 with net multi-year stability"
    },
    {
        "level": "temporary",
        "display_name": "Temporary Disturbance",
        "description": "State transition that reverts within 12 months (e.g. temporary water logging or seasonal crop clearing).",
        "threshold": "Reversion observed within <= 2 consecutive observation epochs"
    },
    {
        "level": "uncertain",
        "display_name": "Uncertain / Inconclusive",
        "description": "Mixed spectral signals or low posterior classification confidence (entropy > 0.85).",
        "threshold": "Observation count < 3 or confidence < 0.65"
    },
    {
        "level": "persistent",
        "display_name": "Persistent Structural Shift",
        "description": "Irreversible structural land transformation maintained continuously into the latest observation.",
        "threshold": ">= 3 consecutive observations in new state with confidence >= 0.70"
    }
]

# Ecological Severity Matrix for Pairwise Land Conversions (0.00 to 1.00)
# Higher values indicate severe ecological or hydrologic risk
ECOLOGICAL_SEVERITY_WEIGHTS: Dict[str, float] = {
    # Water conversions (Highest risk)
    "Water->Built-up": 0.95,
    "Water->Bare/Sparse land": 0.85,
    "Water->Cropland": 0.70,
    "Water->Grassland": 0.50,

    # Forest / Tree canopy loss (High risk)
    "Tree/Forest->Built-up": 0.90,
    "Tree/Forest->Bare/Sparse land": 0.80,
    "Tree/Forest->Cropland": 0.55,
    "Tree/Forest->Grassland": 0.45,

    # Agricultural / Grassland loss to urbanization
    "Cropland->Built-up": 0.75,
    "Grassland->Built-up": 0.65,
    "Bare/Sparse land->Built-up": 0.45,

    # Soil clearing / Degradation
    "Cropland->Bare/Sparse land": 0.35,
    "Grassland->Bare/Sparse land": 0.40,

    # Eco-restoration / Afforestation (Positive transformations, minimal threat severity)
    "Built-up->Water": 0.20,
    "Bare/Sparse land->Tree/Forest": 0.05,
    "Bare/Sparse land->Cropland": 0.10,
    "Cropland->Tree/Forest": 0.05,

    # Default for unspecified transition
    "default": 0.25
}

def get_ecological_severity(from_class: str, to_class: str) -> float:
    """Calculates ecological impact severity for a specific transition."""
    if from_class == to_class:
        return 0.0
    key = f"{from_class}->{to_class}"
    return ECOLOGICAL_SEVERITY_WEIGHTS.get(key, ECOLOGICAL_SEVERITY_WEIGHTS["default"])
