import logging
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from app.services.carbon_service import CarbonStockEngine

logger = logging.getLogger(__name__)
router = APIRouter()
carbon_engine = CarbonStockEngine()

class CarbonEstimateRequest(BaseModel):
    from_class: str = Field(..., description="Initial LULC class (e.g., Tree/Forest, Cropland)")
    to_class: str = Field(..., description="Projected transition class (e.g., Built-up)")
    area_hectares: float = Field(..., gt=0, description="Area undergoing transformation in hectares")
    years: Optional[float] = Field(3.0, gt=0, description="Forecast horizon in years")

@router.get("/summary")
def get_carbon_summary():
    """Returns statewide carbon stock flux and CO2e emission telemetry for SDG 13."""
    try:
        return carbon_engine.get_summary()
    except Exception as e:
        logger.error(f"Error fetching carbon summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stations")
def get_stations_carbon_impact():
    """Returns station-wise projected carbon stock loss and greenhouse gas emissions."""
    try:
        return carbon_engine.get_pilot_stations_carbon_impact()
    except Exception as e:
        logger.error(f"Error fetching stations carbon impact: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/estimate-loss")
def estimate_carbon_loss(request: CarbonEstimateRequest):
    """Calculates specific biomass loss, carbon stock flux, and CO2 emissions for a given land transition."""
    try:
        return carbon_engine.calculate_transition_carbon_loss(
            from_class=request.from_class,
            to_class=request.to_class,
            area_hectares=request.area_hectares,
            years=request.years or 3.0
        )
    except Exception as e:
        logger.error(f"Error estimating carbon loss: {e}")
        raise HTTPException(status_code=500, detail=str(e))
