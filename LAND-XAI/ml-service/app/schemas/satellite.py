from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import date

class SatelliteSearchRequest(BaseModel):
    """Request to search for satellite observations."""
    bbox: List[float] = Field(..., description="Bounding box [minx, miny, maxx, maxy] in EPSG:4326")
    start_date: date = Field(..., description="Start date")
    end_date: date = Field(..., description="End date")
    max_cloud_cover: float = Field(20.0, ge=0, le=100, description="Maximum cloud cover percentage")
    sources: Optional[List[str]] = Field(default=["sentinel2"], description="Data sources to search")

    model_config = {"json_schema_extra": {
        "examples": [{
            "bbox": [77.46, 12.73, 77.78, 13.14],
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "max_cloud_cover": 20.0,
            "sources": ["sentinel2"]
        }]
    }}

class ObservationSchema(BaseModel):
    """A single satellite observation."""
    scene_id: str
    source: str
    acquisition_date: Optional[str] = None
    cloud_cover_pct: Optional[float] = None
    platform: str
    geometry: Optional[Dict[str, Any]] = None
    bands: List[str] = []
    quality_score: Optional[float] = None
    metadata: Dict[str, Any] = {}
    assets: Dict[str, Any] = {}

class SourceSummary(BaseModel):
    count: int
    status: str
    error: Optional[str] = None

class SatelliteSearchResponse(BaseModel):
    """Response from a satellite search."""
    total_results: int
    search_parameters: Dict[str, Any]
    source_summaries: Dict[str, SourceSummary]
    observations: List[ObservationSchema]
    errors: Optional[List[str]] = None

class SourceInfo(BaseModel):
    """Information about a satellite data source."""
    name: str
    display_name: str
    provider: str
    resolution: str
    access: str
    use: str
    status: Optional[str] = None
