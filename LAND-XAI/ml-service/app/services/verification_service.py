import logging
from typing import Dict, Any, List, Optional
from app.services.verification.verification_engine import VerificationEngine

logger = logging.getLogger(__name__)

class VerificationService:
    """
    Module 6 — Persistent Change Verification Service.
    Wraps VerificationEngine to provide 5-stage scientific qualification of land transformations.
    """
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(VerificationService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return
        logger.info("Initializing VerificationService singleton...")
        self.engine = VerificationEngine()
        self._initialized = True

    def get_criteria(self) -> Dict[str, Any]:
        return self.engine.get_criteria()

    def verify_unit(self, location_id: str, cube_id: str = "CUBE-BLR-2022-2026") -> Optional[Dict[str, Any]]:
        return self.engine.verify_unit(location_id=location_id, cube_id=cube_id)

    def verify_all_units(self, cube_id: str = "CUBE-BLR-2022-2026") -> Dict[str, Any]:
        return self.engine.verify_all_units(cube_id=cube_id)

    def verify_custom(
        self,
        location_id: str,
        observations: List[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]] = None,
        neighbor_pool: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        return self.engine.verify_trajectory(
            location_id=location_id,
            observations=observations,
            metadata=metadata,
            neighbor_pool=neighbor_pool
        )
