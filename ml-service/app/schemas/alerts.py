from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class TestAlertRequest(BaseModel):
    alertType: str = Field(default="WATER_BODY_REDUCTION", description="Alert category")
    severity: str = Field(default="HIGH", description="Severity (LOW, MEDIUM, HIGH, CRITICAL)")
    latitude: float = Field(default=12.9362, description="Affected latitude coordinate")
    longitude: float = Field(default=77.6741, description="Affected longitude coordinate")
    affectedArea: float = Field(default=1.85, description="Affected area in sq km")
    observationStart: str = Field(default="2023-01-01", description="Start of multi-temporal observation period")
    observationEnd: str = Field(default="2026-01-01", description="End of multi-temporal observation period")
    locationName: Optional[str] = Field(default="Bellandur-Varthur Wetland Buffer", description="Descriptive location name")

class CreateRecipientRequest(BaseModel):
    name: str = Field(..., description="Full name of authorized recipient")
    role: str = Field(..., description="Organizational or administrative role")
    phoneNumber: str = Field(..., description="Contact phone number (must be configured via authorized channel)")
    area: str = Field(..., description="Assigned administrative district/zone")
    latitude: float = Field(default=12.9716, description="Officer base latitude")
    longitude: float = Field(default=77.5946, description="Officer base longitude")
    alertTypes: List[str] = Field(default=["ALL"], description="Subscribed alert types")
    isActive: bool = Field(default=True)
    isVerified: bool = Field(default=True)

class UpdateRecipientRequest(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    phoneNumber: Optional[str] = None
    area: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    alertTypes: Optional[List[str]] = None
    isActive: Optional[bool] = None
    isVerified: Optional[bool] = None

class StatusUpdateRequest(BaseModel):
    status: str = Field(..., description="New status: ACTIVE, ACKNOWLEDGED, RESOLVED")

class AlertStatsResponse(BaseModel):
    total_alerts: int
    active_alerts: int
    water_alerts: int
    vegetation_alerts: int
    agriculture_alerts: int
    urban_expansion_alerts: int
    high_risk_alerts: int
    simulated_sms_count: int
    total_recipients: int
