"""
Phase 11: Future Transformation Risk Prediction Constants.
Scientific risk tiers, feature definitions, and geographic infrastructure landmarks.
"""

from typing import Dict, List, Tuple, Any

# Standardized 8 Risk Predictive Features
RISK_FEATURE_NAMES: List[str] = [
    "neighborhood_built_up_density",
    "road_corridor_proximity_score",
    "vegetation_loss_trend",
    "buildup_index_trend",
    "transition_frequency",
    "historical_persistence_vulnerability",
    "water_buffer_proximity_score",
    "current_class_vulnerability"
]

RISK_FEATURE_METADATA: Dict[str, Dict[str, str]] = {
    "neighborhood_built_up_density": {
        "label": "Neighborhood Built-Up Density",
        "description": "Proportion of neighboring parcels within 12km currently converted to Built-up.",
        "unit": "ratio [0-1]",
        "impact": "Positive (higher built-up surroundings amplify urban expansion pressure)"
    },
    "road_corridor_proximity_score": {
        "label": "Arterial Road Proximity",
        "description": "Exponential proximity decay to major transit corridors (NH-44, ORR, NICE expressway).",
        "unit": "index [0-1]",
        "impact": "Positive (nearer to arterial roads accelerates speculative conversion)"
    },
    "vegetation_loss_trend": {
        "label": "Vegetation Degradation Rate",
        "description": "Annualized negative slope of multi-temporal NDVI canopy density (-dNDVI/dt).",
        "unit": "annual delta",
        "impact": "Positive (canopy thinning precedes clearing and grading)"
    },
    "buildup_index_trend": {
        "label": "Impervious Surface Trend",
        "description": "Rate of multi-temporal NDBI increase indicating surfacing and foundation preparation.",
        "unit": "annual delta",
        "impact": "Positive (rising NDBI signals imminent impervious development)"
    },
    "transition_frequency": {
        "label": "Historical Transition Frequency",
        "description": "Number of land cover state shifts recorded in multi-temporal memory.",
        "unit": "count / 3",
        "impact": "Positive (frequent state instability indicates shifting land use)"
    },
    "historical_persistence_vulnerability": {
        "label": "Class Instability Index",
        "description": "Complement of natural class persistence (1.0 - P_persist from Phase 6 verification).",
        "unit": "index [0-1]",
        "impact": "Positive (lower vegetative persistence marks vulnerable parcels)"
    },
    "water_buffer_proximity_score": {
        "label": "Wetland / Lake Buffer Proximity",
        "description": "Proximity decay to sensitive wetland buffers and catchment basins.",
        "unit": "index [0-1]",
        "impact": "Ecological (indicates encroachment risk into fragile hydrological buffers)"
    },
    "current_class_vulnerability": {
        "label": "Baseline Class Vulnerability",
        "description": "Inherent empirical susceptibility of the current LULC class to urban conversion.",
        "unit": "score [0-1]",
        "impact": "Categorical susceptibility prior to local spatial pressures"
    }
}

# Empirical Baseline Vulnerability by Class
CLASS_BASELINE_VULNERABILITY: Dict[str, float] = {
    "Bare/Sparse land": 0.85,    # Speculative or cleared plots ready for construction
    "Cropland": 0.72,            # Agricultural fringe highly vulnerable to real estate conversion
    "Grassland": 0.55,           # Open scrub and pasture undergoing subdivision
    "Tree/Forest": 0.35,         # Protected or semi-protected canopy under peripheral pressure
    "Water": 0.20,               # Water bodies (encroachment occurs mainly on fringe/buffer)
    "Built-up": 0.05             # Already built-up; zero risk of initial conversion
}

# Scientific Risk Tiers
RISK_TIERS = {
    "LOW": {
        "threshold": (0.0, 0.35),
        "color": "#2e7d32",
        "bg": "#e8f5e9",
        "border": "#a5d6a7",
        "label": "Low Risk",
        "recommendation": "Stable interior parcel. Routine bi-annual satellite monitoring recommended."
    },
    "MEDIUM": {
        "threshold": (0.35, 0.65),
        "color": "#f57c00",
        "bg": "#fff3e0",
        "border": "#ffcc80",
        "label": "Moderate / Emerging Risk",
        "recommendation": "Peri-urban transitional fringe. Increase multi-temporal observation cadence to monthly."
    },
    "HIGH": {
        "threshold": (0.65, 1.00),
        "color": "#d32f2f",
        "bg": "#ffebee",
        "border": "#ef9a9a",
        "label": "High Transformation Risk",
        "recommendation": "Imminent high-probability conversion. Dispatch automated warning and field verification notice."
    }
}

# Major Bengaluru Infrastructure Corridors [lon, lat] reference points
BENGALURU_ROAD_CORRIDORS: List[Dict[str, Any]] = [
    {"name": "Outer Ring Road (Marathahalli - Bellandur)", "coords": [77.6974, 12.9352], "influence_radius_km": 6.0},
    {"name": "Airport Expressway (NH-44 North)", "coords": [77.6250, 13.1986], "influence_radius_km": 8.0},
    {"name": "Whitefield - Hope Farm Arterial", "coords": [77.7499, 12.9698], "influence_radius_km": 5.0},
    {"name": "Sarjapur - Dommasandra State Highway", "coords": [77.7801, 12.8622], "influence_radius_km": 6.0},
    {"name": "Hosur Road (NH-44 South / E-City)", "coords": [77.6762, 12.8399], "influence_radius_km": 6.0},
    {"name": "NICE Ring Road West (Kengeri)", "coords": [77.4831, 12.9081], "influence_radius_km": 5.0}
]

# Sensitive Wetland & Lake Centers [lon, lat]
BENGALURU_SENSITIVE_WATER_BODIES: List[Dict[str, Any]] = [
    {"name": "Bellandur-Varthur Wetland Complex", "coords": [77.6741, 12.9362], "critical_buffer_km": 2.5},
    {"name": "Avalahalli Lake Basin", "coords": [77.5963, 13.1007], "critical_buffer_km": 2.0},
    {"name": "Hessarghatta Reservoir Fringe", "coords": [77.4892, 13.1539], "critical_buffer_km": 3.0}
]
