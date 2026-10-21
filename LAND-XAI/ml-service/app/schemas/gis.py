from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class GisTimelineResponse(BaseModel):
    available_years: List[int]
    available_seasons: List[str]
    default_baseline_year: int
    default_current_year: int
    total_epochs: int
    supported_layers: List[Dict[str, Any]]
    study_area: str
    bbox: List[float]

class GisPointInspectRequest(BaseModel):
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    max_distance_km: Optional[float] = 25.0

class GisSpectralProfilePoint(BaseModel):
    date: str
    year: int
    season: str
    lulc: str
    ndvi: float
    ndwi: float
    ndbi: float
    confidence: float

class GisPointInspectResponse(BaseModel):
    nearest_station_id: str
    nearest_station_name: str
    distance_km: float
    coordinates: List[float]
    zone: str
    current_lulc: str
    trajectory: List[str]
    verification_verdict: str
    persistence_score: float
    risk_level: str
    risk_score_3yr: float
    spectral_profile: List[GisSpectralProfilePoint]
    nearby_events_count: int
    nearby_alerts_count: int

class BiTemporalCompareRequest(BaseModel):
    year_a: int = Field(2022, description="Baseline observation year")
    year_b: int = Field(2026, description="Comparison observation year")
    study_area: Optional[str] = "Bengaluru Urban"

class BiTemporalCompareResponse(BaseModel):
    year_a: int
    year_b: int
    study_area: str
    total_units_analyzed: int
    transition_summary: Dict[str, int]
    top_transitions: List[Dict[str, Any]]
    net_builtup_gain_pct: float
    vegetation_loss_pct: float
    water_reduction_detected: bool
    high_risk_correlation: float
    corridor_insights: List[str]

class GisVectorLayersResponse(BaseModel):
    epoch_year: int
    study_area: Optional[str] = None
    layers: Dict[str, Any]
    feature_counts: Dict[str, int]
    generated_at: str
