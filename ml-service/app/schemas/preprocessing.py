from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class PreprocessRequest(BaseModel):
    scene_id: str = Field(..., description="Satellite scene identifier (e.g. Sentinel-2 scene)")
    source: str = Field(default="sentinel2", description="Satellite data source")
    acquisition_date: Optional[str] = Field(default=None, description="Observation acquisition date")
    cloud_cover_pct: float = Field(default=5.0, ge=0, le=100, description="Cloud cover percentage")
    clip_bbox: Optional[List[float]] = Field(default=None, description="Optional bounding box for clipping")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Optional additional scene metadata")

class PreprocessResponse(BaseModel):
    job_id: str
    scene_id: str
    source: str
    acquisition_date: str
    status: str
    success: bool
    elapsed_seconds: float
    quality_assessment: Dict[str, Any]
    cloud_screening: Dict[str, Any]
    indices_summary: Dict[str, Any]
    dimensions: Dict[str, Any]
    logs: List[Dict[str, Any]]
