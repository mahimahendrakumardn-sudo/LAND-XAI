"""
Phase 14: Early Warning System Pydantic Schemas.
Models configurable multi-temporal threshold rules, network evaluation requests,
trigger events, and simulation payloads.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class EarlyWarningRule(BaseModel):
    rule_id: str = Field(..., description="Unique rule identifier (e.g., RULE-01-WETLAND)")
    name: str = Field(..., description="Human-readable rule name")
    description: str = Field(..., description="Scientific description of the early warning condition")
    alert_type: str = Field(..., description="Module 19 alert type mapped to this rule")
    severity: str = Field(..., description="Severity level: CRITICAL, HIGH, MEDIUM, LOW")
    escalation_tier: str = Field(..., description="Escalation protocol: TIER_1_IMMEDIATE, TIER_2_URGENT, TIER_3_ROUTINE")
    is_active: bool = Field(True, description="Whether the rule is currently active and evaluated")
    thresholds: Dict[str, Any] = Field(..., description="Configurable threshold parameters")
    cooldown_days: int = Field(7, description="Cooldown window in days to prevent duplicate spamming")


class RuleUpdateRequest(BaseModel):
    is_active: Optional[bool] = None
    thresholds: Optional[Dict[str, Any]] = None
    cooldown_days: Optional[int] = None
    severity: Optional[str] = None
    escalation_tier: Optional[str] = None


class EarlyWarningTrigger(BaseModel):
    trigger_id: str = Field(..., description="Unique trigger record ID (e.g. TRG-2026-0001)")
    rule_id: str
    rule_name: str
    target_id: str = Field(..., description="Station ID (e.g., BLR-BEL-007) or Hotspot ID (e.g., HOT-BLR-001)")
    target_name: str
    target_type: str = Field("STATION", description="STATION or HOTSPOT")
    latitude: float
    longitude: float
    risk_score: float
    severity: str
    confidence: float
    affected_area_ha: float
    status: str = Field("ACTIVE", description="ACTIVE, ACKNOWLEDGED, RESOLVED")
    alert_id: Optional[int] = None
    notification_id: Optional[int] = None
    recipient_id: Optional[int] = None
    recipient_name: Optional[str] = None
    phone_number: Optional[str] = None
    sms_status: Optional[str] = None
    evidence_summary: str
    triggered_at: str


class EvaluationRequest(BaseModel):
    study_area: str = Field("Bengaluru Urban", description="Target study area")
    horizon_years: int = Field(3, description="Risk prediction horizon")
    model_name: str = Field("ensemble", description="Risk model name")
    force_reevaluate: bool = Field(False, description="Bypass cooldown checks if True")
    send_sms: bool = Field(True, description="Whether to dispatch SMS notifications for new triggers")


class EvaluationSummary(BaseModel):
    evaluated_stations: int
    evaluated_hotspots: int
    total_active_rules: int
    new_triggers_count: int
    deduplicated_count: int
    alerts_generated: int
    sms_dispatched: int
    triggers: List[EarlyWarningTrigger]
    timestamp: str


class SimulationRequest(BaseModel):
    station_id: Optional[str] = Field(None, description="Pre-configured benchmark station ID")
    custom_location_name: Optional[str] = Field(None, description="Custom location name")
    latitude: Optional[float] = Field(None, description="Custom latitude")
    longitude: Optional[float] = Field(None, description="Custom longitude")
    current_class: Optional[str] = Field("Cropland", description="Baseline land class")
    target_class: Optional[str] = Field("Built-up", description="Projected transition class")
    risk_score: float = Field(..., ge=0.0, le=1.0, description="Hypothetical risk score")
    rule_id: Optional[str] = Field(None, description="Specific rule to evaluate (evaluates all if None)")
    send_sms: bool = Field(True, description="Dispatch real or mock SMS notification")


class EarlyWarningMetrics(BaseModel):
    total_rules: int
    active_rules: int
    total_historical_triggers: int
    active_triggers: int
    critical_triggers: int
    total_area_under_warning_ha: float
    last_evaluation_time: Optional[str] = None
