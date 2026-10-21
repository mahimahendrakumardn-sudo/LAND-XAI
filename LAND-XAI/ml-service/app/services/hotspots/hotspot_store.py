"""
Phase 12: Hotspot Memory & Registry Store.
Maintains persistent spatial hotspot entities, baseline clusters,
and on-demand clustering recalculations with RFC 7946 GeoJSON export.
"""

import threading
import logging
from typing import Dict, Any, List, Optional
from shapely.geometry import Point, MultiPoint, Polygon, mapping

from app.services.hotspots.constants import HOTSPOT_TIERS
from app.services.hotspots.clustering_engine import HotspotClusteringEngine

logger = logging.getLogger(__name__)

class HotspotStore:
    def __init__(self):
        self._lock = threading.Lock()
        self._hotspots: List[Dict[str, Any]] = []
        self.clustering_engine = HotspotClusteringEngine()
        self._seed_baseline_hotspots()

    def _seed_baseline_hotspots(self):
        """Seeds initial verified spatial hotspots across Bengaluru Urban (2022-2026)."""
        baseline_configs = [
            {
                "id": 1,
                "hotspot_code": "HOT-BLR-001",
                "name": "East Peripheral Tech Corridor Hotspot",
                "hotspot_level": "HIGH",
                "avg_risk_score": 0.8850,
                "area_sqm": 18500000.0,
                "area_hectares": 1850.0,
                "event_count": 4,
                "dominant_transition": "Cropland -> Built-up",
                "study_area_id": 2,
                "study_area_name": "Bengaluru Urban",
                "detection_date": "2026-01-15",
                "constituent_units": [
                    {"location_id": "BLR-WHI-002", "name": "Whitefield / ITPL Outskirts", "coordinates": [77.7499, 12.9698], "current_class": "Cropland", "risk_score": 0.89},
                    {"location_id": "BLR-SAR-003", "name": "Sarjapur / Dommasandra Zone", "coordinates": [77.7801, 12.8622], "current_class": "Cropland", "risk_score": 0.90}
                ],
                "polygon_coords": [
                    [77.730, 12.840], [77.800, 12.840], [77.810, 12.980], [77.730, 12.980], [77.730, 12.840]
                ]
            },
            {
                "id": 2,
                "hotspot_code": "HOT-BLR-002",
                "name": "North Airport Expansion Frontier Hotspot",
                "hotspot_level": "HIGH",
                "avg_risk_score": 0.8420,
                "area_sqm": 24000000.0,
                "area_hectares": 2400.0,
                "event_count": 3,
                "dominant_transition": "Bare/Sparse land -> Built-up",
                "study_area_id": 2,
                "study_area_name": "Bengaluru Urban",
                "detection_date": "2026-02-01",
                "constituent_units": [
                    {"location_id": "BLR-DEV-001", "name": "Devanahalli / Airport Corridor", "coordinates": [77.7126, 13.2483], "current_class": "Bare/Sparse land", "risk_score": 0.85},
                    {"location_id": "BLR-YEL-006", "name": "Yelahanka / Avalahalli Basin", "coordinates": [77.5963, 13.1007], "current_class": "Water", "risk_score": 0.83}
                ],
                "polygon_coords": [
                    [77.580, 13.080], [77.730, 13.080], [77.740, 13.260], [77.580, 13.260], [77.580, 13.080]
                ]
            },
            {
                "id": 3,
                "hotspot_code": "HOT-BLR-003",
                "name": "Bellandur-Varthur Wetland Buffer Hotspot",
                "hotspot_level": "HIGH",
                "avg_risk_score": 0.9130,
                "area_sqm": 9800000.0,
                "area_hectares": 980.0,
                "event_count": 2,
                "dominant_transition": "Water Buffer -> Built-up",
                "study_area_id": 2,
                "study_area_name": "Bengaluru Urban",
                "detection_date": "2026-02-10",
                "constituent_units": [
                    {"location_id": "BLR-BEL-007", "name": "Bellandur Wetland Buffer", "coordinates": [77.6741, 12.9362], "current_class": "Water", "risk_score": 0.91}
                ],
                "polygon_coords": [
                    [77.650, 12.920], [77.710, 12.920], [77.710, 12.960], [77.650, 12.960], [77.650, 12.920]
                ]
            },
            {
                "id": 4,
                "hotspot_code": "HOT-BLR-004",
                "name": "West Sub-Urban Mysore Road Frontier",
                "hotspot_level": "MEDIUM",
                "avg_risk_score": 0.5840,
                "area_sqm": 11200000.0,
                "area_hectares": 1120.0,
                "event_count": 2,
                "dominant_transition": "Grassland -> Built-up",
                "study_area_id": 2,
                "study_area_name": "Bengaluru Urban",
                "detection_date": "2026-02-20",
                "constituent_units": [
                    {"location_id": "BLR-KEN-005", "name": "Kengeri / Mysore Road Fringe", "coordinates": [77.4831, 12.9081], "current_class": "Grassland", "risk_score": 0.58}
                ],
                "polygon_coords": [
                    [77.460, 12.890], [77.510, 12.890], [77.510, 12.930], [77.460, 12.930], [77.460, 12.890]
                ]
            }
        ]

        for b in baseline_configs:
            poly = Polygon(b["polygon_coords"])
            h = {
                "id": b["id"],
                "hotspot_code": b["hotspot_code"],
                "name": b["name"],
                "hotspot_level": b["hotspot_level"],
                "tier_metadata": HOTSPOT_TIERS[b["hotspot_level"]],
                "avg_risk_score": b["avg_risk_score"],
                "area_sqm": b["area_sqm"],
                "area_hectares": b["area_hectares"],
                "event_count": b["event_count"],
                "dominant_transition": b["dominant_transition"],
                "study_area_id": b["study_area_id"],
                "study_area_name": b["study_area_name"],
                "detection_date": b["detection_date"],
                "constituent_units": b["constituent_units"],
                "geometry": mapping(poly)
            }
            self._hotspots.append(h)

    def get_all(
        self,
        hotspot_level: Optional[str] = None,
        min_risk_score: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        with self._lock:
            results = list(self._hotspots)

        if hotspot_level and hotspot_level.upper() != "ALL":
            results = [h for h in results if h["hotspot_level"] == hotspot_level.upper()]

        if min_risk_score is not None:
            results = [h for h in results if h["avg_risk_score"] >= min_risk_score]

        results.sort(key=lambda x: x["avg_risk_score"], reverse=True)
        return results

    def get_by_id_or_code(self, identifier: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            for h in self._hotspots:
                if str(h["id"]) == str(identifier) or h["hotspot_code"].upper() == identifier.upper():
                    return h
        return None

    def get_geojson(self, hotspot_level: Optional[str] = None) -> Dict[str, Any]:
        """Compiles registered hotspots into RFC 7946 GeoJSON FeatureCollection."""
        hotspots = self.get_all(hotspot_level=hotspot_level)
        features = []
        for h in hotspots:
            features.append({
                "type": "Feature",
                "id": h["hotspot_code"],
                "geometry": h["geometry"],
                "properties": {
                    "id": h["id"],
                    "code": h["hotspot_code"],
                    "name": h["name"],
                    "level": h["hotspot_level"],
                    "color": h["tier_metadata"]["color"],
                    "fillColor": h["tier_metadata"]["fill_color"],
                    "avg_risk_score": h["avg_risk_score"],
                    "area_hectares": h["area_hectares"],
                    "area_sqm": h["area_sqm"],
                    "event_count": h["event_count"],
                    "dominant_transition": h["dominant_transition"],
                    "study_area": h["study_area_name"],
                    "detection_date": h["detection_date"]
                }
            })

        return {
            "type": "FeatureCollection",
            "crs": {
                "type": "name",
                "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}
            },
            "features": features
        }

    def detect_and_register(
        self,
        candidates: List[Dict[str, Any]],
        eps_km: float = 8.5,
        min_samples: int = 2,
        min_risk_score: float = 0.40,
        exclude_established_builtup: bool = True,
        persist: bool = False
    ) -> List[Dict[str, Any]]:
        """Runs clustering on candidates and optionally updates the store."""
        new_hotspots = self.clustering_engine.cluster_candidates(
            candidates,
            eps_km=eps_km,
            min_samples=min_samples,
            min_risk_score=min_risk_score,
            exclude_established_builtup=exclude_established_builtup
        )

        with self._lock:
            if persist and new_hotspots:
                self._hotspots = new_hotspots
            return new_hotspots
