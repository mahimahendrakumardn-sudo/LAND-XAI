from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class TransitionCell(BaseModel):
    from_class: str
    to_class: str
    area_sqm: float
    area_hectares: float
    area_sqkm: float
    probability: float
    annual_rate: float
    is_persistent: bool

class TransitionRow(BaseModel):
    from_class: str
    initial_area_hectares: float
    transitions: Dict[str, TransitionCell]

class TransitionMatrixResponse(BaseModel):
    study_area_id: int
    study_area_name: str
    period_start: str
    period_end: str
    duration_years: float
    classes: List[str]
    matrix: Dict[str, Dict[str, float]] # from_class -> to_class -> probability
    area_matrix_hectares: Dict[str, Dict[str, float]] # from_class -> to_class -> hectares
    total_study_area_hectares: float
    total_converted_hectares: float
    overall_conversion_rate_pct: float

class NetFluxMetric(BaseModel):
    class_name: str
    initial_area_ha: float
    final_area_ha: float
    persistent_area_ha: float
    gross_loss_ha: float
    gross_gain_ha: float
    net_change_ha: float
    net_change_pct: float
    swap_ha: float
    annual_rate_pct: float

class NetFluxResponse(BaseModel):
    study_area_name: str
    period_start: str
    period_end: str
    duration_years: float
    metrics: List[NetFluxMetric]
    dominant_expanding_class: str
    dominant_declining_class: str

class TopTransitionItem(BaseModel):
    rank: int
    from_class: str
    to_class: str
    area_hectares: float
    area_sqkm: float
    percentage_of_total_change: float
    annual_rate_pct: float
    ecological_severity: float

class TransitionStatisticsResponse(BaseModel):
    study_area_id: int
    study_area_name: str
    period_start: str
    period_end: str
    duration_years: float
    total_area_hectares: float
    total_stable_hectares: float
    total_transformed_hectares: float
    transformation_pct: float
    annualized_transformation_rate_pct: float
    top_transitions: List[TopTransitionItem]
    class_net_flux: List[NetFluxMetric]

class TransitionComputeRequest(BaseModel):
    study_area_id: Optional[int] = 2
    study_area_name: Optional[str] = "Bengaluru Urban"
    period_start: Optional[str] = "2022-04-15"
    period_end: Optional[str] = "2026-11-20"
    custom_subzone: Optional[str] = None
