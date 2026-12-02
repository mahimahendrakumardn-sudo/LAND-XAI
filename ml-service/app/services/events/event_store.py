import io
import csv
import json
import logging
import datetime
from typing import Dict, Any, List, Optional
from app.services.events.event_generator import build_event_from_verification, code_generator

logger = logging.getLogger(__name__)

class EventStore:
    """
    Central repository for Land Transformation Events.
    Maintains registered events, supports multi-attribute filtering,
    and produces standard CSV and GeoJSON exports.
    """
    _instance = None

    def __new__(cls):
        if not cls._instance:
            cls._instance = super(EventStore, cls).__new__(cls)
            cls._instance._events = []
            cls._instance._id_counter = 1
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return
        self._seed_default_events()
        self._initialized = True

    def _seed_default_events(self):
        """Seeds benchmark transformation events for Bengaluru Urban pilot stations."""
        events_seed = [
            {
                "location_id": "BLR-WHI-002",
                "location_name": "Whitefield / ITPL Outskirts",
                "coordinates": [77.7499, 12.9698],
                "initial_state": "Bare/Sparse land",
                "verified_state": "Built-up",
                "mean_posterior_probability": 0.84,
                "persistence_score": 0.7134,
                "consecutive_observations": 4,
                "spectral_evidence": {"corroborated": True, "delta_ndbi": 0.32, "delta_ndvi": -0.22},
                "neighbor_agreement": {"spatial_consistency_score": 1.0, "regional_context": "strong_regional_clustering"},
                "first_transition_date": "2024-04-15",
                "confirmation_date": "2026-11-20",
                "evidence_summary": "Permanent conversion into IT campus structures and paved logistics infrastructure."
            },
            {
                "location_id": "BLR-SAR-003",
                "location_name": "Sarjapur / Dommasandra Transition Zone",
                "coordinates": [77.7801, 12.8622],
                "initial_state": "Cropland",
                "verified_state": "Built-up",
                "mean_posterior_probability": 0.86,
                "persistence_score": 0.7450,
                "consecutive_observations": 4,
                "spectral_evidence": {"corroborated": True, "delta_ndbi": 0.28, "delta_ndvi": -0.35},
                "neighbor_agreement": {"spatial_consistency_score": 0.85, "regional_context": "heterogeneous_periurban_mosaic"},
                "first_transition_date": "2023-11-20",
                "confirmation_date": "2026-04-15",
                "evidence_summary": "Farmland conversion into high-density residential layouts and arterial connectors."
            },
            {
                "location_id": "BLR-DEV-001",
                "location_name": "Devanahalli / Airport Expansion Corridor",
                "coordinates": [77.7126, 13.2483],
                "initial_state": "Bare/Sparse land",
                "verified_state": "Built-up",
                "mean_posterior_probability": 0.82,
                "persistence_score": 0.6820,
                "consecutive_observations": 3,
                "spectral_evidence": {"corroborated": True, "delta_ndbi": 0.24, "delta_ndvi": -0.15},
                "neighbor_agreement": {"spatial_consistency_score": 0.75, "regional_context": "periurban_infrastructure_growth"},
                "first_transition_date": "2024-11-20",
                "confirmation_date": "2026-11-20",
                "evidence_summary": "Airport logistics park expansion over cleared peri-urban scrub."
            },
            {
                "location_id": "BLR-BEL-007",
                "location_name": "Bellandur-Varthur Wetland Buffer",
                "coordinates": [77.6741, 12.9362],
                "initial_state": "Water",
                "verified_state": "Built-up",
                "mean_posterior_probability": 0.89,
                "persistence_score": 0.8120,
                "consecutive_observations": 4,
                "spectral_evidence": {"corroborated": True, "delta_ndwi": -0.42, "delta_ndbi": 0.35},
                "neighbor_agreement": {"spatial_consistency_score": 0.80, "regional_context": "wetland_buffer_encroachment"},
                "first_transition_date": "2023-04-15",
                "confirmation_date": "2025-11-20",
                "evidence_summary": "Encroached wetland margin filled with construction debris and converted to parking surfaces."
            }
        ]

        for s in events_seed:
            ev = build_event_from_verification(s)
            ev["id"] = self._id_counter
            self._id_counter += 1
            self._events.append(ev)

        logger.info(f"Initialized EventStore with {len(self._events)} baseline transformation events.")

    def add_event(self, event_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Registers a new transformation event."""
        if "id" not in event_dict:
            event_dict["id"] = self._id_counter
            self._id_counter += 1
        if "event_code" not in event_dict:
            event_dict["event_code"] = code_generator.next_code()

        event_dict.setdefault("study_area_id", 2)
        event_dict.setdefault("study_area_name", "Bengaluru Urban")
        if "coordinates" in event_dict and "geometry" not in event_dict:
            event_dict["geometry"] = {"type": "Point", "coordinates": event_dict["coordinates"]}
        elif "geometry" in event_dict and "coordinates" not in event_dict:
            event_dict["coordinates"] = event_dict["geometry"].get("coordinates", [77.5946, 12.9716])

        sqm = float(event_dict.get("area_affected_sqm", 250000.0))
        event_dict["area_affected_sqm"] = sqm
        event_dict.setdefault("area_affected_hectares", round(sqm / 10000.0, 2))

        now_iso = datetime.datetime.utcnow().isoformat() + "Z"
        event_dict.setdefault("created_at", now_iso)
        event_dict.setdefault("updated_at", now_iso)

        self._events.insert(0, event_dict)

        try:
            from app.services.db_storage_service import DatabaseStorageService
            DatabaseStorageService().upsert_krl_event(
                event_code=event_dict["event_code"],
                previous_class=event_dict.get("previous_class", "Unknown"),
                current_class=event_dict.get("current_class") or event_dict.get("verified_state", "Built-up"),
                persistence_score=float(event_dict.get("persistence_score", 0.85)),
                severity=float(event_dict.get("severity", 0.80)),
                confidence=float(event_dict.get("confidence") or event_dict.get("mean_posterior_probability", 0.85)),
                area_hectares=float(event_dict.get("area_affected_hectares", 25.0)),
                district=event_dict.get("study_area_name") or event_dict.get("location_name", "Bengaluru Urban"),
                verified_at=event_dict.get("created_at")
            )
        except Exception as e:
            logger.debug(f"DB event persistence notice: {e}")

        return event_dict

    def get_events(
        self,
        change_type: Optional[str] = None,
        persistence_level: Optional[str] = None,
        min_severity: Optional[float] = None,
        min_confidence: Optional[float] = None,
        search: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Filters registered transformation events."""
        results = self._events

        if change_type and change_type != "ALL":
            results = [e for e in results if e.get("change_type") == change_type]
        if persistence_level and persistence_level != "ALL":
            results = [e for e in results if e.get("persistence_level") == persistence_level]
        if min_severity is not None:
            results = [e for e in results if float(e.get("severity", 0.0)) >= min_severity]
        if min_confidence is not None:
            results = [e for e in results if float(e.get("confidence", 0.0)) >= min_confidence]
        if search:
            term = search.lower()
            results = [
                e for e in results
                if term in e.get("event_code", "").lower() or
                   term in e.get("location_name", "").lower() or
                   term in e.get("location_id", "").lower() or
                   term in e.get("previous_class", "").lower() or
                   term in e.get("current_class", "").lower()
            ]

        return results[offset: offset + limit]

    def get_by_code(self, event_code: str) -> Optional[Dict[str, Any]]:
        """Finds event by KRL-NNNNNN code or numeric ID."""
        for e in self._events:
            if e.get("event_code") == event_code or str(e.get("id")) == str(event_code):
                return e
        return None

    def get_summary(self) -> Dict[str, Any]:
        """Calculates system-level transformation event statistics."""
        total = len(self._events)
        total_sqm = sum(float(e.get("area_affected_sqm", 0.0)) for e in self._events)
        high_sev = sum(1 for e in self._events if float(e.get("severity", 0.0)) >= 0.70)

        by_type = {}
        by_persist = {}
        for e in self._events:
            ct = e.get("change_type", "persistent")
            pl = e.get("persistence_level", "persistent")
            by_type[ct] = by_type.get(ct, 0) + 1
            by_persist[pl] = by_persist.get(pl, 0) + 1

        return {
            "total_events": total,
            "high_severity_count": high_sev,
            "total_area_affected_sqm": total_sqm,
            "total_area_affected_hectares": round(total_sqm / 10000.0, 2),
            "by_change_type": by_type,
            "by_persistence_level": by_persist,
            "recent_events": self._events[:5]
        }

    def export_csv(self, **filters) -> str:
        """Exports filtered events into standard CSV string."""
        events = self.get_events(limit=1000, **filters)
        output = io.StringIO()
        fieldnames = [
            "event_code", "location_id", "location_name", "previous_class", "current_class",
            "change_type", "persistence_level", "confidence", "severity",
            "area_affected_hectares", "first_detected_date", "confirmed_date"
        ]
        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for ev in events:
            writer.writerow(ev)
        return output.getvalue()

    def export_geojson(self, **filters) -> Dict[str, Any]:
        """Exports filtered events into RFC 7946 GeoJSON FeatureCollection."""
        events = self.get_events(limit=1000, **filters)
        features = []
        for ev in events:
            features.append({
                "type": "Feature",
                "geometry": ev.get("geometry", {"type": "Point", "coordinates": ev.get("coordinates")}),
                "properties": {
                    "event_code": ev.get("event_code"),
                    "location_id": ev.get("location_id"),
                    "location_name": ev.get("location_name"),
                    "transition": f"{ev.get('previous_class')} -> {ev.get('current_class')}",
                    "previous_class": ev.get("previous_class"),
                    "current_class": ev.get("current_class"),
                    "change_type": ev.get("change_type"),
                    "persistence_level": ev.get("persistence_level"),
                    "confidence": ev.get("confidence"),
                    "severity": ev.get("severity"),
                    "area_hectares": ev.get("area_affected_hectares"),
                    "first_detected_date": ev.get("first_detected_date"),
                    "confirmed_date": ev.get("confirmed_date")
                }
            })
        return {
            "type": "FeatureCollection",
            "features": features
        }
