import os
import json
import logging
import datetime
from typing import Dict, Any, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Representative spatial pilot locations across Bengaluru Urban
BENGALURU_PILOT_STATIONS = [
    {"id": "BLR-DEV-001", "name": "Devanahalli / Airport Expansion Corridor", "coords": [77.7126, 13.2483], "zone": "North Peri-Urban"},
    {"id": "BLR-WHI-002", "name": "Whitefield / ITPL Outskirts", "coords": [77.7499, 12.9698], "zone": "East Tech Corridor"},
    {"id": "BLR-SAR-003", "name": "Sarjapur / Dommasandra Transition Zone", "coords": [77.7801, 12.8622], "zone": "South-East Expansion"},
    {"id": "BLR-ELC-004", "name": "Electronic City / Hebbagodi Border", "coords": [77.6762, 12.8399], "zone": "South Industrial"},
    {"id": "BLR-KEN-005", "name": "Kengeri / Mysore Road Fringe", "coords": [77.4831, 12.9081], "zone": "West Sub-Urban"},
    {"id": "BLR-YEL-006", "name": "Yelahanka / Avalahalli Lake Basin", "coords": [77.5963, 13.1007], "zone": "North Lake System"},
    {"id": "BLR-BEL-007", "name": "Bellandur-Varthur Wetland Buffer", "coords": [77.6741, 12.9362], "zone": "Wetland Ecology"},
    {"id": "BLR-HES-008", "name": "Hessarghatta Grassland / Rural Fringe", "coords": [77.4892, 13.1539], "zone": "North-West Ecological Reserve"}
]

