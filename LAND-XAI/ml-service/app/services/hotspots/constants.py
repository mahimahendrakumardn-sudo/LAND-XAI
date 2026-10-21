"""
Phase 12: Hotspot Detection Constants.
Spatial clustering parameters, risk thresholds, and corridor profiles.
"""

from typing import Dict, Any, List

# Hotspot Classification Tiers
HOTSPOT_TIERS = {
    "HIGH": {
        "color": "#d32f2f",
        "fill_color": "rgba(211, 47, 47, 0.35)",
        "border": "#b71c1c",
        "label": "High Priority Hotspot",
        "description": "Dense cluster of imminent or active land conversion with severe ecological / infrastructure impact."
    },
    "MEDIUM": {
        "color": "#f57c00",
        "fill_color": "rgba(245, 124, 0, 0.30)",
        "border": "#e65100",
        "label": "Emerging Hotspot",
        "description": "Developing conversion frontier along secondary arterial corridors."
    },
    "LOW": {
        "color": "#388e3c",
        "fill_color": "rgba(56, 142, 60, 0.25)",
        "border": "#1b5e20",
        "label": "Low / Monitored Area",
        "description": "Sparse or low-probability transition activity under observation."
    }
}

# Standard Default Clustering Parameters
DEFAULT_EPS_KM = 8.5            # Neighborhood radius in km for spatial density clustering
DEFAULT_MIN_SAMPLES = 2         # Minimum units to form a persistent hotspot cluster
DEFAULT_MIN_RISK_SCORE = 0.40   # Minimum risk score threshold to qualify for cluster inclusion

# Known Bengaluru Growth Corridors for Clustering Corroboration
BENGALURU_HOTSPOT_CORRIDORS: List[Dict[str, Any]] = [
    {
        "name": "East Peripheral Tech Corridor",
        "code": "HOT-BLR-EAST",
        "dominant_transition": "Cropland -> Built-up",
        "primary_drivers": ["IT Corridor expansion", "Sarjapur Road widening", "Outer Ring Road commercialization"],
        "center": [77.7650, 12.9150]
    },
    {
        "name": "North Airport Expansion Frontier",
        "code": "HOT-BLR-NORTH",
        "dominant_transition": "Bare/Sparse land -> Built-up",
        "primary_drivers": ["Airport city development", "NH-44 logistics corridor", "Aero-SEZ speculation"],
        "center": [77.6540, 13.1740]
    },
    {
        "name": "South Wetland & Lake Buffer Encroachment",
        "code": "HOT-BLR-SOUTH-WETLAND",
        "dominant_transition": "Water Buffer -> Built-up",
        "primary_drivers": ["Catchment reclamation", "High-density residential encroachment", "Stormwater buffer loss"],
        "center": [77.6741, 12.9362]
    }
]
