import logging
from typing import Dict, Any, Optional
from app.services.transitions.transition_engine import TransitionAnalysisEngine
from app.schemas.transitions import (
    TransitionMatrixResponse,
    TransitionStatisticsResponse,
    NetFluxResponse,
    TransitionComputeRequest
)

logger = logging.getLogger(__name__)

class TransitionService:
    """
    Module 10 — Land Transformation Transition Service.
    Coordinates transition probability matrix synthesis, net flux decomposition,
    and multi-temporal conversion statistics for study areas.
    """
    _instance = None

    def __new__(cls):
        if not cls._instance:
            cls._instance = super(TransitionService, cls).__new__(cls)
            cls._instance.engine = TransitionAnalysisEngine()
        return cls._instance

    def get_matrix(
        self,
        study_area_id: int = 2,
        study_area_name: str = "Bengaluru Urban",
        period_start: str = "2022-04-15",
        period_end: str = "2026-11-20"
    ) -> TransitionMatrixResponse:
        return self.engine.compute_matrix(
            study_area_id=study_area_id,
            study_area_name=study_area_name,
            period_start=period_start,
            period_end=period_end
        )

    def get_net_flux(
        self,
        study_area_name: str = "Bengaluru Urban",
        period_start: str = "2022-04-15",
        period_end: str = "2026-11-20"
    ) -> NetFluxResponse:
        return self.engine.compute_net_flux(
            study_area_name=study_area_name,
            period_start=period_start,
            period_end=period_end
        )

    def get_statistics(
        self,
        study_area_id: int = 2,
        study_area_name: str = "Bengaluru Urban",
        period_start: str = "2022-04-15",
        period_end: str = "2026-11-20"
    ) -> TransitionStatisticsResponse:
        return self.engine.compute_statistics(
            study_area_id=study_area_id,
            study_area_name=study_area_name,
            period_start=period_start,
            period_end=period_end
        )

    def compute_custom(self, request: TransitionComputeRequest) -> TransitionStatisticsResponse:
        return self.engine.compute_statistics(
            study_area_id=request.study_area_id or 2,
            study_area_name=request.study_area_name or "Bengaluru Urban",
            period_start=request.period_start or "2022-04-15",
            period_end=request.period_end or "2026-11-20"
        )
