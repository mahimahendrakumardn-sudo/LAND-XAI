import logging
from typing import Dict, Any, List, Optional
from app.services.change.change_types import CHANGE_TYPES, PERSISTENCE_LEVELS
from app.services.change.trajectory_builder import analyze_temporal_trajectory
from app.services.change.spectral_diff import compute_pairwise_spectral_diff
from app.services.datacube.datacube_engine import MultiTemporalDataCubeEngine

logger = logging.getLogger(__name__)

class ChangeEngine:
    """
    Module 5 — Temporal Change Detection Engine.
    Detects 5 canonical land transformation modes (sudden, gradual, seasonal, persistent, anomalous),
    builds discrete trajectories across the 2022-2026 data cube,
    and analyzes multi-date spectral differences.
    """

    def __init__(self, datacube_engine: Optional[MultiTemporalDataCubeEngine] = None):
        self.datacube_engine = datacube_engine or MultiTemporalDataCubeEngine()

    def get_change_types(self) -> List[Dict[str, Any]]:
        return CHANGE_TYPES

    def get_persistence_levels(self) -> List[Dict[str, Any]]:
        return PERSISTENCE_LEVELS

    def analyze_unit(
        self,
        location_id: str,
        cube_id: str = "CUBE-BLR-2022-2026"
    ) -> Optional[Dict[str, Any]]:
        """Analyzes multi-temporal trajectory for a specific spatial unit in the data cube."""
        cube = self.datacube_engine.cubes.get(cube_id)
        if not cube:
            return None

        unit = next((u for u in cube["spatial_units"] if u["location_id"] == location_id), None)
        if not unit:
            return None

        meta = {
            "name": unit.get("name"),
            "zone": unit.get("zone"),
            "coordinates": unit.get("coordinates")
        }
        return analyze_temporal_trajectory(location_id, unit.get("observations", []), meta)

    def analyze_all_units(
        self,
        cube_id: str = "CUBE-BLR-2022-2026"
    ) -> List[Dict[str, Any]]:
        """Analyzes all spatial units across the specified multi-temporal data cube."""
        cube = self.datacube_engine.cubes.get(cube_id)
        if not cube:
            return []

        results = []
        for unit in cube["spatial_units"]:
            meta = {
                "name": unit.get("name"),
                "zone": unit.get("zone"),
                "coordinates": unit.get("coordinates")
            }
            traj = analyze_temporal_trajectory(unit["location_id"], unit.get("observations", []), meta)
            results.append(traj)

        return results

    def detect_custom_trajectory(
        self,
        location_id: str,
        observations: List[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Classifies change from an arbitrary user-submitted multi-temporal observation sequence."""
        return analyze_temporal_trajectory(location_id, observations, metadata)

    def analyze_pairwise_change(
        self,
        obs1: Dict[str, Any],
        obs2: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculates bi-temporal change between two specific satellite observation dates.
        """
        c1 = obs1.get("lulc") or obs1.get("predicted_class", "Unknown")
        c2 = obs2.get("lulc") or obs2.get("predicted_class", "Unknown")
        is_changed = (c1 != c2)

        spec_diff = compute_pairwise_spectral_diff(obs1, obs2)
        delta_ndvi = abs(spec_diff.get("delta_ndvi", 0.0))
        delta_ndbi = abs(spec_diff.get("delta_ndbi", 0.0))

        if not is_changed:
            change_type = "stable"
        elif delta_ndvi > 0.30 or delta_ndbi > 0.25:
            change_type = "sudden"
        else:
            change_type = "gradual"

        from app.services.change.change_types import get_ecological_severity
        severity = get_ecological_severity(c1, c2) if is_changed else 0.0

        return {
            "from_date": obs1.get("date"),
            "to_date": obs2.get("date"),
            "from_class": c1,
            "to_class": c2,
            "is_changed": is_changed,
            "change_type": change_type,
            "ecological_severity": severity,
            "spectral_diff": spec_diff
        }

    def get_change_summary(self, cube_id: str = "CUBE-BLR-2022-2026") -> Dict[str, Any]:
        """Computes system-level change statistics across all monitored spatial units."""
        units = self.analyze_all_units(cube_id)

        type_counts = {"persistent": 0, "gradual": 0, "sudden": 0, "seasonal": 0, "anomalous": 0}
        persistence_counts = {"stable": 0, "seasonal": 0, "temporary": 0, "uncertain": 0, "persistent": 0}
        transitions_map = {}

        total_analyzed = len(units)
        transformed_units = 0

        for u in units:
            ct = u.get("change_type", "persistent")
            pl = u.get("persistence_level", "stable")

            if ct in type_counts:
                type_counts[ct] += 1
            if pl in persistence_counts:
                persistence_counts[pl] += 1

            if u.get("net_change_detected"):
                transformed_units += 1
                trans_label = f"{u['initial_class']} -> {u['latest_class']}"
                transitions_map[trans_label] = transitions_map.get(trans_label, 0) + 1

        dominant_transitions = [
            {"transition": k, "count": v}
            for k, v in sorted(transitions_map.items(), key=lambda item: item[1], reverse=True)
        ]

        return {
            "cube_id": cube_id,
            "total_units_analyzed": total_analyzed,
            "total_transformed_units": transformed_units,
            "transformation_rate_pct": round((transformed_units / (total_analyzed or 1)) * 100, 2),
            "change_type_breakdown": type_counts,
            "persistence_level_breakdown": persistence_counts,
            "dominant_transitions": dominant_transitions
        }
