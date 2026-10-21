"""
Phase 13: Explainable AI (XAI) Pydantic Schemas.
Structured models for SHAP attributions, waterfalls, force diagrams, narratives, and counterfactuals.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class FeatureAttributionSchema(BaseModel):
    feature_name: str
    display_name: str
    feature_value: float
    shap_value: float
    absolute_shap: float
    contribution_pct: float
    direction: str  # INCREASES_RISK or DECREASES_RISK
    domain: str
    description: Optional[str] = None

class WaterfallStepSchema(BaseModel):
    step: int
    feature: str
    display_name: str
    delta: float
    running_total: float
    direction: str

class ForcePlotSchema(BaseModel):
    base_value: float
    predicted_risk: float
    total_positive_push: float
    total_negative_push: float
    positive_features_count: int
    negative_features_count: int

class SensitivityGradientSchema(BaseModel):
    feature_name: str
    display_name: str
    sensitivity_gradient: float
    elasticity: str
    direction: str

class CounterfactualScenarioSchema(BaseModel):
    scenario_name: str
    description: str
    target_features: List[str]
    original_risk: float
    projected_risk: float
    risk_delta: float
    risk_reduction_pct: float
    original_tier: str
    projected_tier: str
    tier_improved: bool

class ScientificNarrativeSchema(BaseModel):
    executive_summary: str
    delta_from_baseline_pct: float
    primary_accelerator: str
    primary_mitigator: str
    accelerating_drivers: List[Dict[str, Any]]
    attenuating_factors: List[Dict[str, Any]]
    scientific_conclusion: str

class LocalExplanationResponse(BaseModel):
    station_id: Optional[str] = None
    station_name: Optional[str] = None
    coordinates: Optional[List[float]] = None
    current_class: Optional[str] = None
    predicted_risk: float
    risk_level: str
    model_name: str
    base_value: float
    efficiency_sum: float
    delta_from_baseline: float
    attributions: List[FeatureAttributionSchema]
    waterfall: List[WaterfallStepSchema]
    force_plot: ForcePlotSchema
    scientific_narrative: ScientificNarrativeSchema
    sensitivities: List[SensitivityGradientSchema]
    counterfactual_scenarios: List[CounterfactualScenarioSchema]

class GlobalFeatureSummarySchema(BaseModel):
    feature_name: str
    display_name: str
    mean_absolute_shap: float
    mean_shap: float
    max_positive_push: float
    max_negative_push: float
    positive_frequency_pct: float
    domain: str

class GlobalExplanationResponse(BaseModel):
    model_name: str
    sample_size: int
    base_value: float
    features: List[GlobalFeatureSummarySchema]
    top_global_drivers: List[str]

class ExplainCustomInstanceRequest(BaseModel):
    features: Dict[str, float] = Field(..., description="Dict of 8 feature values between 0.0 and 1.0")
    current_class: Optional[str] = "Cropland"
    model_name: Optional[str] = "ensemble"

class CounterfactualRequest(BaseModel):
    station_id: Optional[str] = None
    custom_features: Optional[Dict[str, float]] = None
    feature_deltas: Optional[Dict[str, float]] = None
    model_name: Optional[str] = "ensemble"
