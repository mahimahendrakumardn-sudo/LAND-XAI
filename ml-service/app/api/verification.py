import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query

from app.schemas.verification import (
    VerificationCriteriaResponse,
    VerificationResult,
    CustomVerificationRequest,
    BatchVerificationResponse
)
from app.services.verification_service import VerificationService

logger = logging.getLogger(__name__)
router = APIRouter()

# Instantiate singleton VerificationService
verification_service = VerificationService()

@router.get("/criteria", response_model=VerificationCriteriaResponse)
def get_verification_criteria():
    """Returns the 5-stage mathematical verification protocol and operational thresholds."""
    return verification_service.get_criteria()

@router.get("/units", response_model=BatchVerificationResponse)
def verify_all_units(
    cube_id: str = Query("CUBE-BLR-2022-2026", description="Data cube identifier")
):
    """Runs rigorous 5-stage persistence verification across all spatial units in the data cube."""
    res = verification_service.verify_all_units(cube_id=cube_id)
    if "error" in res:
        raise HTTPException(status_code=404, detail=res["error"])
    return res

@router.get("/unit/{location_id}", response_model=VerificationResult)
def verify_single_unit(
    location_id: str,
    cube_id: str = Query("CUBE-BLR-2022-2026", description="Data cube identifier")
):
    """Evaluates multi-criteria persistence verification for a specific spatial unit."""
    res = verification_service.verify_unit(location_id=location_id, cube_id=cube_id)
    if not res:
        raise HTTPException(
            status_code=404,
            detail=f"Spatial unit '{location_id}' not found in data cube '{cube_id}'"
        )
    return res

@router.post("/verify", response_model=VerificationResult)
def verify_custom_trajectory(request: CustomVerificationRequest):
    """
    Executes 5-stage persistence verification on a custom multi-temporal observation sequence.
    Computes P_persist score, posterior probability stability, spectral corroboration, and spatial support.
    """
    return verification_service.verify_custom(
        location_id=request.location_id,
        observations=request.observations,
        metadata=request.metadata,
        neighbor_pool=request.neighbor_pool
    )

@router.get("/summary")
def get_verification_summary(
    cube_id: str = Query("CUBE-BLR-2022-2026", description="Data cube identifier")
):
    """Returns aggregated summary metrics of verified persistent transformations."""
    batch = verification_service.verify_all_units(cube_id=cube_id)
    if "error" in batch:
        raise HTTPException(status_code=404, detail=batch["error"])
    return {
        "cube_id": batch["cube_id"],
        "total_units_evaluated": batch["total_units_evaluated"],
        "verified_persistent_count": batch["verified_persistent_count"],
        "seasonal_count": batch["seasonal_count"],
        "temporary_count": batch["temporary_count"],
        "uncertain_count": batch["uncertain_count"],
        "stable_count": batch["stable_count"],
        "verification_rate_pct": batch["verification_rate_pct"]
    }
