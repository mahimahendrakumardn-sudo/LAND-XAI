from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class ChangeType(BaseModel):
    id: int
    name: str
    display_name: str
    description: str
    criteria: str
    badge_color: str

class PersistenceLevel(BaseModel):
    level: str
    display_name: str
    description: str
    threshold: str

class TrajectoryStep(BaseModel):
    step_index: int
    date: str
    season: str
    lulc_class: str
    confidence: float
    ndvi: Optional[float] = None
    ndbi: Optional[float] = None
    ndwi: Optional[float] = None

class TransitionEvent(BaseModel):
    from_index: int
    to_index: int
    from_date: str
    to_date: str
    from_class: str
    to_class: str
    transition_label: str
    spectral_diff: Dict[str, float]

class SpectralTrends(BaseModel):
    net_ndvi_change: float
    net_ndbi_change: float
    net_ndwi_change: float
    ndvi_slope_per_epoch: float
    ndbi_slope_per_epoch: float
    ndwi_slope_per_epoch: float
    overall_trend: str

class TemporalTrajectory(BaseModel):
    location_id: str
    location_name: str
    zone: str
    coordinates: List[float]
    total_observations: int
    temporal_range: str
    initial_class: str
    latest_class: str
    net_change_detected: bool
    change_type: str
    persistence_level: str
    transition_count: int
    consecutive_latest_count: int
    mean_confidence: float
    ecological_severity: float
    class_sequence: List[str]
    transitions: List[TransitionEvent]
    spectral_trends: SpectralTrends
    steps: List[TrajectoryStep]

class CustomChangeDetectionRequest(BaseModel):
    location_id: str = Field(..., description="Unique spatial unit identifier")
    observations: List[Dict[str, Any]] = Field(..., description="Sequence of observation objects with date, lulc, ndvi, ndbi, ndwi, confidence")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Optional metadata (name, zone, coordinates)")

class PairwiseChangeRequest(BaseModel):
    obs1: Dict[str, Any] = Field(..., description="Initial observation with date, lulc, ndvi, ndbi, ndwi")
    obs2: Dict[str, Any] = Field(..., description="Target observation with date, lulc, ndvi, ndbi, ndwi")

class PairwiseChangeResponse(BaseModel):
    from_date: Optional[str]
    to_date: Optional[str]
    from_class: str
    to_class: str
    is_changed: bool
    change_type: str
    ecological_severity: float
    spectral_diff: Dict[str, float]

class ChangeSummaryResponse(BaseModel):
    cube_id: str
    total_units_analyzed: int
    total_transformed_units: int
    transformation_rate_pct: float
    change_type_breakdown: Dict[str, int]
    persistence_level_breakdown: Dict[str, int]
    dominant_transitions: List[Dict[str, Any]]
