"""
Phase 12: Spatial Density Clustering Engine for Land Transformation Hotspots.
Implements density-based spatial clustering (DBSCAN), built-up exclusion,
convex hull polygon generation, and RFC 7946 GeoJSON compilation.
"""

import math
import logging
import datetime
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from shapely.geometry import Point, MultiPoint, Polygon, mapping
from sklearn.cluster import DBSCAN

from app.services.hotspots.constants import (
    HOTSPOT_TIERS,
    DEFAULT_EPS_KM,
    DEFAULT_MIN_SAMPLES,
    DEFAULT_MIN_RISK_SCORE
)

logger = logging.getLogger(__name__)

def haversine_distance(coord1: List[float], coord2: List[float]) -> float:
    """Calculates great-circle distance in km between [lon1, lat1] and [lon2, lat2]."""
    lon1, lat1 = coord1
    lon2, lat2 = coord2
    R = 6371.0  # Earth radius in km

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2.0) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return R * c

class HotspotClusteringEngine:
    """
    Executes density-based spatial clustering on candidate risk parcels and change events.
    Enforces built-up exclusion and generates valid RFC 7946 bounding polygons.
    """

    def __init__(
        self,
        eps_km: float = DEFAULT_EPS_KM,
        min_samples: int = DEFAULT_MIN_SAMPLES,
        min_risk_score: float = DEFAULT_MIN_RISK_SCORE
    ):
        self.eps_km = eps_km
        self.min_samples = min_samples
        self.min_risk_score = min_risk_score

    def cluster_candidates(
        self,
        candidates: List[Dict[str, Any]],
        eps_km: Optional[float] = None,
        min_samples: Optional[int] = None,
        min_risk_score: Optional[float] = None,
        exclude_established_builtup: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Filters candidates, computes distance matrix, runs DBSCAN, and synthesizes hotspot polygons.
        """
        eps = eps_km or self.eps_km
        samples = min_samples or self.min_samples
        risk_thresh = min_risk_score if min_risk_score is not None else self.min_risk_score

        # 1. Filter candidates according to scientific invariants
        filtered = []
        for c in candidates:
            # Invariant: Established built-up core is NOT an emerging transformation hotspot
            if exclude_established_builtup:
                current_cls = c.get("current_class", "")
                if current_cls == "Built-up" and c.get("risk_score", 0.0) <= 0.20:
                    continue

            # Must satisfy minimum risk threshold
            score = c.get("risk_score", 0.0)
            if score < risk_thresh:
                continue

            filtered.append(c)

        if not filtered:
            return []

        # If only 1 candidate passes, return it as a single-point buffered cluster
        if len(filtered) < samples:
            # We can still synthesize individual or merged local hotspots
            return self._build_isolated_hotspots(filtered)

        # 2. Pairwise Haversine distance matrix
        n = len(filtered)
        dist_matrix = np.zeros((n, n), dtype=np.float64)
        for i in range(n):
            for j in range(i + 1, n):
                d = haversine_distance(filtered[i]["coordinates"], filtered[j]["coordinates"])
                dist_matrix[i, j] = d
                dist_matrix[j, i] = d

        # 3. Execute DBSCAN
        db = DBSCAN(eps=eps, min_samples=samples, metric="precomputed")
        labels = db.fit_predict(dist_matrix)

        hotspots = []
        unique_labels = set(labels)
        cluster_idx = 1

        for label in unique_labels:
            if label == -1:
                # Noise points: treat high-severity isolated units as localized monitored hotspots
                noise_indices = [i for i, l in enumerate(labels) if l == -1]
                for idx in noise_indices:
                    item = filtered[idx]
                    if item.get("risk_score", 0.0) >= 0.70:
                        h = self._build_single_hotspot([item], f"HOT-BLR-{cluster_idx:03d}")
                        hotspots.append(h)
                        cluster_idx += 1
                continue

            cluster_members = [filtered[i] for i, l in enumerate(labels) if l == label]
            hotspot = self._build_cluster_hotspot(cluster_members, f"HOT-BLR-{cluster_idx:03d}")
            hotspots.append(hotspot)
            cluster_idx += 1

        # Sort hotspots by avg risk score descending
        hotspots.sort(key=lambda x: x["avg_risk_score"], reverse=True)
        return hotspots

    def _build_cluster_hotspot(
        self,
        members: List[Dict[str, Any]],
        code: str
    ) -> Dict[str, Any]:
        """Synthesizes a multi-point cluster into a convex hull polygon hotspot."""
        points = [Point(m["coordinates"][0], m["coordinates"][1]) for m in members]
        multi_pt = MultiPoint(points)

        # Buffer convex hull in degrees (~0.015 deg ~ 1.6 km)
        hull = multi_pt.convex_hull
        if hull.geom_type == "Point":
            poly = hull.buffer(0.02)
        elif hull.geom_type == "LineString":
            poly = hull.buffer(0.018)
        else:
            poly = hull.buffer(0.015)

        # Simplify to ensure clean GeoJSON polygon
        poly = poly.simplify(0.001)

        avg_risk = round(float(np.mean([m.get("risk_score", 0.5) for m in members])), 4)
        
        # Determine dominant transition path
        transitions = [m.get("dominant_transition") or f"{m.get('current_class', 'Cropland')} -> Built-up" for m in members]
        dominant_trans = max(set(transitions), key=transitions.count)

        # Name synthesis
        zone_names = list(set(m.get("zone", "") for m in members if m.get("zone")))
        zone_label = " & ".join(zone_names[:2]) if zone_names else "Peripheral Frontier"
        name = f"{zone_label} Transformation Corridor"

        # Tier level
        if avg_risk >= 0.70 or len(members) >= 3:
            level = "HIGH"
        elif avg_risk >= 0.45:
            level = "MEDIUM"
        else:
            level = "LOW"

        # Geodesic area calculation
        # Approximate: degrees squared to square meters at lat ~ 13 deg N
        center_lat = float(np.mean([m["coordinates"][1] for m in members]))
        m_per_deg_lat = 110900.0
        m_per_deg_lon = 111320.0 * math.cos(math.radians(center_lat))
        area_sqm = round(poly.area * m_per_deg_lat * m_per_deg_lon, 2)
        area_ha = round(area_sqm / 10000.0, 2)

        return {
            "id": int(code.split("-")[-1]),
            "hotspot_code": code,
            "name": name,
            "hotspot_level": level,
            "tier_metadata": HOTSPOT_TIERS[level],
            "avg_risk_score": avg_risk,
            "area_sqm": area_sqm,
            "area_hectares": area_ha,
            "event_count": len(members),
            "dominant_transition": dominant_trans,
            "study_area_id": 2,
            "study_area_name": "Bengaluru Urban",
            "detection_date": datetime.date.today().isoformat(),
            "constituent_units": [
                {
                    "location_id": m.get("location_id") or m.get("id"),
                    "name": m.get("name") or m.get("station_name"),
                    "coordinates": m.get("coordinates"),
                    "current_class": m.get("current_class"),
                    "risk_score": m.get("risk_score")
                }
                for m in members
            ],
            "geometry": mapping(poly)
        }

    def _build_single_hotspot(
        self,
        members: List[Dict[str, Any]],
        code: str
    ) -> Dict[str, Any]:
        """Synthesizes an isolated high-risk parcel into a localized buffered polygon."""
        m = members[0]
        pt = Point(m["coordinates"][0], m["coordinates"][1])
        poly = pt.buffer(0.015)

        avg_risk = round(float(m.get("risk_score", 0.5)), 4)
        level = "HIGH" if avg_risk >= 0.70 else ("MEDIUM" if avg_risk >= 0.45 else "LOW")
        dominant_trans = m.get("dominant_transition") or f"{m.get('current_class', 'Cropland')} -> Built-up"

        center_lat = m["coordinates"][1]
        m_per_deg_lat = 110900.0
        m_per_deg_lon = 111320.0 * math.cos(math.radians(center_lat))
        area_sqm = round(poly.area * m_per_deg_lat * m_per_deg_lon, 2)
        area_ha = round(area_sqm / 10000.0, 2)

        return {
            "id": int(code.split("-")[-1]),
            "hotspot_code": code,
            "name": f"{m.get('name', 'Localized')} Priority Frontier",
            "hotspot_level": level,
            "tier_metadata": HOTSPOT_TIERS[level],
            "avg_risk_score": avg_risk,
            "area_sqm": area_sqm,
            "area_hectares": area_ha,
            "event_count": 1,
            "dominant_transition": dominant_trans,
            "study_area_id": 2,
            "study_area_name": "Bengaluru Urban",
            "detection_date": datetime.date.today().isoformat(),
            "constituent_units": [
                {
                    "location_id": m.get("location_id") or m.get("id"),
                    "name": m.get("name") or m.get("station_name"),
                    "coordinates": m.get("coordinates"),
                    "current_class": m.get("current_class"),
                    "risk_score": m.get("risk_score")
                }
            ],
            "geometry": mapping(poly)
        }

    def _build_isolated_hotspots(self, filtered: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Fallback when total candidate count is below min_samples."""
        return [
            self._build_single_hotspot([f], f"HOT-BLR-{i+1:03d}")
            for i, f in enumerate(filtered)
        ]
