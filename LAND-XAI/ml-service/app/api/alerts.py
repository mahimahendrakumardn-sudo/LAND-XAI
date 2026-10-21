import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query, Path

from app.schemas.alerts import (
    TestAlertRequest,
    CreateRecipientRequest,
    UpdateRecipientRequest,
    StatusUpdateRequest,
    AlertStatsResponse
)
from app.services.alerts.alert_engine import MultiTemporalAlertEngine
from app.services.alerts.recipient_service import haversine_distance_km

logger = logging.getLogger(__name__)

router = APIRouter()
alert_engine = MultiTemporalAlertEngine()

# =============================================================================
# ALERTS ENDPOINTS
# =============================================================================

@router.get("/alerts")
def get_all_alerts(
    alert_type: Optional[str] = Query(None, description="Filter by alert type"),
    status: Optional[str] = Query(None, description="Filter by status (ACTIVE, ACKNOWLEDGED, RESOLVED)")
):
    """Retrieves all generated multi-temporal alerts."""
    return alert_engine.list_alerts(alert_type=alert_type, status=status)

@router.get("/alerts/stats", response_model=AlertStatsResponse)
def get_alert_statistics():
    """Returns aggregated alert counts by type and severity for dashboard stat cards."""
    alerts = alert_engine.list_alerts()
    notifs = alert_engine.list_notifications()
    recipients = alert_engine.recipient_service.list_recipients()

    return AlertStatsResponse(
        total_alerts=len(alerts),
        active_alerts=sum(1 for a in alerts if a["status"] == "ACTIVE"),
        water_alerts=sum(1 for a in alerts if a["alert_type"] == "WATER_BODY_REDUCTION"),
        vegetation_alerts=sum(1 for a in alerts if a["alert_type"] == "VEGETATION_LOSS"),
        agriculture_alerts=sum(1 for a in alerts if a["alert_type"] == "AGRICULTURE_CONVERSION"),
        urban_expansion_alerts=sum(1 for a in alerts if a["alert_type"] == "URBAN_EXPANSION"),
        high_risk_alerts=sum(1 for a in alerts if a["alert_type"] == "HIGH_TRANSFORMATION_RISK"),
        simulated_sms_count=len(notifs),
        total_recipients=len(recipients)
    )

@router.get("/alerts/nearby")
def get_nearby_alerts(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
    radius_km: float = Query(25.0, description="Search radius in kilometers")
):
    """Finds alerts within a specific geographic radius using the Haversine formula."""
    all_alerts = alert_engine.list_alerts()
    nearby = []
    for a in all_alerts:
        dist = haversine_distance_km(lat, lon, a["latitude"], a["longitude"])
        if dist <= radius_km:
            item = dict(a)
            item["distance_km"] = dist
            nearby.append(item)
    nearby.sort(key=lambda x: x["distance_km"])
    return nearby

@router.get("/alerts/{alert_id}")
def get_alert_by_id(alert_id: int = Path(..., description="Alert ID")):
    """Returns detailed alert record including temporal trajectory and recipient mapping."""
    alert = alert_engine.get_alert(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail=f"Alert #{alert_id} not found")
    return alert

@router.post("/alerts/test")
def create_test_alert(request: TestAlertRequest):
    """
    Creates a simulated DEMO alert for development and verification without requiring a satellite pass:
    1. Validates spatial coordinates and multi-temporal attributes
    2. Matches the nearest authorized DEMO recipient (Mahendra Kumar)
    3. Executes MockSmsProvider
    4. Records the notification in the audit log
    5. Returns the complete generated alert payload
    """
    try:
        result = alert_engine.generate_test_alert(request.model_dump())
        return result
    except Exception as e:
        logger.error(f"Failed to generate test alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/alerts/{alert_id}/acknowledge")
def acknowledge_alert(alert_id: int):
    """Marks an alert as ACKNOWLEDGED by an operator."""
    updated = alert_engine.update_alert_status(alert_id, "ACKNOWLEDGED")
    if not updated:
        raise HTTPException(status_code=404, detail=f"Alert #{alert_id} not found")
    return updated

@router.put("/alerts/{alert_id}/resolve")
def resolve_alert(alert_id: int):
    """Marks an alert as RESOLVED."""
    updated = alert_engine.update_alert_status(alert_id, "RESOLVED")
    if not updated:
        raise HTTPException(status_code=404, detail=f"Alert #{alert_id} not found")
    return updated

@router.post("/alerts/{alert_id}/send")
def retransmit_alert_sms(alert_id: int):
    """Manually re-dispatches SMS notification for an existing alert."""
    alert = alert_engine.get_alert(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail=f"Alert #{alert_id} not found")
    
    rec_obj = alert.get("recipient")
    if not rec_obj:
        raise HTTPException(status_code=400, detail="Cannot dispatch SMS: No recipient mapped to this alert.")
    
    rec = alert_engine.recipient_service.get_recipient(rec_obj["id"])
    if not rec:
        raise HTTPException(status_code=400, detail="Mapped recipient is no longer active or registered.")

    sms_res = alert_engine.sms_provider.send_sms(
        to_phone=rec["phone_number"],
        message=alert["message"],
        recipient_name=rec["name"],
        alert_id=alert_id
    )
    return {"status": "success", "sms_result": sms_res}

# =============================================================================
# RECIPIENT MANAGEMENT ENDPOINTS
# =============================================================================

@router.get("/alert-recipients")
def list_alert_recipients(active_only: bool = Query(False)):
    """Lists all registered authorized alert recipients."""
    return alert_engine.recipient_service.list_recipients(active_only=active_only)

@router.get("/alert-recipients/{rec_id}")
def get_alert_recipient(rec_id: int):
    """Retrieves single recipient profile."""
    rec = alert_engine.recipient_service.get_recipient(rec_id)
    if not rec:
        raise HTTPException(status_code=404, detail=f"Recipient #{rec_id} not found")
    return rec

@router.post("/alert-recipients")
def create_alert_recipient(req: CreateRecipientRequest):
    """Registers a new authorized recipient."""
    return alert_engine.recipient_service.register_recipient(
        name=req.name,
        role=req.role,
        phone_number=req.phoneNumber,
        area=req.area,
        latitude=req.latitude,
        longitude=req.longitude,
        alert_types=req.alertTypes,
        is_active=req.isActive,
        is_verified=req.isVerified,
        is_demo=False
    )

@router.put("/alert-recipients/{rec_id}")
def update_alert_recipient(rec_id: int, req: UpdateRecipientRequest):
    """Updates recipient details."""
    updates = {k: v for k, v in req.model_dump().items() if v is not None}
    updated = alert_engine.recipient_service.update_recipient(rec_id, updates)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Recipient #{rec_id} not found")
    return updated

@router.delete("/alert-recipients/{rec_id}")
def delete_alert_recipient(rec_id: int):
    """Deletes an authorized recipient."""
    success = alert_engine.recipient_service.delete_recipient(rec_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Recipient #{rec_id} not found")
    return {"success": True, "message": f"Recipient #{rec_id} deleted"}

# =============================================================================
# NOTIFICATION LOG ENDPOINTS
# =============================================================================

@router.get("/notifications")
def list_sms_notifications(limit: int = Query(50, ge=1, le=200)):
    """Retrieves audit trail of all generated / sent SMS messages."""
    return alert_engine.list_notifications(limit=limit)

@router.get("/notifications/{notif_id}")
def get_sms_notification(notif_id: int):
    """Retrieves specific SMS notification record."""
    notif = alert_engine.get_notification(notif_id)
    if not notif:
        raise HTTPException(status_code=404, detail=f"Notification #{notif_id} not found")
    return notif
