from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class UncertaintyWeights(BaseModel):
    w_model: float = Field(0.25, description="Weight for posterior probability confidence")
    w_agreement: float = Field(0.20, description="Weight for multi-model consensus")
    w_temporal: float = Field(0.25, description="Weight for temporal persistence & variance")
    w_spatial: float = Field(0.15, description="Weight for spatial neighborhood consistency")
    w_quality: float = Field(0.15, description="Weight for radiometric observation quality")

class FactorBreakdown(BaseModel):
    model_confidence: float
    shannon_entropy: float
    multi_model_agreement: float
    models_consensus: Dict[str, str]
    temporal_consistency: float
    temporal_streak: int
    probability_variance: float
    spatial_consistency: float
    spatial_neighbors_count: int
    observation_quality: float
    cloud_cover_pct: float

class UncertaintyEvaluationResponse(BaseModel):
    predicted_class: str
    composite_confidence: float
    composite_uncertainty: float
    uncertainty_tier: str # 'LOW_UNCERTAINTY' | 'MODERATE_UNCERTAINTY' | 'HIGH_UNCERTAINTY'
    factors: FactorBreakdown
    weights_used: UncertaintyWeights
    is_decision_reliable: bool
    interpretation: str

class UnitUncertaintyResponse(BaseModel):
    location_id: str
    location_name: str
    coordinates: List[float]
    study_area_name: str
    current_class: str
    composite_confidence: float
    composite_uncertainty: float
    uncertainty_tier: str
    is_decision_reliable: bool = True
    factors: FactorBreakdown
    interpretation: str

class UncertaintyEvaluateRequest(BaseModel):
    features: Optional[Dict[str, float]] = None
    location_id: Optional[str] = None
    target_class: Optional[str] = None
    temporal_streak: Optional[int] = 4
    prob_variance: Optional[float] = 0.02
    spatial_neighbors_agreement: Optional[float] = 0.85
    quality_score: Optional[float] = 0.95
    cloud_cover_pct: Optional[float] = 4.0
    custom_weights: Optional[UncertaintyWeights] = None

class UncertaintySummaryResponse(BaseModel):
    total_evaluated_stations: int
    mean_composite_confidence: float
    mean_composite_uncertainty: float
    tier_distribution: Dict[str, int]
    reliable_stations_count: int
    units: List[UnitUncertaintyResponse]
