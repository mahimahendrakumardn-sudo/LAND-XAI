from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class ObservationRecordSchema(BaseModel):
    date: str
    year: int
    season: str
    source: str
    cloud_cover_pct: float
    spectral_indices: Dict[str, float]
    lulc: str
    probabilities: Dict[str, float]
    quality: Dict[str, Any]

class SpatialUnitSchema(BaseModel):
    location_id: str
    name: str
    zone: str
    study_area: str
    coordinates: List[float]
    observations: List[ObservationRecordSchema]
    summary: Dict[str, Any]

class DataCubeSummaryResponse(BaseModel):
    cube_id: str
    title: str
    study_area_id: int
    study_area_name: str
    bbox: List[float]
    temporal_range: Dict[str, int]
    total_spatial_units: int
    total_observations: int
    created_at: str

class TimeSeriesPoint(BaseModel):
    date: str
    year: int
    season: str
    ndvi: float
    ndbi: float
    lulc: str
    builtup_prob: float
    cropland_prob: float
    vegetation_prob: float

class LocationTimeSeriesResponse(BaseModel):
    location_id: str
    name: str
    coordinates: List[float]
    summary: Dict[str, Any]
    timeseries: List[TimeSeriesPoint]
