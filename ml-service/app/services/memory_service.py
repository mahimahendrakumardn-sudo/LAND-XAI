import logging
from typing import Dict, Any, List, Optional, Tuple
from app.services.memory.memory_store import TransformationMemoryStore

logger = logging.getLogger(__name__)

class MemoryService:
    """
    Module 8 — Land Transformation Memory Service.
    Coordinates immutable historical observation tracking,
    chronological memory timelines, topological neighbor tracking, and analytics.
    """
    _instance = None

    def __new__(cls):
        if not cls._instance:
            cls._instance = super(MemoryService, cls).__new__(cls)
            cls._instance.store = TransformationMemoryStore()
        return cls._instance

    def get_unit_timeline(self, location_id: str) -> Optional[Dict[str, Any]]:
        return self.store.get_unit_timeline(location_id)

    def query_memory(
        self,
        location_id: Optional[str] = None,
        lulc_class: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        min_confidence: Optional[float] = None,
        has_event: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[int, List[Dict[str, Any]]]:
        return self.store.query_memory(
            location_id=location_id,
            lulc_class=lulc_class,
            start_date=start_date,
            end_date=end_date,
            min_confidence=min_confidence,
            has_event=has_event,
            limit=limit,
            offset=offset
        )

    def find_neighbors(self, location_id: str, max_radius_km: float = 25.0) -> List[Dict[str, Any]]:
        timeline = self.store.get_unit_timeline(location_id)
        if not timeline:
            return []
        coords = timeline["coordinates"]
        return self.store.find_neighboring_events(coords, max_radius_km=max_radius_km)

    def append_record(self, record_data: Dict[str, Any]) -> Dict[str, Any]:
        return self.store.append_record(record_data)

    def get_stats(self) -> Dict[str, Any]:
        return self.store.get_stats()
