import logging
from typing import Dict, Any, List
from fastapi import APIRouter, HTTPException, Query

from app.schemas.preprocessing import PreprocessRequest, PreprocessResponse
from app.services.preprocessing_service import PreprocessingService

logger = logging.getLogger(__name__)
router = APIRouter()

preprocessing_service = PreprocessingService()

@router.post("/process", response_model=PreprocessResponse)
def process_observation(request: PreprocessRequest):
    """
    Executes full multi-stage preprocessing on a satellite observation:
    1. Quality Filtering (cloud threshold, sensor validity)
    2. Cloud Masking & Shadow Screening (SCL decoding)
    3. Spatial Alignment & Resampling (10m reference grid)
    4. Reflectance Normalization (BOA scale factor)
    5. Spectral Indices Generation (NDVI, NDWI, NDBI, BSI, EVI)
    6. Audit Logging & Clean Observation synthesis
    """
    try:
        result = preprocessing_service.process_observation(
            scene_id=request.scene_id,
            source=request.source,
            acquisition_date=request.acquisition_date,
            cloud_cover_pct=request.cloud_cover_pct,
            metadata=request.metadata,
            clip_bbox=request.clip_bbox
        )
        return result
    except Exception as e:
        logger.error(f"Preprocessing failed for {request.scene_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/{job_id}")
def get_preprocessing_status(job_id: str):
    """Retrieves execution status, logs, and metrics for a specific preprocessing job."""
    job = preprocessing_service.get_job_status(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    return job

@router.get("/jobs")
def list_preprocessing_jobs(limit: int = Query(default=10, ge=1, le=50)):
    """Lists recent preprocessing jobs."""
    return preprocessing_service.list_jobs(limit=limit)

@router.get("/pipeline")
def get_preprocessing_pipeline_stages():
    """Returns the formal stages and description of the preprocessing architecture."""
    return [
        {"stage": 1, "name": "Quality Filtering", "description": "Screening cloud coverage threshold, sensor defect flags, and radiometric metadata."},
        {"stage": 2, "name": "Spatial Alignment", "description": "Harmonizing 10m/20m/60m multi-spectral bands to uniform spatial reference resolution."},
        {"stage": 3, "name": "Cloud Masking & Shadow Screening", "description": "SCL (Scene Classification Layer) pixel filtering and radiometric cloud shadow detection."},
        {"stage": 4, "name": "Reflectance Normalization", "description": "Rescaling Digital Numbers (DN) to BOA surface reflectance [0.0, 1.0]."},
        {"stage": 5, "name": "Spectral Indices Generation", "description": "Computing scientific remote sensing index suite: NDVI, NDWI, NDBI, BSI, EVI."},
        {"stage": 6, "name": "Clean Observation Output", "description": "Emitting validated, calibrated multi-temporal data cube ready observation."}
    ]
