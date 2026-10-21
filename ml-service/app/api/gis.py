import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from app.schemas.gis import (
    GisTimelineResponse,
    GisVectorLayersResponse,
    GisPointInspectRequest,
    GisPointInspectResponse,
    BiTemporalCompareRequest,
    BiTemporalCompareResponse
)
from app.services.gis.advanced_gis_engine import AdvancedGisEngine

logger = logging.getLogger(__name__)
router = APIRouter()

gis_engine = AdvancedGisEngine()

@router.get("/timeline", response_model=GisTimelineResponse)
def get_gis_timeline(study_area: Optional[str] = Query(None, description="Optional study area")):
    """
    Returns temporal epochs, available years (2022-2026), and active layer catalog.
    """
    try:
        return gis_engine.get_timeline(study_area=study_area)
    except Exception as e:
        logger.error(f"Error fetching GIS timeline: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/layers", response_model=GisVectorLayersResponse)
def get_vector_layers(
    epoch_year: int = Query(2026, ge=2022, le=2030, description="Observation year filter"),
    study_area: Optional[str] = Query(None, description="Target district key or 'karnataka' for statewide aggregate"),
    include_events: bool = Query(True, description="Include verified change events"),
    include_hotspots: bool = Query(True, description="Include spatial hotspots"),
    include_risk: bool = Query(True, description="Include risk stations"),
    include_alerts: bool = Query(True, description="Include early warning alerts")
):
    """
    Returns RFC 7946 compliant GeoJSON FeatureCollections for all selected GIS layers.
    Supports filtering by specific Karnataka district (e.g. 'ballari', 'mysuru', 'belagavi')
    or returning statewide aggregations across all 31 districts.
    """
    try:
        return gis_engine.get_vector_layers(
            epoch_year=epoch_year,
            study_area=study_area,
            include_events=include_events,
            include_hotspots=include_hotspots,
            include_risk=include_risk,
            include_alerts=include_alerts
        )
    except Exception as e:
        logger.error(f"Error retrieving vector layers: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Error retrieving vector layers: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/inspect", response_model=GisPointInspectResponse)
def inspect_point(request: GisPointInspectRequest):
    """
    Spatial coordinate inspection: queries multi-temporal profile, spectral curves (NDVI/NDBI/NDWI),
    projected risk, and neighboring transformation events for any point on the map.
    """
    try:
        return gis_engine.inspect_point(
            latitude=request.latitude,
            longitude=request.longitude,
            max_distance_km=request.max_distance_km or 25.0
        )
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        logger.error(f"Point inspection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/bitemporal", response_model=BiTemporalCompareResponse)
def compare_bitemporal(request: BiTemporalCompareRequest):
    """
    Bi-temporal side-by-side analysis between any two observation years (e.g. 2022 baseline vs 2026 current).
    Computes net class flux, canopy loss, and corridor conversion dynamics.
    """
    try:
        return gis_engine.compare_bitemporal(
            year_a=request.year_a,
            year_b=request.year_b,
            study_area=request.study_area or "Bengaluru Urban"
        )
    except Exception as e:
        logger.error(f"Bi-temporal comparison failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