class MultiTemporalDataCubeEngine:
    """
    Core Multi-Temporal Data Cube Engine.
    Maintains temporal sequence across 2022 -> 2023 -> 2024 -> 2025 -> 2026,
    preserving intra-annual observations and structured spatial unit profiles.
    """

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(MultiTemporalDataCubeEngine, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return
        self.cubes: Dict[str, Dict[str, Any]] = {}
        self._initialize_default_pilot_cube()
        self._initialized = True

    def _initialize_default_pilot_cube(self):
        """Constructs the standard benchmark data cube for Bengaluru Urban (2022 - 2026)."""
        cube_id = "CUBE-BLR-2022-2026"
        years = [2022, 2023, 2024, 2025, 2026]
        spatial_units = []

        for station in BENGALURU_PILOT_STATIONS:
            loc_id = station["id"]
            coords = station["coords"]
            name = station["name"]
            zone = station["zone"]

            unit_observations = self._generate_temporal_sequence_for_location(loc_id, zone, years)
            
            spatial_units.append({
                "location_id": loc_id,
                "name": name,
                "zone": zone,
                "study_area": "Bengaluru Urban",
                "coordinates": coords,
                "observations": unit_observations,
                "summary": self._compute_location_temporal_summary(unit_observations)
            })

        self.cubes[cube_id] = {
            "cube_id": cube_id,
            "title": "Bengaluru Urban Multi-Temporal Data Cube (2022-2026)",
            "study_area_id": 2,
            "study_area_name": "Bengaluru Urban",
            "bbox": [77.46, 12.73, 77.78, 13.14],
            "temporal_range": {"start_year": 2022, "end_year": 2026},
            "total_spatial_units": len(spatial_units),
            "total_observations": sum(len(u["observations"]) for u in spatial_units),
            "spatial_units": spatial_units,
            "created_at": datetime.datetime.utcnow().isoformat() + "Z"
        }
        logger.info(f"Initialized benchmark multi-temporal data cube: {cube_id}")

    def _generate_temporal_sequence_for_location(self, loc_id: str, zone: str, years: List[int]) -> List[Dict[str, Any]]:
        """
        Synthesizes multi-temporal observation sequence reflecting realistic land dynamics
        in Bengaluru's distinct urban-rural gradient.
        """
        observations = []
        is_expansion_zone = "Corridor" in zone or "Expansion" in zone or "Transition" in zone

        for yr_idx, year in enumerate(years):
            # Preserving multiple observations per year (Pre-monsoon Apr, Post-monsoon Nov)
            dates = [
                f"{year}-04-15",  # Dry / Pre-monsoon
                f"{year}-11-20"   # Post-monsoon vegetation peak
            ]

            for d_idx, obs_date in enumerate(dates):
                season = "pre_monsoon" if d_idx == 0 else "post_monsoon"
                
                # Dynamic evolution modeling across 2022 -> 2026
                if is_expansion_zone:
                    # Trajectory: Cropland/Vegetation -> Mixed/Bare -> Built-up
                    if year <= 2023:
                        lulc = "Cropland" if season == "post_monsoon" else "Bare/Sparse land"
                        ndvi = 0.52 if season == "post_monsoon" else 0.28
                        ndbi = -0.15
                        probs = {"Built-up": 0.08, "Cropland": 0.65, "Tree/Forest": 0.12, "Grassland": 0.08, "Water": 0.01, "Bare/Sparse land": 0.06}
                    elif year == 2024:
                        lulc = "Bare/Sparse land" # Land clearing phase
                        ndvi = 0.22
                        ndbi = 0.08
                        probs = {"Built-up": 0.32, "Cropland": 0.20, "Tree/Forest": 0.05, "Grassland": 0.05, "Water": 0.01, "Bare/Sparse land": 0.37}
                    else: # 2025-2026
                        lulc = "Built-up" # Permanent construction
                        ndvi = 0.12
                        ndbi = 0.38
                        probs = {"Built-up": 0.84, "Cropland": 0.05, "Tree/Forest": 0.03, "Grassland": 0.02, "Water": 0.01, "Bare/Sparse land": 0.05}
                elif "Wetland" in zone or "Lake" in zone:
                    # Wetland dynamics
                    lulc = "Water" if season == "post_monsoon" else "Grassland"
                    ndvi = 0.45 if season == "post_monsoon" else 0.30
                    ndbi = -0.25
                    probs = {"Built-up": 0.12, "Cropland": 0.08, "Tree/Forest": 0.15, "Grassland": 0.25, "Water": 0.38, "Bare/Sparse land": 0.02}
                elif "Reserve" in zone:
                    # Stable ecological area
                    lulc = "Tree/Forest"
                    ndvi = 0.68 if season == "post_monsoon" else 0.48
                    ndbi = -0.32
                    probs = {"Built-up": 0.02, "Cropland": 0.10, "Tree/Forest": 0.76, "Grassland": 0.10, "Water": 0.01, "Bare/Sparse land": 0.01}
                else:
                    # Urban core / established
                    lulc = "Built-up"
                    ndvi = 0.18
                    ndbi = 0.32
                    probs = {"Built-up": 0.88, "Cropland": 0.02, "Tree/Forest": 0.05, "Grassland": 0.02, "Water": 0.01, "Bare/Sparse land": 0.02}

                obs_record = {
                    "date": obs_date,
                    "year": year,
                    "season": season,
                    "source": "sentinel2",
                    "cloud_cover_pct": round(float(2.0 + (yr_idx * 1.1) % 4.5), 2),
                    "spectral_indices": {
                        "ndvi": round(float(ndvi), 4),
                        "ndbi": round(float(ndbi), 4),
                        "ndwi": round(float(-ndbi - 0.1), 4),
                        "bsi": round(float(-ndvi + 0.2), 4)
                    },
                    "lulc": lulc,
                    "probabilities": probs,
                    "quality": {
                        "cloud_mask": 0,
                        "quality_score": round(float(0.95 - (d_idx * 0.02)), 4),
                        "valid": True
                    }
                }
                observations.append(obs_record)

        return observations

    def _compute_location_temporal_summary(self, observations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculates trajectory, NDVI trend, and transition metrics for a spatial unit."""
        if not observations:
            return {}

        classes_sequence = [obs["lulc"] for obs in observations]
        years_sequence = [obs["year"] for obs in observations]
        ndvi_values = [obs["spectral_indices"]["ndvi"] for obs in observations]
        ndbi_values = [obs["spectral_indices"]["ndbi"] for obs in observations]

        first_class = classes_sequence[0]
        latest_class = classes_sequence[-1]
        has_changed = first_class != latest_class

        # Distinct class transition points
        trajectory_transitions = []
        for i in range(1, len(classes_sequence)):
            if classes_sequence[i] != classes_sequence[i - 1]:
                trajectory_transitions.append(f"{classes_sequence[i-1]} → {classes_sequence[i]} ({observations[i]['date']})")

        return {
            "initial_class_2022": first_class,
            "latest_class_2026": latest_class,
            "is_transformed": has_changed,
            "trajectory_type": "Persistent Transformation" if has_changed else "Stable",
            "transition_count": len(trajectory_transitions),
            "transitions": trajectory_transitions,
            "mean_ndvi": round(float(sum(ndvi_values) / len(ndvi_values)), 4),
            "ndvi_delta": round(float(ndvi_values[-1] - ndvi_values[0]), 4),
            "ndbi_delta": round(float(ndbi_values[-1] - ndbi_values[0]), 4)
        }

    def get_cube(self, cube_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves an entire data cube by ID."""
        return self.cubes.get(cube_id)

    def get_spatial_unit(self, cube_id: str, location_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves full temporal profile and observations for a specific spatial unit."""
        cube = self.get_cube(cube_id)
        if not cube:
            return None
        for unit in cube["spatial_units"]:
            if unit["location_id"] == location_id:
                return unit
        return None

    def query_timeseries(self, cube_id: str, location_id: str) -> Dict[str, Any]:
        """Returns structured time series suitable for graphing (NDVI, NDBI, LULC class)."""
        unit = self.get_spatial_unit(cube_id, location_id)
        if not unit:
            return {"error": "Location not found in data cube"}

        series = []
        for obs in unit["observations"]:
            indices = obs.get("spectral_indices") or obs.get("indices") or {}
            ndvi_val = indices.get("ndvi", indices.get("NDVI", 0.0))
            ndbi_val = indices.get("ndbi", indices.get("NDBI", 0.0))
            series.append({
                "date": obs["date"],
                "year": obs.get("year"),
                "season": obs.get("season", "general"),
                "ndvi": ndvi_val,
                "ndbi": ndbi_val,
                "lulc": obs.get("lulc"),
                "builtup_prob": obs.get("probabilities", {}).get("Built-up", 0.0),
                "cropland_prob": obs.get("probabilities", {}).get("Cropland", 0.0),
                "vegetation_prob": obs.get("probabilities", {}).get("Tree/Forest", 0.0)
            })

        return {
            "location_id": unit["location_id"],
            "name": unit["name"],
            "coordinates": unit["coordinates"],
            "summary": unit["summary"],
            "timeseries": series
        }

    def get_temporal_slice(self, cube_id: str, year: int) -> List[Dict[str, Any]]:
        """Slices the data cube at a specific year across all spatial units."""
        cube = self.get_cube(cube_id)
        if not cube:
            return []

        sliced = []
        for unit in cube["spatial_units"]:
            year_obs = [obs for obs in unit["observations"] if obs["year"] == year]
            if year_obs:
                latest_year_obs = year_obs[-1]
                sliced.append({
                    "location_id": unit["location_id"],
                    "name": unit["name"],
                    "coordinates": unit["coordinates"],
                    "year": year,
                    "date": latest_year_obs["date"],
                    "lulc": latest_year_obs["lulc"],
                    "probabilities": latest_year_obs["probabilities"],
                    "ndvi": latest_year_obs["spectral_indices"]["ndvi"],
                    "ndbi": latest_year_obs["spectral_indices"]["ndbi"]
                })

        return sliced
