from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class NeighboringEventSchema(BaseModel):
    event_code: str
    location_id: Optional[str] = None
    location_name: Optional[str] = None
    distance_km: float
    direction: str
    transition: str
    change_type: str
    severity: float
    confirmed_date: Optional[str] = None

class MemoryRecordCreate(BaseModel):
    location_id: str
    study_area_id: int = 2
    coordinates: List[float] = Field(..., description="[longitude, latitude]")
    observation_date: str = Field(..., description="YYYY-MM-DD")
    lulc_class: str
    probabilities: Optional[Dict[str, float]] = None
    quality_score: float = 0.95
    confidence: float = 0.88
    source: str = "sentinel2"
    change_event_id: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None

class MemoryRecordResponse(BaseModel):
    id: int
    location_id: str
    study_area_id: int
    study_area_name: str
    coordinates: List[float]
    observation_date: str
    lulc_class: str
    probabilities: Optional[Dict[str, float]] = None
    quality_score: float
    confidence: float
    source: str
    change_event_id: Optional[int] = None
    event_code: Optional[str] = None
    neighboring_events: Optional[List[NeighboringEventSchema]] = None
    created_at: str

class MemoryTimelineStep(BaseModel):
    date: str
    season: Optional[str] = None
    lulc_class: str
    confidence: float
    quality_score: float
    probabilities: Dict[str, float]
    spectral_indices: Optional[Dict[str, float]] = None

class MemoryUnitTimelineResponse(BaseModel):
    location_id: str
    location_name: str
    zone: Optional[str] = None
    coordinates: List[float]
    study_area_id: int
    study_area_name: str
    total_observations: int
    first_observed_date: str
    latest_observed_date: str
    current_class: str
    initial_class: str
    is_transformed: bool
    persistence_days: int
    class_prevalence: Dict[str, float]
    transitions_count: int
    trajectory: List[str]
    timeline: List[MemoryTimelineStep]
    neighboring_events: List[NeighboringEventSchema]

class MemoryQueryResponse(BaseModel):
    total_matched: int
    limit: int
    offset: int
    records: List[MemoryRecordResponse]

class MemoryStatsResponse(BaseModel):
    total_records: int
    unique_locations: int
    date_range: Dict[str, str]
    class_distribution_overall: Dict[str, int]
    class_distribution_latest: Dict[str, int]
    total_transitions_logged: int
    locations_with_events_count: int
