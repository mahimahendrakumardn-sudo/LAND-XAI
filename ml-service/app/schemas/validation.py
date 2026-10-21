from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class ClassMetric(BaseModel):
    class_name: str
    precision: float
    recall: float
    f1_score: float
    iou: float
    support: int

class ConfusionMatrixResponse(BaseModel):
    classes: List[str]
    matrix: List[List[int]]
    overall_accuracy: float
    mean_iou: float
    macro_f1: float
    weighted_f1: float
    class_metrics: List[ClassMetric]

class PontiusDisagreementResponse(BaseModel):
    total_disagreement: float
    quantity_disagreement: float
    allocation_disagreement: float
    swap_component: float
    shift_component: float
    overall_accuracy: float
    classes_evaluated: List[str]
    scientific_citation: str

class BacktestRequest(BaseModel):
    split: str = Field(default="ALL", description="Split name: 'SPLIT_A', 'SPLIT_B', or 'ALL'")
    target_class: Optional[str] = Field(default="Built-up", description="Target transition class")
    threshold: Optional[float] = Field(default=0.60, ge=0.0, le=1.0)

class BacktestSplitResult(BaseModel):
    split_id: str
    name: str
    training_period: str
    target_year: int
    sample_size: int
    true_positives: int
    false_positives: int
    true_negatives: int
    false_negatives: int
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    brier_score: float
    roc_auc: float
    status: str

class BacktestResponse(BaseModel):
    execution_time_ms: float
    splits: List[BacktestSplitResult]
    summary: Dict[str, Any]

class RocPoint(BaseModel):
    threshold: float
    fpr: float
    tpr: float
    precision: float
    accuracy: float

class RocAucResponse(BaseModel):
    auc: float
    optimal_threshold: float
    optimal_youden_j: float
    curve_points: List[RocPoint]
    interpretation: str

class ValidationSummaryResponse(BaseModel):
    model_comparisons: List[Dict[str, Any]]
    current_benchmark_model: str
    overall_accuracy: float
    mean_iou: float
    roc_auc: float
    pontius_allocation_share_pct: float
    last_validated: str

class ScientificReportResponse(BaseModel):
    title: str
    study_area: str
    timestamp: str
    system_version: str
    executive_summary: str
    metrics_summary: Dict[str, Any]
    confusion_matrix: Dict[str, Any]
    pontius_decomposition: Dict[str, Any]
    temporal_backtesting: List[Dict[str, Any]]
    roc_auc_analysis: Dict[str, Any]
    latex_table: str
    markdown_report: str
