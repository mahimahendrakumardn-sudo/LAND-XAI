"""
Phase 15: Self-Updating Pipeline REST API Router.
Provides endpoints for observation ingestion, automated cascade execution,
job tracking, provenance lineage DAG, and versioning registry.
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.pipeline import (
    ObservationIngestRequest,
    CascadeExecutionSummary,
    LineageDAG,
    VersioningRegistry
)
from app.services.pipeline.self_updating_engine import SelfUpdatingPipelineEngine

logger = logging.getLogger(__name__)
router = APIRouter()

engine = SelfUpdatingPipelineEngine()


@router.post("/ingest", response_model=CascadeExecutionSummary)
def ingest_observation(request: ObservationIngestRequest):
    """
    Ingests a new satellite observation and triggers the automated 7-stage cascade:
    Preprocessing -> Data Cube Extension -> LULC Classification ->
    Persistence Verification -> Event/Memory Sync -> Risk & Hotspot Recalculation ->
    Early Warning & SMS Dispatch.
    """
    try:
        result = engine.ingest_observation_and_cascade(request)
        return result
    except Exception as e:
        logger.error(f"Error during self-updating ingestion cascade: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jobs", response_model=List[CascadeExecutionSummary])
def get_jobs():
    """
    Retrieves execution history of all self-updating cascade jobs.
    """
    return engine.get_jobs()


@router.get("/jobs/{job_id}", response_model=CascadeExecutionSummary)
def get_job(job_id: str):
    """
    Retrieves detailed execution trace and stage breakdown for a specific job ID.
    """
    job = engine.get_job_by_id(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cascade job {job_id} not found."
        )
    return job


@router.get("/lineage", response_model=LineageDAG)
def get_lineage(study_area: str = Query("Bengaluru Urban", description="Target study area name")):
    """
    Returns the complete audited data provenance lineage DAG (nodes and edges)
    showing connections between satellite observations, data cubes, models, events, and early warnings.
    """
    return engine.get_lineage_dag(study_area=study_area)


@router.get("/versioning", response_model=VersioningRegistry)
def get_versioning():
    """
    Returns active versions for Data Cube, LULC models, Risk models,
    and cumulative observation catalog statistics.
    """
    return engine.get_versioning_registry()


@router.post("/trigger-recalculation", response_model=CascadeExecutionSummary)
def trigger_recalculation(study_area_name: str = "Bengaluru Urban"):
    """
    Forces an immediate full-network synchronization and cascade recalculation across
    all multi-temporal data cubes, transition matrices, risk models, and early warning rules.
    """
    req = ObservationIngestRequest(
        source="sentinel2",
        scene_id=f"SYNTH_REFRESH_{int(engine._next_job_seq)}",
        acquisition_date="2026-12-01",
        cloud_cover_pct=5.0,
        study_area_name=study_area_name,
        trigger_cascade=True
    )
    return engine.ingest_observation_and_cascade(req)


@router.post("/auto-update-karnataka")
def trigger_karnataka_auto_update(
    study_area: Optional[str] = Query(None, description="Target district or None for statewide cycle")
):
    """
    Triggers immediate automated Sentinel-2 change detection, spatial density clustering,
    and automatic registration of new Hotspots and Change Events across Karnataka.
    """
    try:
        from app.services.pipeline.karnataka_auto_updater import karnataka_auto_updater
        return karnataka_auto_updater.run_statewide_auto_update(study_area=study_area)
    except Exception as e:
        logger.error(f"Error in Karnataka auto-update: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/auto-update-status")
def get_karnataka_auto_update_status():
    """
    Returns real-time status of the automated Karnataka hotspot & change background detector.
    """
    try:
        from app.services.pipeline.karnataka_auto_updater import karnataka_auto_updater
        return karnataka_auto_updater.get_status()
    except Exception as e:
        logger.error(f"Error getting auto-updater status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/auto-update-toggle")
def toggle_karnataka_auto_update(
    enabled: bool = Query(True, description="Enable or disable periodic background scans"),
    interval_seconds: Optional[int] = Query(None, description="Scan cycle in seconds (min 30s)")
):
    """
    Enables/disables the automated periodic background scanner for Karnataka.
    """
    try:
        from app.services.pipeline.karnataka_auto_updater import karnataka_auto_updater
        return karnataka_auto_updater.toggle_auto_update(enabled=enabled, interval_seconds=interval_seconds)
    except Exception as e:
        logger.error(f"Error toggling auto-updater: {e}")
        raise HTTPException(status_code=500, detail=str(e))
