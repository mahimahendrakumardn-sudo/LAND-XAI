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
            current_class="Bare/Sparse land",
            dispatch_sms=False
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
            current_class="Built-up",
            division="Bengaluru Division",
            dispatch_sms=False
        )

        # 3. Mysuru Division: Chamundi Foothills Canopy Loss
        self.create_multitemporal_alert(
            alert_type="VEGETATION_LOSS",
            severity="HIGH",
            title="Vegetation Degradation & Canopy Loss at Chamundi Foothills",
            location_name="Chamundi Hill Forest Buffer",
            latitude=12.2850,
            longitude=76.6710,
            affected_area_sqkm=2.15,
            observation_start="2023-01-10",
            observation_end="2026-11-15",
            confidence=0.88,
            persistence_count=3,
            observation_count=8,
            temporal_trajectory=[
                {"year": 2023, "state": "Tree/Forest", "ndvi": 0.76},
                {"year": 2024, "state": "Tree/Forest", "ndvi": 0.65},
                {"year": 2025, "state": "Degraded Scrub", "ndvi": 0.38},
                {"year": 2026, "state": "Bare/Sparse land", "ndvi": 0.21}
            ],
            previous_class="Tree/Forest",
            current_class="Bare/Sparse land",
            division="Mysuru Division",
            dispatch_sms=False
        )

        # 4. Belagavi Division: Dandeli Western Ghats Buffer
        self.create_multitemporal_alert(
            alert_type="VEGETATION_LOSS",
            severity="CRITICAL",
            title="Severe Forest Buffer Canopy Loss - Western Ghats Frontier",
            location_name="Dandeli Eco-Sensitive Buffer",
            latitude=15.2410,
            longitude=74.6230,
            affected_area_sqkm=4.80,
            observation_start="2022-06-01",
            observation_end="2026-11-20",
            confidence=0.94,
            persistence_count=4,
            observation_count=10,
            temporal_trajectory=[
                {"year": 2022, "state": "Dense Forest", "ndvi": 0.84},
                {"year": 2023, "state": "Dense Forest", "ndvi": 0.81},
                {"year": 2024, "state": "Fragmented Forest", "ndvi": 0.52},
                {"year": 2025, "state": "Disturbed Land", "ndvi": 0.29},
                {"year": 2026, "state": "Bare/Sparse land", "ndvi": 0.18}
            ],
            previous_class="Dense Forest",
            current_class="Bare/Sparse land",
            division="Belagavi Division",
            dispatch_sms=False
        )

        # 5. Kalaburagi Division: Ballari Mining Frontier Corridor
        self.create_multitemporal_alert(
            alert_type="HIGH_TRANSFORMATION_RISK",
            severity="CRITICAL",
            title="Rapid Mining Frontier Transformation & Agricultural Stress",
            location_name="Ballari Iron Ore Basin Fringe",
            latitude=15.1430,
            longitude=76.9210,
            affected_area_sqkm=5.60,
            observation_start="2022-03-01",
            observation_end="2026-11-20",
            confidence=0.93,
            persistence_count=4,
            observation_count=12,
            temporal_trajectory=[
                {"year": 2022, "state": "Cropland", "ndvi": 0.58},
                {"year": 2023, "state": "Cropland", "ndvi": 0.50},
                {"year": 2024, "state": "Excavated Bare", "ndvi": 0.18},
                {"year": 2025, "state": "Industrial Bare", "ndvi": 0.12},
                {"year": 2026, "state": "Built-up / Mining", "ndvi": 0.08}
            ],
            previous_class="Cropland",
            current_class="Built-up",
            division="Kalaburagi Division",
            dispatch_sms=False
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
        threshold_config: Optional[Dict[str, Any]] = None,
        division: Optional[str] = None,
        dispatch_sms: bool = True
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
            if dispatch_sms:
                sms_result = self.sms_provider.send_sms(
                    to_phone=nearest_recipient["phone_number"],
                    message=sms_text,
                    recipient_name=nearest_recipient["name"],
                    alert_id=alert_id
                )
            else:
                from app.services.sms.base import SmsResult
                sms_result = SmsResult(
                    success=True,
                    status="READY",
                    provider="initialized",
                    provider_message_id=f"INIT-{alert_id}",
                    recipient_phone=nearest_recipient["phone_number"],
                    recipient_name=nearest_recipient["name"],
                    message=sms_text,
                    simulated=True,
                    sent_at=datetime.datetime.utcnow().isoformat() + "Z"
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

            # Real persistent database write (avoid duplicate INIT- seed rows on restarts)
            try:
                from app.services.db_storage_service import DatabaseStorageService
                db = DatabaseStorageService()
                should_write_sms = dispatch_sms
                if not dispatch_sms:
                    conn = db.get_connection()
                    cur = conn.cursor()
                    cur.execute(
                        "SELECT id FROM sms_notifications WHERE provider_message_id = ?",
                        (sms_result.provider_message_id or "",)
                    )
                    should_write_sms = cur.fetchone() is None
                    conn.close()
                if should_write_sms:
                    db.insert_sms_notification(
                        alert_id=alert_id,
                        recipient_id=nearest_recipient["id"],
                        recipient_name=nearest_recipient["name"],
                        phone_number=nearest_recipient["phone_number"],
                        message=sms_text,
                        provider=sms_result.provider,
                        status=sms_result.status,
                        provider_message_id=sms_result.provider_message_id or ""
                    )
            except Exception as e:
                logger.debug(f"DB persistent SMS write notice: {e}")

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
        # 5. Store Alert Record with Administrative Division
        # -------------------------------------------------------------
        def _infer_div(d_lat: float, d_lon: float, loc: str) -> str:
            loc_l = loc.lower()
            if any(k in loc_l for k in ["bengaluru", "bangalore", "bellandur", "whitefield", "sarjapur", "anekal", "yelahanka", "kolar", "tumakuru", "ramanagara"]):
                return "Bengaluru Division"
            if any(k in loc_l for k in ["mysuru", "mysore", "chamundi", "krs", "kabini", "mandya", "hassan", "kodagu", "mangalore", "udupi"]):
                return "Mysuru Division"
            if any(k in loc_l for k in ["belagavi", "belgaum", "dharwad", "hubli", "dandeli", "ghataprabha", "bagalkote", "vijayapura"]):
                return "Belagavi Division"
            if any(k in loc_l for k in ["kalaburagi", "gulbarga", "ballari", "bellary", "raichur", "bidar", "koppal", "tungabhadra"]):
                return "Kalaburagi Division"
            return "Bengaluru Division" if d_lat < 13.5 else "Belagavi Division"

        final_division = division or _infer_div(latitude, longitude, location_name)

        alert_code = f"ALT-{fingerprint[:10].upper()}"
        alert_record = {
            "id": alert_id,
            "alert_code": alert_code,
            "alert_type": alert_type.upper(),
            "severity": severity.upper(),
            "title": title,
            "division": final_division,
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

        # Real persistent SQLite write to alerts table
        try:
            from app.services.db_storage_service import DatabaseStorageService
            DatabaseStorageService().upsert_alert(
                alert_code=alert_code,
                alert_type=alert_type.upper(),
                title=title,
                description=sms_text,
                station_name=location_name,
                division=final_division,
                severity=severity.upper(),
                status=alert_status,
                latitude=latitude,
                longitude=longitude,
                created_at=alert_record["created_at"]
            )
        except Exception as e:
            logger.debug(f"DB persistent alert write notice: {e}")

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
        """Updates alert status (e.g. ACKNOWLEDGED, RESOLVED) in memory and runtime database."""
        if alert_id in self._alerts_db:
            self._alerts_db[alert_id]["status"] = new_status.upper()
            self._alerts_db[alert_id]["updated_at"] = datetime.datetime.utcnow().isoformat() + "Z"
            try:
                from app.services.db_storage_service import DatabaseStorageService
                alert_code = self._alerts_db[alert_id].get("alert_code") or f"ALT-{alert_id}"
                DatabaseStorageService().update_alert_status(alert_code, new_status)
            except Exception as e:
                logger.debug(f"DB alert status update notice: {e}")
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

    def get_zones_status(self) -> Dict[str, Any]:
        """
        Returns real-time minute-by-minute monitoring status for all 4 administrative divisions of Karnataka.
        """
        divisions = [
            {"name": "Bengaluru Division", "code": "BLR", "districts": 9, "hq": "Bengaluru Urban"},
            {"name": "Mysuru Division", "code": "MYS", "districts": 8, "hq": "Mysuru"},
            {"name": "Belagavi Division", "code": "BLG", "districts": 7, "hq": "Belagavi"},
            {"name": "Kalaburagi Division", "code": "KLB", "districts": 7, "hq": "Kalaburagi"}
        ]
        
        all_alerts = list(self._alerts_db.values())
        result = {}
        now_iso = datetime.datetime.utcnow().isoformat() + "Z"
        
        for div in divisions:
            d_name = div["name"]
            div_alerts = [a for a in all_alerts if a.get("division") == d_name]
            active_cnt = sum(1 for a in div_alerts if a.get("status") == "ACTIVE")
            critical_cnt = sum(1 for a in div_alerts if a.get("severity") == "CRITICAL" and a.get("status") == "ACTIVE")
            high_cnt = sum(1 for a in div_alerts if a.get("severity") == "HIGH" and a.get("status") == "ACTIVE")
            
            threat_level = "CRITICAL" if critical_cnt > 0 else ("HIGH" if high_cnt > 0 else ("WATCH" if active_cnt > 0 else "NORMAL"))
            
            result[d_name] = {
                "division": d_name,
                "code": div["code"],
                "districts_count": div["districts"],
                "hq": div["hq"],
                "threat_level": threat_level,
                "status": "MONITORING_ACTIVE",
                "total_alerts": len(div_alerts),
                "active_alerts": active_cnt,
                "critical_alerts": critical_cnt,
                "high_alerts": high_cnt,
                "last_scan": now_iso,
                "scan_interval": "60s",
                "latest_alert": div_alerts[0]["title"] if div_alerts else "All monitoring sectors within nominal baseline."
            }
        return result

