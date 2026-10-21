import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query

from app.schemas.lulc import (
    ClassifyRequest,
    ClassifyPointRequest,
    ClassifySpatialUnitRequest,
    ClassifySceneRequest,
    SetActiveModelRequest,
    LulcClass,
    ClassificationResult,
    SceneClassificationResult
)
from app.services.lulc_service import LulcService

logger = logging.getLogger(__name__)
router = APIRouter()

# Instantiate singleton LulcService
lulc_service = LulcService()

@router.get("/classes", response_model=List[LulcClass])
def get_lulc_classes():
    """Returns the standardized 6-class LULC scheme for LAND-XAI Karnataka."""
    return lulc_service.get_classes()

@router.get("/features")
def get_lulc_features():
    """Returns the 12 Sentinel-2 multi-spectral bands and calculated indices."""
    return lulc_service.get_features()

@router.get("/models")
def get_lulc_models():
    """Returns all available models, their versions, training status, and accuracy metrics."""
    return lulc_service.get_models()

@router.post("/active-model")
def set_active_lulc_model(request: SetActiveModelRequest):
    """Sets the active model used for subsequent LULC classifications."""
    success = lulc_service.set_active_model(request.model_name)
    if not success:
        raise HTTPException(
            status_code=400,
            detail=f"Model '{request.model_name}' not found. Available models: random_forest, xgboost, prithvi_eo"
        )
    return {
        "status": "success",
        "message": f"Active model set to '{request.model_name}'",
        "active_model": request.model_name
    }

@router.post("/classify", response_model=ClassificationResult)
def classify_lulc(request: ClassifyRequest):
    """
    Unified LULC classification endpoint.
    Accepts either raw 12-feature vector or spatial unit spectral values.
    Returns predicted class, confidence, Shannon entropy uncertainty, and full 6-class probabilities.
    """
    try:
        if request.features and len(request.features) == 12:
            res = lulc_service.classify_point(request.features, model_name=request.model_name)
            if request.location_id:
                res["location_id"] = request.location_id
            if request.coordinates:
                res["coordinates"] = request.coordinates
            return res
        elif request.spectral_values:
            loc_id = request.location_id or request.observation_id or "STN-UNKNOWN"
            return lulc_service.classify_spatial_unit(
                location_id=loc_id,
                spectral_values=request.spectral_values,
                coordinates=request.coordinates,
                model_name=request.model_name
            )
        elif request.observation_id or request.location_id:
            # Default representative spatial station if only ID given
            mock_spectrals = {
                "blue": 0.14, "green": 0.16, "red": 0.19, "nir": 0.22,
                "swir1": 0.30, "swir2": 0.26, "ndvi": 0.07, "ndwi": -0.15,
                "ndbi": 0.15, "bsi": 0.08, "evi": 0.10, "mndwi": -0.30
            }
            return lulc_service.classify_spatial_unit(
                location_id=request.observation_id or request.location_id,
                spectral_values=mock_spectrals,
                coordinates=request.coordinates,
                model_name=request.model_name
            )
        else:
            raise HTTPException(
                status_code=400,
                detail="Must provide either 'features' (12 floats) or 'spectral_values' (dict of bands/indices)."
            )
    except Exception as e:
        logger.error(f"Classification error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/classify/point", response_model=ClassificationResult)
def classify_point(request: ClassifyPointRequest):
    """Classifies a specific 12-feature multi-spectral vector."""
    if len(request.features) != 12:
        raise HTTPException(
            status_code=400,
            detail=f"Expected 12 feature values, received {len(request.features)}"
        )
    return lulc_service.classify_point(request.features, model_name=request.model_name)

@router.post("/classify/unit", response_model=ClassificationResult)
def classify_spatial_unit(request: ClassifySpatialUnitRequest):
    """Classifies a named spatial unit (station/parcel)."""
    return lulc_service.classify_spatial_unit(
        location_id=request.location_id,
        spectral_values=request.spectral_values,
        coordinates=request.coordinates,
        model_name=request.model_name
    )

@router.post("/classify/scene", response_model=SceneClassificationResult)
def classify_scene(request: ClassifySceneRequest):
    """
    Performs 2D multi-spectral raster grid inference across a satellite scene footprint.
    Computes class percentages, pixel counts, and mean classification confidence.
    """
    return lulc_service.classify_scene(
        scene_id=request.scene_id,
        grid_size=request.grid_size or 20,
        model_name=request.model_name
    )

@router.get("/benchmark-metrics")
def get_benchmark_metrics():
    """Returns multi-model validation and benchmark results over Karnataka Sentinel-2 data."""
    return lulc_service.get_benchmark_metrics()
