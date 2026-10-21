import logging
from typing import Dict, Any, List, Optional
from app.services.events.event_store import EventStore
from app.services.events.event_generator import build_event_from_verification
from app.services.verification_service import VerificationService

logger = logging.getLogger(__name__)

class EventService:
    """
    Module 7 — Land Transformation Event Service.
    Coordinates event registration, automatic generation from verified persistent changes,
    query filtering, and GIS data exports (CSV & GeoJSON).
    """
    _instance = None

    def __new__(cls):
        if not cls._instance:
            cls._instance = super(EventService, cls).__new__(cls)
            cls._instance.store = EventStore()
            cls._instance.verification_service = VerificationService()
        return cls._instance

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
        return self.store.get_events(
            change_type=change_type,
            persistence_level=persistence_level,
            min_severity=min_severity,
            min_confidence=min_confidence,
            search=search,
            limit=limit,
            offset=offset
        )

    def get_event(self, event_code: str) -> Optional[Dict[str, Any]]:
        return self.store.get_by_code(event_code)

    def create_event(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self.store.add_event(payload)

    def generate_events_from_verification(
        self,
        cube_id: str = "CUBE-BLR-2022-2026"
    ) -> List[Dict[str, Any]]:
        """
        Auto-generates official KRL-NNNNNN events from any Phase 6 verified persistent transformations.
        Skips already registered location events to maintain idempotency.
        """
        batch = self.verification_service.verify_all_units(cube_id=cube_id)
        verified_units = [u for u in batch.get("results", []) if u.get("is_verified_persistent")]

        generated = []
        existing_locs = {e.get("location_id") for e in self.store._events}

        for vu in verified_units:
            loc_id = vu.get("location_id")
            if loc_id in existing_locs:
                continue

            event_dict = build_event_from_verification(vu)
            saved = self.store.add_event(event_dict)
            generated.append(saved)
            existing_locs.add(loc_id)
            logger.info(f"Auto-generated Event {saved['event_code']} for verified location {loc_id}")

        return generated

    def get_summary(self) -> Dict[str, Any]:
        return self.store.get_summary()

    def export_csv(self, **filters) -> str:
        return self.store.export_csv(**filters)

    def export_geojson(self, **filters) -> Dict[str, Any]:
        return self.store.export_geojson(**filters)
