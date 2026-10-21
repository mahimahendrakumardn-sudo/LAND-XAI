"""
Phase 12: High-Level Hotspot Detection Service.
Coordinates spatial density clustering, built-up exclusion,
hotspot registry retrieval, and RFC 7946 GeoJSON export.
"""

import logging
import numpy as np
from typing import Dict, Any, List, Optional

from app.services.hotspots.hotspot_store import HotspotStore
from app.services.risk_service import RiskService
from app.schemas.hotspots import HotspotDetectionRequest

logger = logging.getLogger(__name__)

class HotspotService:
    def __init__(self):
        self.store = HotspotStore()
        self.risk_service = RiskService()

    def get_hotspots(
        self,
        hotspot_level: Optional[str] = None,
        min_risk_score: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        return self.store.get_all(hotspot_level=hotspot_level, min_risk_score=min_risk_score)

    def get_hotspot_by_id(self, identifier: str) -> Optional[Dict[str, Any]]:
        return self.store.get_by_id_or_code(identifier)

    def get_geojson(self, hotspot_level: Optional[str] = None) -> Dict[str, Any]:
        return self.store.get_geojson(hotspot_level=hotspot_level)

    def get_summary(self) -> Dict[str, Any]:
        hotspots = self.store.get_all()
        if not hotspots:
            return {
                "total_hotspots": 0,
                "high_count": 0,
                "medium_count": 0,
                "low_count": 0,
                "total_area_hectares": 0.0,
                "avg_cluster_risk": 0.0,
                "dominant_corridor": "None",
                "study_area_name": "Bengaluru Urban"
            }

        high_count = sum(1 for h in hotspots if h["hotspot_level"] == "HIGH")
        med_count = sum(1 for h in hotspots if h["hotspot_level"] == "MEDIUM")
        low_count = sum(1 for h in hotspots if h["hotspot_level"] == "LOW")
        total_area = round(sum(h["area_hectares"] for h in hotspots), 2)
        avg_risk = round(float(np.mean([h["avg_risk_score"] for h in hotspots])), 4)

        # Dominant transition
        transitions = [h["dominant_transition"] for h in hotspots]
        dom_trans = max(set(transitions), key=transitions.count)

        return {
            "total_hotspots": len(hotspots),
            "high_count": high_count,
            "medium_count": med_count,
            "low_count": low_count,
            "total_area_hectares": total_area,
            "avg_cluster_risk": avg_risk,
            "dominant_corridor": dom_trans,
            "study_area_name": "Bengaluru Urban"
        }

    def detect_hotspots(self, request: HotspotDetectionRequest) -> List[Dict[str, Any]]:
        """
        Runs on-demand spatial density clustering across all station candidates.
        """
        # Pull candidate stations evaluated by risk engine across historical peri-urban baseline
        stations = self.risk_service.get_stations_risk(
            horizon_years=3, 
            model_name="ensemble",
            evaluation_year=2023
        )

        candidates = [
            {
                "id": s["station_id"],
                "name": s["station_name"],
                "zone": s["zone"],
                "coordinates": s["coordinates"],
                "current_class": s["current_class"],
                "risk_score": s["risk_score"],
                "dominant_transition": f"{s['current_class']} -> Built-up"
            }
            for s in stations
        ]

        return self.store.detect_and_register(
            candidates,
            eps_km=request.eps_km,
            min_samples=request.min_samples,
            min_risk_score=request.min_risk_score,
            exclude_established_builtup=request.exclude_established_builtup
        )
