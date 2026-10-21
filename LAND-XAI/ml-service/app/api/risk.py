"""
Phase 11: Future Transformation Risk Prediction API Endpoints.
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from app.schemas.risk import (
    RiskPredictionRequest,
    RiskPredictionResponse,
    StationRiskProfileSchema,
    RiskSummarySchema
)
from app.services.risk_service import RiskService

router = APIRouter()
risk_service = RiskService()

@router.post("/predict")
def run_risk_prediction(request: RiskPredictionRequest):
    """
    Evaluates land transformation risk on-demand for a station or custom feature set.
    """
    try:
        return risk_service.predict_risk(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stations")
def get_stations_risk(
    horizon_years: int = Query(3, ge=1, le=10, description="Forecast horizon in years"),
    model_name: str = Query("ensemble", description="Model: ensemble, xgboost, random_forest"),
    min_risk_level: Optional[str] = Query(None, description="Filter: LOW, MEDIUM, HIGH, ALL"),
    evaluation_year: Optional[int] = Query(None, description="Historical or forecast reference year (e.g. 2023, 2024, 2026)")
):
    """
    Returns multi-temporal future transformation risk profiles across all Bengaluru stations.
    """
    return risk_service.get_stations_risk(
        horizon_years=horizon_years,
        model_name=model_name,
        min_risk_level=min_risk_level,
        evaluation_year=evaluation_year
    )

@router.get("/station/{station_id}")
def get_station_risk(
    station_id: str,
    horizon_years: int = Query(3, ge=1, le=10),
    model_name: str = Query("ensemble"),
    evaluation_year: Optional[int] = Query(None)
):
    """
    Returns the comprehensive risk profile, feature attribution, and horizon projections for a single station.
    """
    res = risk_service.get_station_risk(
        station_id,
        horizon_years=horizon_years,
        model_name=model_name,
        evaluation_year=evaluation_year
    )
    if not res:
        raise HTTPException(status_code=404, detail=f"Station '{station_id}' not found.")
    return res

@router.get("/summary")
def get_risk_summary(
    horizon_years: int = Query(3, ge=1, le=10),
    model_name: str = Query("ensemble"),
    evaluation_year: Optional[int] = Query(None)
):
    """
    Returns aggregate spatial transformation risk summary across the study area.
    """
    return risk_service.get_risk_summary(
        horizon_years=horizon_years,
        model_name=model_name,
        evaluation_year=evaluation_year
    )

@router.get("/features")
def get_risk_features():
    """
    Returns the standardized 8 predictive features, their metadata, and physical impact.
    """
    return risk_service.get_features_info()

@router.get("/models")
def get_risk_models():
    """
    Returns validation metrics and registration details for both calibrated risk predictors.
    """
    return risk_service.get_models_info()
