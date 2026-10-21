from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class GeometrySchema(BaseModel):
    type: str = "Point"
    coordinates: List[float]

class ChangeEventCreate(BaseModel):
    location_id: str
    location_name: Optional[str] = None
    coordinates: List[float]
    previous_class: str
    current_class: str
    change_type: str = "persistent"
    persistence_level: str = "persistent"
    first_detected_date: Optional[str] = None
    confirmed_date: Optional[str] = None
    confidence: float = 0.85
    severity: float = 0.70
    area_affected_sqm: float = 250000.0
    spectral_evidence: Optional[Dict[str, Any]] = None
    trajectory: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None

class ChangeEventResponse(BaseModel):
    id: int
    event_code: str
    study_area_id: int
    study_area_name: str
    location_id: Optional[str] = None
    location_name: Optional[str] = None
    geometry: Optional[Dict[str, Any]] = None
    coordinates: Optional[List[float]] = None
    previous_class: str
    current_class: str
    trajectory: Optional[List[str]] = None
    change_type: str
    persistence_level: Optional[str] = None
    first_detected_date: Optional[str] = None
    confirmed_date: Optional[str] = None
    confidence: Optional[float] = None
    severity: Optional[float] = None
    area_affected_sqm: Optional[float] = None
    area_affected_hectares: Optional[float] = None
    spectral_evidence: Optional[Dict[str, Any]] = None
    spatial_consistency: Optional[float] = None
    observation_count: Optional[int] = None
    model_version_id: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

class EventSummaryResponse(BaseModel):
    total_events: int
    high_severity_count: int
    total_area_affected_sqm: float
    total_area_affected_hectares: float
    by_change_type: Dict[str, int]
    by_persistence_level: Dict[str, int]
    recent_events: List[ChangeEventResponse]

class GenerateEventsResponse(BaseModel):
    generated_count: int
    message: str
    events: List[ChangeEventResponse]
