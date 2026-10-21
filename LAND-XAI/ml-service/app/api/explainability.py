"""
Phase 13: Explainable AI (XAI) REST API Router.
Provides endpoints for local SHAP explanations, waterfall paths, force plots,
global feature importance, and counterfactual policy sensitivity analysis.
"""

import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from app.schemas.explainability import (
    LocalExplanationResponse,
    GlobalExplanationResponse,
    ExplainCustomInstanceRequest,
    CounterfactualRequest
)
from app.services.explainability_service import ExplainabilityService

logger = logging.getLogger(__name__)
router = APIRouter()

explainability_service = ExplainabilityService()

@router.get("/methods")
def get_explainability_methods():
    """Returns supported explainability methods with theoretical foundations."""
    return explainability_service.get_supported_methods()

@router.get("/global", response_model=GlobalExplanationResponse)
def get_global_explanation(
    model_name: str = Query("ensemble", description="Model name (ensemble, random_forest, xgboost)")
):
    """Computes global feature importance rankings across all stations in the study area."""
    try:
        return explainability_service.get_global_explanation(model_name=model_name)
    except Exception as e:
        logger.error(f"Error computing global explanation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/station/{station_id}", response_model=LocalExplanationResponse)
def get_station_explanation(
    station_id: str,
    model_name: str = Query("ensemble", description="Model name (ensemble, random_forest, xgboost)"),
    evaluation_year: Optional[int] = Query(None, description="Reference observation year")
):
    """Computes full local SHAP explanation, waterfall trajectory, and force plot for a station."""
    res = explainability_service.explain_station(
        station_id=station_id,
        model_name=model_name,
        evaluation_year=evaluation_year
    )
    if not res:
        raise HTTPException(status_code=404, detail=f"Station {station_id} not found in active data cube")
    return res

@router.post("/instance", response_model=LocalExplanationResponse)
def explain_custom_instance(request: ExplainCustomInstanceRequest):
    """Computes SHAP explanation for an arbitrary feature vector."""
    try:
        return explainability_service.explain_custom_instance(request)
    except Exception as e:
        logger.error(f"Error explaining custom instance: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/counterfactual")
def simulate_counterfactual(request: CounterfactualRequest):
    """Simulates what-if planning interventions on land transformation risk."""
    try:
        return explainability_service.simulate_counterfactual(request)
    except Exception as e:
        logger.error(f"Error in counterfactual simulation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{prediction_id}")
def get_explanation_legacy(
    prediction_id: str,
    model_name: str = Query("ensemble")
):
    """Legacy route alias: attempts to resolve station ID or returns explanation."""
    res = explainability_service.explain_station(station_id=prediction_id, model_name=model_name)
    if res:
        return res
    return {
        "status": "not_found",
        "message": f"Explanation for ID '{prediction_id}' not found as a registered station. Use /api/explain/station/{{id}} or /api/explain/instance."
    }
