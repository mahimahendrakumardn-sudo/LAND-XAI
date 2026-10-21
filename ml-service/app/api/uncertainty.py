import logging
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query

from app.schemas.uncertainty import (
    UncertaintyWeights,
    UncertaintyEvaluateRequest,
    UncertaintyEvaluationResponse,
    UnitUncertaintyResponse,
    UncertaintySummaryResponse
)
from app.services.uncertainty_service import UncertaintyService

logger = logging.getLogger(__name__)
router = APIRouter()

uncertainty_service = UncertaintyService()

@router.get("/weights", response_model=UncertaintyWeights)
def get_uncertainty_weights():
    """Returns the calibrated factor weights for composite uncertainty calculation."""
    return uncertainty_service.get_weights()

@router.get("/summary", response_model=UncertaintySummaryResponse)
def get_uncertainty_summary():
    """Returns aggregated uncertainty metrics across all spatial pilot stations."""
    return uncertainty_service.get_summary()

@router.get("/unit/{location_id}", response_model=UnitUncertaintyResponse)
def get_unit_uncertainty(location_id: str):
    """Calculates comprehensive 5-factor uncertainty breakdown for a specific spatial station."""
    try:
        return uncertainty_service.get_unit_uncertainty_raw(location_id)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        logger.error(f"Error calculating uncertainty for {location_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/evaluate", response_model=UncertaintyEvaluationResponse)
def evaluate_uncertainty(request: UncertaintyEvaluateRequest):
    """
    Evaluates 5-factor composite uncertainty for arbitrary spectral features,
    hypothetical class distributions, or custom factor weightings.
    """
    try:
        return uncertainty_service.evaluate_custom(request)
    except Exception as e:
        logger.error(f"Error evaluating custom uncertainty: {e}")
        raise HTTPException(status_code=500, detail=str(e))
