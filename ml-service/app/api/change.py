import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query

from app.schemas.change import (
    ChangeType,
    PersistenceLevel,
    TemporalTrajectory,
    CustomChangeDetectionRequest,
    PairwiseChangeRequest,
    PairwiseChangeResponse,
    ChangeSummaryResponse
)
from app.services.change_detection_service import ChangeDetectionService

logger = logging.getLogger(__name__)
router = APIRouter()

# Instantiate singleton ChangeDetectionService
change_service = ChangeDetectionService()

@router.get("/types", response_model=List[ChangeType])
def get_change_types():
    """Returns definitions and detection criteria for the 5 canonical change types."""
    return change_service.get_change_types()

@router.get("/persistence-levels", response_model=List[PersistenceLevel])
def get_persistence_levels():
    """Returns definitions and classification thresholds for the 5 persistence levels."""
    return change_service.get_persistence_levels()

@router.get("/trajectories", response_model=List[TemporalTrajectory])
def get_all_trajectories(
    cube_id: str = Query("CUBE-BLR-2022-2026", description="Data cube identifier")
):
    """Retrieves all multi-temporal trajectories for spatial monitoring units in the data cube."""
    return change_service.get_all_trajectories(cube_id=cube_id)

@router.get("/trajectory/{location_id}", response_model=TemporalTrajectory)
def get_unit_trajectory(
    location_id: str,
    cube_id: str = Query("CUBE-BLR-2022-2026", description="Data cube identifier")
):
    """Retrieves detailed multi-temporal trajectory, state transitions, and spectral trends for a spatial unit."""
    traj = change_service.get_unit_trajectory(location_id=location_id, cube_id=cube_id)
    if not traj:
        raise HTTPException(
            status_code=404,
            detail=f"Spatial unit '{location_id}' not found in data cube '{cube_id}'"
        )
    return traj

@router.post("/detect", response_model=TemporalTrajectory)
def detect_custom_trajectory(request: CustomChangeDetectionRequest):
    """
    Analyzes an arbitrary multi-temporal sequence of observations.
    Computes state transitions, temporal stability, spectral trends, and categorizes into the 5 change types.
    """
    if len(request.observations) < 2:
        raise HTTPException(
            status_code=400,
            detail="At least 2 observations are required to detect temporal change."
        )
    return change_service.detect_custom(
        location_id=request.location_id,
        observations=request.observations,
        metadata=request.metadata
    )

@router.post("/detect/pairwise", response_model=PairwiseChangeResponse)
def detect_pairwise_change(request: PairwiseChangeRequest):
    """
    Performs bi-temporal change analysis between two satellite observation dates.
    Calculates delta NDVI, delta NDBI, delta NDWI, and ecological severity.
    """
    return change_service.detect_pairwise(obs1=request.obs1, obs2=request.obs2)

@router.get("/summary", response_model=ChangeSummaryResponse)
def get_change_summary(
    cube_id: str = Query("CUBE-BLR-2022-2026", description="Data cube identifier")
):
    """Computes comprehensive system-level transformation metrics, breakdown by change type and persistence level."""
    return change_service.get_summary(cube_id=cube_id)
