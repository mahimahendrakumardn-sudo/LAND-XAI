import logging
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query

from app.schemas.transitions import (
    TransitionMatrixResponse,
    TransitionStatisticsResponse,
    NetFluxResponse,
    TransitionComputeRequest
)
from app.services.transition_service import TransitionService

logger = logging.getLogger(__name__)
router = APIRouter()

transition_service = TransitionService()

@router.get("/matrix", response_model=TransitionMatrixResponse)
def get_transition_matrix(
    study_area_id: int = Query(2, description="Study area numeric ID"),
    study_area_name: str = Query("Bengaluru Urban", description="Study area name"),
    period_start: str = Query("2022-04-15", description="Epoch start date (YYYY-MM-DD)"),
    period_end: str = Query("2026-11-20", description="Epoch end date (YYYY-MM-DD)")
):
    """Computes full 6x6 Markovian transition probability and area matrix."""
    try:
        return transition_service.get_matrix(
            study_area_id=study_area_id,
            study_area_name=study_area_name,
            period_start=period_start,
            period_end=period_end
        )
    except Exception as e:
        logger.error(f"Error computing transition matrix: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/statistics", response_model=TransitionStatisticsResponse)
def get_transition_statistics(
    study_area_id: int = Query(2, description="Study area numeric ID"),
    study_area_name: str = Query("Bengaluru Urban", description="Study area name"),
    period_start: str = Query("2022-04-15", description="Epoch start date (YYYY-MM-DD)"),
    period_end: str = Query("2026-11-20", description="Epoch end date (YYYY-MM-DD)")
):
    """Returns top ranked land transitions, annualized change rates, and net class flux."""
    try:
        return transition_service.get_statistics(
            study_area_id=study_area_id,
            study_area_name=study_area_name,
            period_start=period_start,
            period_end=period_end
        )
    except Exception as e:
        logger.error(f"Error fetching transition statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/net-change", response_model=NetFluxResponse)
def get_net_flux(
    study_area_name: str = Query("Bengaluru Urban", description="Study area name"),
    period_start: str = Query("2022-04-15", description="Epoch start date (YYYY-MM-DD)"),
    period_end: str = Query("2026-11-20", description="Epoch end date (YYYY-MM-DD)")
):
    """Computes gross gain, gross loss, net change, and swap dynamics per LULC class."""
    try:
        return transition_service.get_net_flux(
            study_area_name=study_area_name,
            period_start=period_start,
            period_end=period_end
        )
    except Exception as e:
        logger.error(f"Error computing net flux: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/compute", response_model=TransitionStatisticsResponse)
def compute_custom_transitions(request: TransitionComputeRequest):
    """Computes custom spatial transition analysis for user-specified time periods."""
    try:
        return transition_service.compute_custom(request)
    except Exception as e:
        logger.error(f"Error computing custom transitions: {e}")
        raise HTTPException(status_code=500, detail=str(e))
