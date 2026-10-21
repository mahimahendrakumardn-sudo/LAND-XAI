import logging
from typing import Dict, Any, List
from fastapi import APIRouter, HTTPException, Query

from app.schemas.datacube import (
    DataCubeSummaryResponse,
    LocationTimeSeriesResponse,
    SpatialUnitSchema
)
from app.services.datacube.datacube_engine import MultiTemporalDataCubeEngine

logger = logging.getLogger(__name__)
router = APIRouter()

datacube_engine = MultiTemporalDataCubeEngine()

@router.get("/summary", response_model=DataCubeSummaryResponse)
def get_default_cube_summary(cube_id: str = "CUBE-BLR-2022-2026"):
    """
    Returns summary metrics, spatial unit count, and temporal bounds of the data cube.
    """
    cube = datacube_engine.get_cube(cube_id)
    if not cube:
        raise HTTPException(status_code=404, detail=f"Cube {cube_id} not found")
    
    return {
        "cube_id": cube["cube_id"],
        "title": cube["title"],
        "study_area_id": cube["study_area_id"],
        "study_area_name": cube["study_area_name"],
        "bbox": cube["bbox"],
        "temporal_range": cube["temporal_range"],
        "total_spatial_units": cube["total_spatial_units"],
        "total_observations": cube["total_observations"],
        "created_at": cube["created_at"]
    }

@router.get("/units", response_model=List[SpatialUnitSchema])
def get_all_spatial_units(cube_id: str = "CUBE-BLR-2022-2026"):
    """
    Retrieves all spatial units within the data cube with their full temporal history (2022-2026).
    """
    cube = datacube_engine.get_cube(cube_id)
    if not cube:
        raise HTTPException(status_code=404, detail=f"Cube {cube_id} not found")
    return cube["spatial_units"]

@router.get("/unit/{location_id}", response_model=SpatialUnitSchema)
def get_single_spatial_unit(location_id: str, cube_id: str = "CUBE-BLR-2022-2026"):
    """
    Retrieves the temporal history of a specific spatial unit by its unique location ID.
    """
    unit = datacube_engine.get_spatial_unit(cube_id, location_id)
    if not unit:
        raise HTTPException(status_code=404, detail=f"Location {location_id} not found in {cube_id}")
    return unit

@router.get("/timeseries/{location_id}", response_model=LocationTimeSeriesResponse)
def query_location_timeseries(location_id: str, cube_id: str = "CUBE-BLR-2022-2026"):
    """
    Extracts high-resolution multi-temporal spectral and classification timeseries
    (NDVI, NDBI, LULC probabilities) for charting and change detection.
    """
    series_data = datacube_engine.query_timeseries(cube_id, location_id)
    if "error" in series_data:
        raise HTTPException(status_code=404, detail=series_data["error"])
    return series_data

@router.get("/slice/{year}")
def get_cube_temporal_slice(year: int, cube_id: str = "CUBE-BLR-2022-2026"):
    """
    Returns a spatial snapshot of all spatial units for a specific year (e.g. 2022, 2024, 2026).
    """
    if year < 2020 or year > 2030:
        raise HTTPException(status_code=400, detail="Year must be between 2020 and 2030")
    return datacube_engine.get_temporal_slice(cube_id, year)
