from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class HotspotUnitItem(BaseModel):
    location_id: Optional[str] = None
    name: Optional[str] = None
    coordinates: List[float]
    current_class: Optional[str] = None
    risk_score: Optional[float] = None

class HotspotSchema(BaseModel):
    id: int
    hotspot_code: str
    name: str
    hotspot_level: str
    tier_metadata: Dict[str, Any]
    avg_risk_score: float
    area_sqm: float
    area_hectares: float
    event_count: int
    dominant_transition: str
    study_area_id: int
    study_area_name: str
    detection_date: str
    constituent_units: List[HotspotUnitItem]
    geometry: Dict[str, Any]

class HotspotSummarySchema(BaseModel):
    total_hotspots: int
    high_count: int
    medium_count: int
    low_count: int
    total_area_hectares: float
    avg_cluster_risk: float
    dominant_corridor: str
    study_area_name: str

class HotspotDetectionRequest(BaseModel):
    min_risk_score: float = Field(0.40, ge=0.0, le=1.0, description="Minimum risk score threshold")
    eps_km: float = Field(8.5, ge=1.0, le=50.0, description="DBSCAN neighborhood radius in kilometers")
    min_samples: int = Field(2, ge=1, le=20, description="Minimum samples to form a cluster")
    exclude_established_builtup: bool = Field(True, description="Enforce built-up exclusion invariant")
