from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class VerificationRule(BaseModel):
    criterion: str
    formula: str
    threshold: str
    description: str

class VerificationCriteriaResponse(BaseModel):
    name: str
    thresholds: Dict[str, Any]
    rules: List[VerificationRule]

class SpectralEvidence(BaseModel):
    corroborated: bool
    rule_applied: str
    delta_ndvi: float
    delta_ndbi: float
    delta_ndwi: float

class VerificationResult(BaseModel):
    location_id: str
    location_name: str
    verdict: str = Field(..., description="VERIFIED_PERSISTENT, SEASONAL_VARIATION, TEMPORARY_DISTURBANCE, UNCERTAIN_BORDERLINE, STABLE_UNMODIFIED")
    is_verified_persistent: bool
    persistence_score: float
    consecutive_observations: int
    mean_posterior_probability: float
    probability_variance: float
    spectral_corroborated: bool
    spectral_evidence: Dict[str, Any]
    spatial_consistency_score: float
    neighbor_agreement: Dict[str, Any]
    initial_state: str
    verified_state: str
    first_transition_date: Optional[str] = None
    confirmation_date: Optional[str] = None
    evidence_summary: str
    timestamp: str

class CustomVerificationRequest(BaseModel):
    location_id: str
    observations: List[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]] = None
    neighbor_pool: Optional[List[Dict[str, Any]]] = None

class BatchVerificationResponse(BaseModel):
    cube_id: str
    total_units_evaluated: int
    verified_persistent_count: int
    seasonal_count: int
    temporary_count: int
    uncertain_count: int
    stable_count: int
    verification_rate_pct: float
    results: List[VerificationResult]
