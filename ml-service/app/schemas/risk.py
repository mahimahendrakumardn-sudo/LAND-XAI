from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class RiskFeatureSchema(BaseModel):
    feature_name: str
    label: str
    value: float
    importance: float
    contribution_score: float
    direction: str

class HorizonProjectionSchema(BaseModel):
    horizon_years: int
    projected_year: int
    risk_score: float
    risk_level: str
    description: str

class StationRiskProfileSchema(BaseModel):
    station_id: str
    station_name: str
    zone: str
    coordinates: List[float]
    current_class: str
    risk_score: float
    risk_level: str
    tier_metadata: Dict[str, Any]
    model_used: str
    model_breakdown: Dict[str, float]
    features: Dict[str, float]
    top_contributors: List[RiskFeatureSchema]
    all_contributors: List[RiskFeatureSchema]
    horizons: List[HorizonProjectionSchema]
    recommendation: str
    evaluated_at: str

class RiskSummarySchema(BaseModel):
    total_stations_evaluated: int
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    average_risk_score: float
    dominant_risk_driver: str
    top_vulnerable_stations: List[Dict[str, Any]]
    model_consensus_correlation: float
    study_area_name: str

class RiskPredictionRequest(BaseModel):
    station_id: Optional[str] = Field(None, description="Optional ID of existing spatial station (e.g. BLR-SAR-003)")
    custom_features: Optional[Dict[str, float]] = Field(None, description="Optional dictionary of custom risk features")
    current_class: Optional[str] = Field("Cropland", description="Current LULC class")
    horizon_years: int = Field(3, ge=1, le=10, description="Forecast horizon in years")
    model_name: str = Field("ensemble", description="Model to use: 'ensemble', 'xgboost', 'random_forest'")

class RiskPredictionResponse(BaseModel):
    success: bool
    risk_score: float
    risk_level: str
    tier_metadata: Dict[str, Any]
    model_used: str
    model_breakdown: Dict[str, float]
    features_used: Dict[str, float]
    top_contributors: List[RiskFeatureSchema]
    horizons: List[HorizonProjectionSchema]
    recommendation: str
    evaluated_at: str
