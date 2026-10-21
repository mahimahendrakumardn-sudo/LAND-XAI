import hashlib
import logging
import datetime
from typing import Dict, Any, List, Optional, Tuple

from app.config import settings
from app.services.sms.factory import get_sms_provider
from app.services.sms.templates import SmsTemplateEngine
from app.services.sms.base import SmsResult
from app.services.alerts.recipient_service import RecipientService, haversine_distance_km

logger = logging.getLogger(__name__)

class MultiTemporalAlertEngine:
    """
    Module 19 — Multi-Temporal Alert & SMS Notification System.
    Evaluates multi-temporal persistence evidence across observations,
    enforces configurable rule gating, prevents duplicate alerts,
    routes to nearest eligible registered recipients via Haversine distance,
    and dispatches SMS notifications.
    """

    def __init__(self, recipient_service: Optional[RecipientService] = None):
        self.recipient_service = recipient_service or RecipientService()
        self.sms_provider = get_sms_provider()
        self._alerts_db: Dict[int, Dict[str, Any]] = {}
        self._notifications_db: List[Dict[str, Any]] = []
        self._recipients_map_db: List[Dict[str, Any]] = []
        self._fingerprints: Dict[str, int] = {}  # fingerprint -> alert_id
        self._next_alert_id = 1001
        self._next_notif_id = 5001

        # Seed initial realistic multi-temporal historical alerts
        self._initialize_benchmark_alerts()

    def _generate_fingerprint(self, alert_type: str, lat: float, lon: float, start_date: str, end_date: str) -> str:
        """Computes deterministic hash for duplicate alert prevention."""
        raw = f"{alert_type.upper()}:{round(lat, 3)}:{round(lon, 3)}:{start_date}:{end_date}"
        return hashlib.sha256(raw.encode('utf-8')).hexdigest()[:16]

    def _initialize_benchmark_alerts(self):
        """Creates initial multi-temporal benchmark alerts for demonstration."""
        # 1. Benchmark Water Reduction: Bellandur Wetland Buffer
        self.create_multitemporal_alert(
            alert_type="WATER_BODY_REDUCTION",
            severity="HIGH",
            title="Persistent Water-Body Reduction Detected",
            location_name="Bellandur-Varthur Wetland Basin",
            latitude=12.9362,
            longitude=77.6741,
            affected_area_sqkm=1.85,
            observation_start="2022-04-15",
            observation_end="2026-11-20",
            confidence=0.89,
            persistence_count=4,
            observation_count=10,
            temporal_trajectory=[
                {"year": 2022, "state": "Water", "water_coverage_pct": 82.5},
                {"year": 2023, "state": "Water", "water_coverage_pct": 74.0},
                {"year": 2024, "state": "Reduced Water", "water_coverage_pct": 48.2},
                {"year": 2025, "state": "Reduced Water", "water_coverage_pct": 31.0},
                {"year": 2026, "state": "Further Reduced Water", "water_coverage_pct": 19.5}
            ],
            previous_class="Water",
            current_class="Bare/Sparse land"
        )

        # 2. Benchmark Urban Expansion: Whitefield ITPL Fringe
        self.create_multitemporal_alert(
            alert_type="URBAN_EXPANSION",
            severity="HIGH",
            title="Accelerated Built-Up Expansion Over Agricultural Land",
            location_name="Whitefield / ITPL Outskirts",
            latitude=12.9698,
            longitude=77.7499,
            affected_area_sqkm=3.40,
            observation_start="2022-04-15",
            observation_end="2026-11-20",
            confidence=0.92,
            persistence_count=4,
            observation_count=10,
            temporal_trajectory=[
                {"year": 2022, "state": "Cropland", "ndvi": 0.52},
                {"year": 2023, "state": "Cropland", "ndvi": 0.52},
                {"year": 2024, "state": "Bare/Sparse land", "ndvi": 0.22},
                {"year": 2025, "state": "Built-up", "ndvi": 0.12},
                {"year": 2026, "state": "Built-up", "ndvi": 0.12}
            ],
            previous_class="Cropland",
            current_class="Built-up"
        )

    def create_multitemporal_alert(
        self,
        alert_type: str,
        severity: str,
        title: str,
        location_name: str,
        latitude: float,
        longitude: float,
        affected_area_sqkm: float,
        observation_start: str,
        observation_end: str,
        confidence: float,
        persistence_count: int,
        observation_count: int,
        temporal_trajectory: Optional[List[Dict[str, Any]]] = None,
        previous_class: Optional[str] = None,
        current_class: Optional[str] = None,
        threshold_config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Executes multi-temporal evidence verification and alert generation workflow:
        1. Check multi-temporal rule gating (observation count, persistence, confidence)
        2. Duplicate alert prevention via fingerprinting
        3. Match nearest eligible registered recipient
        4. Render and dispatch SMS notification (Mock/Real)
        5. Store alert and notification history
        """
        min_conf = settings.min_alert_confidence or 0.70
        min_persistence = settings.min_persistence_count or 2

        # -------------------------------------------------------------
        # 1. Multi-Temporal Evidence Rule Gating
        # -------------------------------------------------------------
        if observation_count < 2:
            logger.warning(f"Alert rejected: Insufficient observation sequence ({observation_count} < 2).")
            return {"error": "Multi-temporal rules require at least 2 distinct observations to verify change."}

        if persistence_count < min_persistence:
            logger.warning(f"Alert rejected: Insufficient temporal persistence ({persistence_count} < {min_persistence}).")
            return {"error": f"Change is transient or seasonal; requires minimum persistence of {min_persistence} periods."}

        if confidence < min_conf:
            logger.warning(f"Alert rejected: Confidence ({confidence:.2f}) below threshold ({min_conf}).")
            return {"error": f"Calculated confidence ({confidence:.2f}) is below minimum threshold ({min_conf})."}

        # -------------------------------------------------------------
        # 2. Duplicate Alert Prevention
        # -------------------------------------------------------------
        fingerprint = self._generate_fingerprint(alert_type, latitude, longitude, observation_start, observation_end)
        if fingerprint in self._fingerprints:
            existing_id = self._fingerprints[fingerprint]
            logger.info(f"Duplicate alert detected for fingerprint {fingerprint}. Updating alert #{existing_id}.")
            existing_alert = self._alerts_db[existing_id]
            existing_alert["updated_at"] = datetime.datetime.utcnow().isoformat() + "Z"
            existing_alert["duplicate_detected"] = True
            return existing_alert

        alert_id = self._next_alert_id
        self._next_alert_id += 1

        # -------------------------------------------------------------
        # 3. Recipient Selection via Haversine Distance
        # -------------------------------------------------------------
        nearest_recipient, distance_km = self.recipient_service.find_nearest_eligible_recipient(
            alert_lat=latitude,
            alert_lon=longitude,
            alert_type=alert_type,
            max_radius_km=settings.max_alert_distance_km
        )

        # -------------------------------------------------------------
        # 4. Generate Message & Dispatch SMS
        # -------------------------------------------------------------
        template_data = {
            "location_name": location_name,
            "observation_start": observation_start,
            "observation_end": observation_end,
            "previous_class": previous_class or "Baseline Land",
            "current_class": current_class or "Transformed Land",
            "confidence": confidence,
            "affected_area": affected_area_sqkm
        }
        sms_text = SmsTemplateEngine.render(alert_type, template_data)

        notification_record = None
        sms_result = None

        if nearest_recipient:
            # Authorized recipient found
            sms_result = self.sms_provider.send_sms(
                to_phone=nearest_recipient["phone_number"],
                message=sms_text,
                recipient_name=nearest_recipient["name"],
                alert_id=alert_id
            )

            notif_id = self._next_notif_id
            self._next_notif_id += 1

            notification_record = {
                "id": notif_id,
                "alert_id": alert_id,
                "recipient_id": nearest_recipient["id"],
                "recipient_name": nearest_recipient["name"],
                "phone_number": nearest_recipient["phone_number"],
                "message": sms_text,
                "provider": sms_result.provider,
                "status": sms_result.status,
                "provider_message_id": sms_result.provider_message_id,
                "simulated": sms_result.simulated,
                "sent_at": sms_result.sent_at,
                "distance_km": distance_km
            }
            self._notifications_db.append(notification_record)

            self._recipients_map_db.append({
                "alert_id": alert_id,
                "recipient_id": nearest_recipient["id"],
                "distance_km": distance_km,
                "notification_status": sms_result.status,
                "sent_at": sms_result.sent_at,
                "provider_message_id": sms_result.provider_message_id
            })

            alert_status = "ACTIVE"
            notif_status = sms_result.status
        else:
            # No eligible recipient within distance radius
            alert_status = "RECIPIENT_NOT_FOUND"
            notif_status = "NO_RECIPIENT_AVAILABLE"
            logger.warning(f"No authorized recipient found for alert #{alert_id}. Stored as {alert_status}.")

        # -------------------------------------------------------------
        # 5. Store Alert Record
        # -------------------------------------------------------------
        alert_record = {
            "id": alert_id,
            "alert_type": alert_type.upper(),
            "severity": severity.upper(),
            "title": title,
            "message": sms_text,
            "location_name": location_name,
            "latitude": latitude,
            "longitude": longitude,
            "affected_area_sqkm": affected_area_sqkm,
            "observation_start": observation_start,
            "observation_end": observation_end,
            "confidence": round(confidence, 4),
            "persistence_count": persistence_count,
            "observation_count": observation_count,
            "temporal_trajectory": temporal_trajectory or [],
            "previous_class": previous_class,
            "current_class": current_class,
            "status": alert_status,
            "notification_status": notif_status,
            "fingerprint": fingerprint,
            "recipient": {
                "id": nearest_recipient["id"],
                "name": nearest_recipient["name"],
                "role": nearest_recipient["role"],
                "area": nearest_recipient["area"],
                "distance_km": distance_km
            } if nearest_recipient else None,
            "notification": notification_record,
            "created_at": datetime.datetime.utcnow().isoformat() + "Z",
            "updated_at": datetime.datetime.utcnow().isoformat() + "Z"
        }

        self._alerts_db[alert_id] = alert_record
        self._fingerprints[fingerprint] = alert_id

        return alert_record

    def generate_test_alert(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Creates a safe DEMO alert without requiring satellite scene ingestion.
        Demonstrates complete workflow from spatial coordinate to nearest recipient and mock SMS.
        """
        alert_type = request_data.get("alertType", "WATER_BODY_REDUCTION")
        severity = request_data.get("severity", "HIGH")
        lat = float(request_data.get("latitude", 12.9362))
        lon = float(request_data.get("longitude", 77.6741))
        affected_area = float(request_data.get("affectedArea", 1.85))
        obs_start = request_data.get("observationStart", "2023-01-01")
        obs_end = request_data.get("observationEnd", "2026-01-01")
        location_name = request_data.get("locationName", "Bengaluru Urban Test Site")

        title_map = {
            "WATER_BODY_REDUCTION": "Persistent Water-Body Reduction Detected",
            "VEGETATION_LOSS": "Significant Vegetation Canopy Loss Detected",
            "AGRICULTURE_CONVERSION": "Cropland Converted to Urban / Bare Land",
            "URBAN_EXPANSION": "Rapid Built-Up Expansion Observed",
            "HIGH_TRANSFORMATION_RISK": "High Vulnerability Transformation Risk"
        }
        title = title_map.get(alert_type.upper(), "Multi-Temporal Land Transformation Alert")

        trajectory = [
            {"year": 2023, "state": "Water" if "WATER" in alert_type else "Cropland"},
            {"year": 2024, "state": "Reduced Water" if "WATER" in alert_type else "Bare/Sparse land"},
            {"year": 2025, "state": "Reduced Water" if "WATER" in alert_type else "Built-up"},
            {"year": 2026, "state": "Further Reduced Water" if "WATER" in alert_type else "Built-up"}
        ]

        return self.create_multitemporal_alert(
            alert_type=alert_type,
            severity=severity,
            title=title,
            location_name=location_name,
            latitude=lat,
            longitude=lon,
            affected_area_sqkm=affected_area,
            observation_start=obs_start,
            observation_end=obs_end,
            confidence=0.88,
            persistence_count=3,
            observation_count=4,
            temporal_trajectory=trajectory,
            previous_class="Water" if "WATER" in alert_type else "Cropland",
            current_class="Bare/Sparse land" if "WATER" in alert_type else "Built-up"
        )

    def list_alerts(self, alert_type: Optional[str] = None, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Returns all alerts with optional type or status filter."""
        alerts = list(self._alerts_db.values())
        if alert_type:
            alerts = [a for a in alerts if a["alert_type"].upper() == alert_type.upper()]
        if status:
            alerts = [a for a in alerts if a["status"].upper() == status.upper()]
        return alerts

    def get_alert(self, alert_id: int) -> Optional[Dict[str, Any]]:
        """Retrieves single alert by ID."""
        return self._alerts_db.get(alert_id)

    def update_alert_status(self, alert_id: int, new_status: str) -> Optional[Dict[str, Any]]:
        """Updates alert status (e.g. ACKNOWLEDGED, RESOLVED)."""
        if alert_id in self._alerts_db:
            self._alerts_db[alert_id]["status"] = new_status.upper()
            self._alerts_db[alert_id]["updated_at"] = datetime.datetime.utcnow().isoformat() + "Z"
            return self._alerts_db[alert_id]
        return None

    def list_notifications(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Returns log of all simulated/dispatched SMS notifications."""
        return list(reversed(self._notifications_db))[:limit]

    def get_notification(self, notif_id: int) -> Optional[Dict[str, Any]]:
        """Retrieves SMS notification record by ID."""
        for n in self._notifications_db:
            if n["id"] == notif_id:
                return n
        return None

    def get_registered_recipients(self, active_only: bool = False) -> List[Dict[str, Any]]:
        """Returns registered alert recipients from recipient service."""
        return self.recipient_service.list_recipients(active_only=active_only)

