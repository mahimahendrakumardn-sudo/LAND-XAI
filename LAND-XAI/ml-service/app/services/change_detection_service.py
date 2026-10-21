import logging
from typing import Dict, Any, List, Optional
from app.services.change.change_engine import ChangeEngine

logger = logging.getLogger(__name__)

class ChangeDetectionService:
    """
    Module 5 — Temporal Change Detection Service.
    Wraps ChangeEngine to provide multi-temporal trajectory analysis,
    5 change type categorizations, spectral trends, and pairwise bi-temporal differentials.
    """
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(ChangeDetectionService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return
        logger.info("Initializing ChangeDetectionService singleton...")
        self.engine = ChangeEngine()
        self._initialized = True

    def get_change_types(self) -> List[Dict[str, Any]]:
        return self.engine.get_change_types()

    def get_persistence_levels(self) -> List[Dict[str, Any]]:
        return self.engine.get_persistence_levels()

    def get_unit_trajectory(self, location_id: str, cube_id: str = "CUBE-BLR-2022-2026") -> Optional[Dict[str, Any]]:
        return self.engine.analyze_unit(location_id=location_id, cube_id=cube_id)

    def get_all_trajectories(self, cube_id: str = "CUBE-BLR-2022-2026") -> List[Dict[str, Any]]:
        return self.engine.analyze_all_units(cube_id=cube_id)

    def detect_custom(
        self,
        location_id: str,
        observations: List[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        return self.engine.detect_custom_trajectory(location_id, observations, metadata)

    def detect_pairwise(self, obs1: Dict[str, Any], obs2: Dict[str, Any]) -> Dict[str, Any]:
        return self.engine.analyze_pairwise_change(obs1, obs2)

    def get_summary(self, cube_id: str = "CUBE-BLR-2022-2026") -> Dict[str, Any]:
        return self.engine.get_change_summary(cube_id=cube_id)
