import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from app.schemas.validation import (
    ConfusionMatrixResponse,
    PontiusDisagreementResponse,
    BacktestRequest,
    BacktestResponse,
    RocAucResponse,
    ValidationSummaryResponse,
    ScientificReportResponse
)
from app.services.validation.benchmarking_engine import BenchmarkingEngine

logger = logging.getLogger(__name__)
router = APIRouter()

benchmarking_engine = BenchmarkingEngine()

@router.get("/metrics", response_model=ValidationSummaryResponse)
def get_validation_metrics():
    """
    Returns high-level scientific validation summary and comparative benchmarks
    across Random Forest, XGBoost, and Foundation Model baselines.
    """
    try:
        return benchmarking_engine.get_validation_summary()
    except Exception as e:
        logger.error(f"Error fetching validation metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/confusion-matrix", response_model=ConfusionMatrixResponse)
def get_confusion_matrix(model: Optional[str] = Query("random_forest", description="Model identifier: random_forest, xgboost, or prithvi")):
    """
    Returns empirical multi-class confusion contingency matrix across the 6 LULC classes,
    Overall Accuracy, Class-wise Precision, Recall, F1-Scores, and Mean IoU.
    """
    try:
        return benchmarking_engine.get_confusion_matrix(model_name=model)
    except Exception as e:
        logger.error(f"Error computing confusion matrix: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/pontius", response_model=PontiusDisagreementResponse)
def get_pontius_disagreement(model: Optional[str] = Query("random_forest", description="Model identifier")):
    """
    Decomposes total map disagreement into Quantity Disagreement and Allocation Disagreement
    following the Pontius & Millones (2011) peer-reviewed methodology.
    """
    try:
        return benchmarking_engine.get_pontius_disagreement(model_name=model)
    except Exception as e:
        logger.error(f"Error computing Pontius disagreement: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/backtest", response_model=BacktestResponse)
def run_backtest(request: BacktestRequest):
    """
    Executes walk-forward temporal backtesting across real multi-temporal spatial observations:
    - Split A: 2022-2024 -> 2025
    - Split B: 2022-2025 -> 2026
    Calculates empirical TP, FP, TN, FN, Accuracy, Precision, Recall, F1, Brier Score, and ROC-AUC.
    """
    try:
        return benchmarking_engine.run_temporal_backtesting(
            split=request.split or "ALL",
            threshold=request.threshold or 0.60
        )
    except Exception as e:
        logger.error(f"Error executing backtest: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/roc-auc", response_model=RocAucResponse)
def get_roc_auc_curve():
    """
    Returns Receiver Operating Characteristic (ROC) curve coordinates,
    Area Under Curve (AUC), and optimal operating cutoff under Youden's J statistic.
    """
    try:
        return benchmarking_engine.get_roc_auc()
    except Exception as e:
        logger.error(f"Error computing ROC-AUC: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/report", response_model=ScientificReportResponse)
def get_scientific_report(study_area: Optional[str] = Query("Bengaluru Urban", description="Study jurisdiction")):
    """
    Generates a full peer-reviewed scientific reproducibility report including
    methodology, metric summaries, and complete exportable LaTeX tables.
    """
    try:
        return benchmarking_engine.generate_scientific_report(study_area=study_area)
    except Exception as e:
        logger.error(f"Error generating scientific report: {e}")
        raise HTTPException(status_code=500, detail=str(e))
