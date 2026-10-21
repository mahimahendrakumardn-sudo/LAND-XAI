"""
Phase 14: Early Warning System REST API Endpoints.
Provides rule management, network evaluation, trigger history, and simulation endpoints.
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.early_warning import (
    EarlyWarningRule,
    RuleUpdateRequest,
    EarlyWarningTrigger,
    EvaluationRequest,
    EvaluationSummary,
    SimulationRequest,
    EarlyWarningMetrics
)
from app.services.alerts.early_warning_engine import EarlyWarningEngine

logger = logging.getLogger(__name__)
router = APIRouter()

engine = EarlyWarningEngine()


@router.get("/rules", response_model=List[EarlyWarningRule])
def get_rules():
    """
    Returns the complete registry of configurable multi-temporal early warning rules.
    """
    return engine.get_rules()


@router.get("/rules/{rule_id}", response_model=EarlyWarningRule)
def get_rule(rule_id: str):
    """
    Retrieves specific rule configuration by rule ID.
    """
    rule = engine.get_rule_by_id(rule_id)
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Early warning rule {rule_id} not found."
        )
    return rule


@router.put("/rules/{rule_id}", response_model=EarlyWarningRule)
def update_rule(rule_id: str, request: RuleUpdateRequest):
    """
    Updates rule parameters such as risk thresholds, persistence counts,
    active state, cooldown days, or severity.
    """
    updates = request.dict(exclude_unset=True)
    rule = engine.update_rule(rule_id, updates)
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Early warning rule {rule_id} not found."
        )
    return rule


@router.post("/rules/reset", response_model=List[EarlyWarningRule])
def reset_rules():
    """
    Resets all early warning rules and thresholds to factory default values.
    """
    engine.reset_rules_to_default()
    return engine.get_rules()


@router.post("/evaluate", response_model=EvaluationSummary)
def evaluate_network(request: EvaluationRequest = EvaluationRequest()):
    """
    Executes an automated multi-temporal scan of all monitoring stations and active hotspots.
    Evaluates active rules, suppresses duplicates within cooldown windows,
    and dispatches SMS alerts via Module 19 for qualifying violations.
    """
    try:
        summary = engine.evaluate_network(
            study_area=request.study_area,
            horizon_years=request.horizon_years,
            model_name=request.model_name,
            force_reevaluate=request.force_reevaluate,
            send_sms=request.send_sms
        )
        return summary
    except Exception as e:
        logger.error(f"Error during early warning evaluation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/triggers", response_model=List[EarlyWarningTrigger])
def get_triggers(
    status_filter: Optional[str] = Query(None, alias="status", description="ACTIVE, ACKNOWLEDGED, RESOLVED"),
    severity_filter: Optional[str] = Query(None, alias="severity", description="CRITICAL, HIGH, MEDIUM, LOW"),
    rule_id: Optional[str] = Query(None, description="Filter by rule ID")
):
    """
    Retrieves historical and active early warning triggers with multi-factor filtering.
    """
    return engine.get_triggers(
        status=status_filter,
        severity=severity_filter,
        rule_id=rule_id
    )


@router.get("/summary", response_model=EarlyWarningMetrics)
def get_metrics():
    """
    Returns high-level early warning KPI metrics and trigger counts.
    """
    return engine.get_metrics()


@router.post("/simulate")
def simulate_trigger(request: SimulationRequest):
    """
    Simulates early warning trigger for a custom hypothetical scenario or monitoring station.
    Bypasses cooldown to allow immediate verification of recipient matching and SMS dispatch.
    """
    try:
        result = engine.simulate_trigger(
            risk_score=request.risk_score,
            station_id=request.station_id,
            custom_location_name=request.custom_location_name,
            latitude=request.latitude,
            longitude=request.longitude,
            current_class=request.current_class,
            target_class=request.target_class,
            rule_id=request.rule_id,
            send_sms=request.send_sms
        )
        return result
    except Exception as e:
        logger.error(f"Simulation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/triggers/{trigger_id}/acknowledge", response_model=EarlyWarningTrigger)
def acknowledge_trigger(trigger_id: str):
    """
    Marks an early warning trigger as ACKNOWLEDGED.
    """
    trigger = engine.acknowledge_trigger(trigger_id)
    if not trigger:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Trigger {trigger_id} not found."
        )
    return trigger


@router.put("/triggers/{trigger_id}/resolve", response_model=EarlyWarningTrigger)
def resolve_trigger(trigger_id: str):
    """
    Marks an early warning trigger as RESOLVED.
    """
    trigger = engine.resolve_trigger(trigger_id)
    if not trigger:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Trigger {trigger_id} not found."
        )
    return trigger
