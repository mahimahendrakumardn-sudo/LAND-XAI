"""
Phase 14: Early Warning System Engine.
Implements multi-temporal threshold rule evaluation linking risk predictions (Phase 11)
and spatial hotspots (Phase 12) with Module 19 automated alert generation,
recipient distance routing, and SMS dispatch.
"""

import copy
import datetime
import hashlib
import logging
from typing import Dict, Any, List, Optional, Tuple

from app.services.alerts.alert_engine import MultiTemporalAlertEngine
from app.services.risk_service import RiskService
from app.services.hotspot_service import HotspotService

logger = logging.getLogger(__name__)


DEFAULT_RULES: Dict[str, Dict[str, Any]] = {
    "RULE-01-WETLAND": {
        "rule_id": "RULE-01-WETLAND",
        "name": "Critical Wetland & Lake Basin Buffer Encroachment",
        "description": "Detects high-risk land transformation within or directly buffering ecologically sensitive wetland and lake basins (e.g. Bellandur-Varthur).",
        "alert_type": "WATER_BODY_REDUCTION",
        "severity": "CRITICAL",
        "escalation_tier": "TIER_1_IMMEDIATE",
        "is_active": True,
        "thresholds": {
            "min_risk_score": 0.70,
            "min_persistence": 2,
            "min_confidence": 0.75,
            "wetland_proximity_threshold": 0.40,
            "min_affected_area_ha": 8.0,
        },
        "cooldown_days": 7,
    },
    "RULE-02-HOTSPOT-FRONTIER": {
        "rule_id": "RULE-02-HOTSPOT-FRONTIER",
        "name": "Active Emerging Hotspot Transformation Frontier",
        "description": "Detects emerging spatial density clusters with high transformation risk expanding into non-built peripheral land.",
        "alert_type": "URBAN_EXPANSION",
        "severity": "HIGH",
        "escalation_tier": "TIER_2_URGENT",
        "is_active": True,
        "thresholds": {
            "min_risk_score": 0.65,
            "min_persistence": 2,
            "min_confidence": 0.75,
            "min_hotspot_level": "MEDIUM",
            "min_affected_area_ha": 20.0,
        },
        "cooldown_days": 7,
    },
    "RULE-03-VEGETATION-LOSS": {
        "rule_id": "RULE-03-VEGETATION-LOSS",
        "name": "Accelerated Peri-Urban Canopy Degradation",
        "description": "Detects severe persistent degradation of tree canopy and green cover under adjacent developmental stress.",
        "alert_type": "VEGETATION_LOSS",
        "severity": "HIGH",
        "escalation_tier": "TIER_2_URGENT",
        "is_active": True,
        "thresholds": {
            "min_risk_score": 0.60,
            "min_persistence": 2,
            "min_confidence": 0.70,
            "vegetation_loss_trend_threshold": 0.50,
            "min_affected_area_ha": 12.0,
        },
        "cooldown_days": 7,
    },
    "RULE-04-AGRICULTURE-CONVERSION": {
        "rule_id": "RULE-04-AGRICULTURE-CONVERSION",
        "name": "Rapid Agricultural Land Conversion Corridor",
        "description": "Detects conversion of productive cropland into bare construction ground along major arterial infrastructure corridors.",
        "alert_type": "AGRICULTURE_CONVERSION",
        "severity": "HIGH",
        "escalation_tier": "TIER_2_URGENT",
        "is_active": True,
        "thresholds": {
            "min_risk_score": 0.68,
            "min_persistence": 2,
            "min_confidence": 0.75,
            "road_proximity_threshold": 0.60,
            "min_affected_area_ha": 15.0,
        },
        "cooldown_days": 7,
    },
    "RULE-05-HIGH-RISK-SURGE": {
        "rule_id": "RULE-05-HIGH-RISK-SURGE",
        "name": "Persistent High Transformation Risk Surge",
        "description": "Detects spatial locations where multi-model ensemble projects transformation risk >= 0.80 across extended temporal horizons.",
        "alert_type": "HIGH_TRANSFORMATION_RISK",
        "severity": "CRITICAL",
        "escalation_tier": "TIER_1_IMMEDIATE",
        "is_active": True,
        "thresholds": {
            "min_risk_score": 0.80,
            "min_persistence": 3,
            "min_confidence": 0.80,
            "min_affected_area_ha": 10.0,
        },
        "cooldown_days": 7,
    },
}


class EarlyWarningEngine:
    """
    Coordinates multi-temporal threshold rule evaluation, automated trigger generation,
    cooldown management, and Module 19 SMS dispatch.
    """

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(EarlyWarningEngine, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, alert_engine: Optional[MultiTemporalAlertEngine] = None):
        if self._initialized:
            return

        self.alert_engine = alert_engine or MultiTemporalAlertEngine()
        self.risk_service = RiskService()
        self.hotspot_service = HotspotService()

        self._rules: Dict[str, Dict[str, Any]] = copy.deepcopy(DEFAULT_RULES)
        self._triggers_db: List[Dict[str, Any]] = []
        self._last_trigger_timestamps: Dict[str, datetime.datetime] = {}  # key: (rule_id, target_id) -> timestamp
        self._next_trigger_seq = 1
        self._last_evaluation_time: Optional[str] = None

        self._seed_initial_triggers()
        self._initialized = True

    def _seed_initial_triggers(self):
        """Pre-seeds realistic initial early warning triggers from baseline monitoring."""
        now = datetime.datetime.utcnow() - datetime.timedelta(days=2)
        initial_triggers = [
            {
                "trigger_id": "TRG-2026-0001",
                "rule_id": "RULE-01-WETLAND",
                "rule_name": "Critical Wetland & Lake Basin Buffer Encroachment",
                "target_id": "BLR-BEL-007",
                "target_name": "Bellandur-Varthur Wetland Basin",
                "target_type": "STATION",
                "latitude": 12.9362,
                "longitude": 77.6741,
                "risk_score": 0.9133,
                "severity": "CRITICAL",
                "confidence": 0.89,
                "affected_area_ha": 18.5,
                "status": "ACTIVE",
                "alert_id": 1001,
                "notification_id": 5001,
                "recipient_id": 1,
                "recipient_name": "Mahendra Kumar",
                "phone_number": "CONFIGURED_LOCAL",
                "sms_status": "SIMULATED",
                "evidence_summary": "Station BLR-BEL-007 risk=0.913 >= threshold 0.70; wetland proximity=0.92; multi-epoch water loss verified.",
                "triggered_at": now.isoformat() + "Z",
            },
            {
                "trigger_id": "TRG-2026-0002",
                "rule_id": "RULE-02-HOTSPOT-FRONTIER",
                "rule_name": "Active Emerging Hotspot Transformation Frontier",
                "target_id": "HOT-BLR-001",
                "target_name": "Devanahalli Airport Corridor Hotspot",
                "target_type": "HOTSPOT",
                "latitude": 13.2450,
                "longitude": 77.7120,
                "risk_score": 0.7850,
                "severity": "HIGH",
                "confidence": 0.88,
                "affected_area_ha": 420.0,
                "status": "ACKNOWLEDGED",
                "alert_id": 1002,
                "notification_id": 5002,
                "recipient_id": 1,
                "recipient_name": "Mahendra Kumar",
                "phone_number": "CONFIGURED_LOCAL",
                "sms_status": "SIMULATED",
                "evidence_summary": "Active DBSCAN cluster HOT-BLR-001 with 14 transformation events; cluster risk=0.785 on peripheral agricultural land.",
                "triggered_at": (now - datetime.timedelta(days=1)).isoformat() + "Z",
            }
        ]
        self._triggers_db.extend(initial_triggers)
        for trg in initial_triggers:
            key = f"{trg['rule_id']}:{trg['target_id']}"
            self._last_trigger_timestamps[key] = now

    def get_rules(self) -> List[Dict[str, Any]]:
        """Returns all configured early warning rules."""
        return list(self._rules.values())

    def get_rule_by_id(self, rule_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves a specific rule by ID."""
        return self._rules.get(rule_id)

    def update_rule(self, rule_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Updates rule thresholds, activation status, or cooldown."""
        if rule_id not in self._rules:
            return None

        rule = self._rules[rule_id]
        if "is_active" in updates and updates["is_active"] is not None:
            rule["is_active"] = bool(updates["is_active"])

        if "cooldown_days" in updates and updates["cooldown_days"] is not None:
            rule["cooldown_days"] = max(1, int(updates["cooldown_days"]))

        if "severity" in updates and updates["severity"] is not None:
            rule["severity"] = str(updates["severity"]).upper()

        if "escalation_tier" in updates and updates["escalation_tier"] is not None:
            rule["escalation_tier"] = str(updates["escalation_tier"]).upper()

        if "thresholds" in updates and isinstance(updates["thresholds"], dict):
            for k, v in updates["thresholds"].items():
                if k in rule["thresholds"]:
                    rule["thresholds"][k] = float(v) if isinstance(v, (int, float)) else v

        logger.info(f"Updated early warning rule {rule_id}: active={rule['is_active']}, thresholds={rule['thresholds']}")
        return rule

    def reset_rules_to_default(self):
        """Resets all rules to factory defaults."""
        self._rules = copy.deepcopy(DEFAULT_RULES)

    def get_triggers(
        self,
        status: Optional[str] = None,
        severity: Optional[str] = None,
        rule_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Returns filtered list of early warning triggers."""
        results = self._triggers_db
        if status and status.upper() != "ALL":
            results = [t for t in results if t["status"] == status.upper()]
        if severity and severity.upper() != "ALL":
            results = [t for t in results if t["severity"] == severity.upper()]
        if rule_id and rule_id.upper() != "ALL":
            results = [t for t in results if t["rule_id"] == rule_id]

        # Return newest first
        return sorted(results, key=lambda x: x["triggered_at"], reverse=True)

    def acknowledge_trigger(self, trigger_id: str) -> Optional[Dict[str, Any]]:
        """Marks a trigger as ACKNOWLEDGED."""
        for t in self._triggers_db:
            if t["trigger_id"] == trigger_id:
                t["status"] = "ACKNOWLEDGED"
                return t
        return None

    def resolve_trigger(self, trigger_id: str) -> Optional[Dict[str, Any]]:
        """Marks a trigger as RESOLVED."""
        for t in self._triggers_db:
            if t["trigger_id"] == trigger_id:
                t["status"] = "RESOLVED"
                return t
        return None

    def get_metrics(self) -> Dict[str, Any]:
        """Calculates high-level early warning KPI metrics."""
        total_rules = len(self._rules)
        active_rules = sum(1 for r in self._rules.values() if r["is_active"])
        total_triggers = len(self._triggers_db)
        active_triggers = sum(1 for t in self._triggers_db if t["status"] == "ACTIVE")
        critical_triggers = sum(1 for t in self._triggers_db if t["severity"] == "CRITICAL" and t["status"] == "ACTIVE")
        total_area = round(sum(t.get("affected_area_ha", 0.0) for t in self._triggers_db if t["status"] == "ACTIVE"), 2)

        return {
            "total_rules": total_rules,
            "active_rules": active_rules,
            "total_historical_triggers": total_triggers,
            "active_triggers": active_triggers,
            "critical_triggers": critical_triggers,
            "total_area_under_warning_ha": total_area,
            "last_evaluation_time": self._last_evaluation_time or "2026-10-04T12:00:00Z"
        }

    # -------------------------------------------------------------------------
    # Evaluation Engine
    # -------------------------------------------------------------------------

    def evaluate_network(
        self,
        study_area: str = "Bengaluru Urban",
        horizon_years: int = 3,
        model_name: str = "ensemble",
        force_reevaluate: bool = False,
        send_sms: bool = True
    ) -> Dict[str, Any]:
        """
        Executes systematic scan of all monitoring stations and active spatial hotspots.
        Applies multi-temporal threshold rules, performs deduplication and cooldown checks,
        and generates alerts + SMS notifications via Module 19.
        """
        now = datetime.datetime.utcnow()
        self._last_evaluation_time = now.isoformat() + "Z"

        stations = self.risk_service.get_stations_risk(
            horizon_years=horizon_years,
            model_name=model_name
        )
        hotspots = self.hotspot_service.get_hotspots()

        new_triggers: List[Dict[str, Any]] = []
        deduplicated_count = 0
        alerts_generated = 0
        sms_dispatched = 0

        # 1. Evaluate Stations against Rules
        for station in stations:
            station_triggers = self._evaluate_station(
                station=station,
                force_reevaluate=force_reevaluate,
                send_sms=send_sms,
                now=now
            )
            for item in station_triggers:
                if item.get("deduplicated"):
                    deduplicated_count += 1
                else:
                    new_triggers.append(item["trigger"])
                    if item.get("alert_created"):
                        alerts_generated += 1
                    if item.get("sms_sent"):
                        sms_dispatched += 1

        # 2. Evaluate Hotspots against Rules
        for hotspot in hotspots:
            hotspot_triggers = self._evaluate_hotspot(
                hotspot=hotspot,
                force_reevaluate=force_reevaluate,
                send_sms=send_sms,
                now=now
            )
            for item in hotspot_triggers:
                if item.get("deduplicated"):
                    deduplicated_count += 1
                else:
                    new_triggers.append(item["trigger"])
                    if item.get("alert_created"):
                        alerts_generated += 1
                    if item.get("sms_sent"):
                        sms_dispatched += 1

        logger.info(
            f"Early Warning scan complete: {len(stations)} stations, {len(hotspots)} hotspots. "
            f"Triggers: {len(new_triggers)}, Deduplicated: {deduplicated_count}, Alerts: {alerts_generated}."
        )

        return {
            "evaluated_stations": len(stations),
            "evaluated_hotspots": len(hotspots),
            "total_active_rules": sum(1 for r in self._rules.values() if r["is_active"]),
            "new_triggers_count": len(new_triggers),
            "deduplicated_count": deduplicated_count,
            "alerts_generated": alerts_generated,
            "sms_dispatched": sms_dispatched,
            "triggers": new_triggers,
            "timestamp": self._last_evaluation_time
        }

    def _evaluate_station(
        self,
        station: Dict[str, Any],
        force_reevaluate: bool,
        send_sms: bool,
        now: datetime.datetime
    ) -> List[Dict[str, Any]]:
        """Evaluates a single station risk profile against all active station rules."""
        outcomes = []
        features = station.get("features", {})
        risk_score = float(station.get("risk_score", 0.0))
        station_id = station.get("station_id")
        station_name = station.get("station_name", station_id)
        coords = station.get("coordinates")
        if coords and len(coords) >= 2:
            lon = float(coords[0])
            lat = float(coords[1])
        else:
            lat = float(station.get("latitude") or 12.9716)
            lon = float(station.get("longitude") or 77.5946)
        confidence = float(station.get("confidence", 0.85))

        # -------------------------------------------------------------
        # Rule 1: Wetland & Lake Buffer Encroachment
        # -------------------------------------------------------------
        r1 = self._rules["RULE-01-WETLAND"]
        if r1["is_active"]:
            wetland_prox = features.get("water_buffer_proximity_score", 0.0)
            if (risk_score >= r1["thresholds"]["min_risk_score"] and
                wetland_prox >= r1["thresholds"]["wetland_proximity_threshold"]):
                outcome = self._process_trigger(
                    rule=r1,
                    target_id=station_id,
                    target_name=station_name,
                    target_type="STATION",
                    latitude=lat,
                    longitude=lon,
                    risk_score=risk_score,
                    confidence=confidence,
                    affected_area_ha=r1["thresholds"]["min_affected_area_ha"] * 1.5,
                    evidence=f"Station {station_id} in wetland buffer (prox={wetland_prox:.2f}) exhibits elevated risk ({risk_score:.3f} >= {r1['thresholds']['min_risk_score']}).",
                    previous_class="Water",
                    current_class=station.get("current_class", "Water"),
                    force_reevaluate=force_reevaluate,
                    send_sms=send_sms,
                    now=now
                )
                outcomes.append(outcome)

        # -------------------------------------------------------------
        # Rule 3: Accelerated Vegetation Loss
        # -------------------------------------------------------------
        r3 = self._rules["RULE-03-VEGETATION-LOSS"]
        if r3["is_active"]:
            veg_loss = features.get("vegetation_loss_trend", 0.0)
            if (risk_score >= r3["thresholds"]["min_risk_score"] and
                veg_loss >= r3["thresholds"]["vegetation_loss_trend_threshold"]):
                outcome = self._process_trigger(
                    rule=r3,
                    target_id=station_id,
                    target_name=station_name,
                    target_type="STATION",
                    latitude=lat,
                    longitude=lon,
                    risk_score=risk_score,
                    confidence=confidence,
                    affected_area_ha=r3["thresholds"]["min_affected_area_ha"] * 1.2,
                    evidence=f"Accelerated vegetation loss trend ({veg_loss:.2f} >= {r3['thresholds']['vegetation_loss_trend_threshold']}) and risk ({risk_score:.3f}).",
                    previous_class="Tree/Forest",
                    current_class="Bare/Sparse land",
                    force_reevaluate=force_reevaluate,
                    send_sms=send_sms,
                    now=now
                )
                outcomes.append(outcome)

        # -------------------------------------------------------------
        # Rule 4: Rapid Agricultural Conversion
        # -------------------------------------------------------------
        r4 = self._rules["RULE-04-AGRICULTURE-CONVERSION"]
        if r4["is_active"] and station.get("current_class") == "Cropland":
            road_prox = features.get("road_corridor_proximity_score", 0.0)
            if (risk_score >= r4["thresholds"]["min_risk_score"] and
                road_prox >= r4["thresholds"]["road_proximity_threshold"]):
                outcome = self._process_trigger(
                    rule=r4,
                    target_id=station_id,
                    target_name=station_name,
                    target_type="STATION",
                    latitude=lat,
                    longitude=lon,
                    risk_score=risk_score,
                    confidence=confidence,
                    affected_area_ha=r4["thresholds"]["min_affected_area_ha"] * 1.4,
                    evidence=f"Cropland conversion risk along corridor (road_prox={road_prox:.2f}, risk={risk_score:.3f}).",
                    previous_class="Cropland",
                    current_class="Built-up",
                    force_reevaluate=force_reevaluate,
                    send_sms=send_sms,
                    now=now
                )
                outcomes.append(outcome)

        # -------------------------------------------------------------
        # Rule 5: High Risk Surge
        # -------------------------------------------------------------
        r5 = self._rules["RULE-05-HIGH-RISK-SURGE"]
        if r5["is_active"]:
            if (risk_score >= r5["thresholds"]["min_risk_score"] and
                confidence >= r5["thresholds"]["min_confidence"]):
                outcome = self._process_trigger(
                    rule=r5,
                    target_id=station_id,
                    target_name=station_name,
                    target_type="STATION",
                    latitude=lat,
                    longitude=lon,
                    risk_score=risk_score,
                    confidence=confidence,
                    affected_area_ha=r5["thresholds"]["min_affected_area_ha"],
                    evidence=f"Critical transformation risk surge: ensemble probability {risk_score:.3f} >= {r5['thresholds']['min_risk_score']}.",
                    previous_class=station.get("current_class", "Cropland"),
                    current_class="Built-up",
                    force_reevaluate=force_reevaluate,
                    send_sms=send_sms,
                    now=now
                )
                outcomes.append(outcome)

        return outcomes

    def _evaluate_hotspot(
        self,
        hotspot: Dict[str, Any],
        force_reevaluate: bool,
        send_sms: bool,
        now: datetime.datetime
    ) -> List[Dict[str, Any]]:
        """Evaluates an active spatial hotspot cluster against Hotspot Frontier rule."""
        outcomes = []
        r2 = self._rules["RULE-02-HOTSPOT-FRONTIER"]
        if not r2["is_active"]:
            return outcomes

        avg_risk = hotspot.get("avg_risk_score", 0.0)
        level = hotspot.get("hotspot_level", "LOW")
        hotspot_id = hotspot.get("hotspot_id") or hotspot.get("hotspot_code")
        area_ha = float(hotspot.get("area_hectares", 50.0))
        geom = hotspot.get("geometry", {})
        coords = geom.get("coordinates", [])
        if coords and len(coords) > 0 and len(coords[0]) > 0:
            ring = coords[0]
            lon = float(sum(pt[0] for pt in ring) / len(ring))
            lat = float(sum(pt[1] for pt in ring) / len(ring))
        else:
            center = hotspot.get("center", {})
            lat = float(center.get("latitude") or 12.9716)
            lon = float(center.get("longitude") or 77.5946)

        min_level = r2["thresholds"]["min_hotspot_level"]
        level_order = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}
        is_level_eligible = level_order.get(level, 0) >= level_order.get(min_level, 2)

        if (avg_risk >= r2["thresholds"]["min_risk_score"] and
            is_level_eligible and
            area_ha >= r2["thresholds"]["min_affected_area_ha"]):

            outcome = self._process_trigger(
                rule=r2,
                target_id=hotspot_id,
                target_name=hotspot.get("name", f"Hotspot Cluster {hotspot_id}"),
                target_type="HOTSPOT",
                latitude=lat,
                longitude=lon,
                risk_score=avg_risk,
                confidence=0.88,
                affected_area_ha=area_ha,
                evidence=f"Active hotspot {hotspot_id} ({level}) exhibits cluster risk {avg_risk:.3f} across {area_ha:.1f} hectares.",
                previous_class="Cropland",
                current_class="Built-up",
                force_reevaluate=force_reevaluate,
                send_sms=send_sms,
                now=now
            )
            outcomes.append(outcome)

        return outcomes

    def _process_trigger(
        self,
        rule: Dict[str, Any],
        target_id: str,
        target_name: str,
        target_type: str,
        latitude: float,
        longitude: float,
        risk_score: float,
        confidence: float,
        affected_area_ha: float,
        evidence: str,
        previous_class: str,
        current_class: str,
        force_reevaluate: bool,
        send_sms: bool,
        now: datetime.datetime
    ) -> Dict[str, Any]:
        """
        Handles cooldown verification, trigger generation, and Module 19 dispatch.
        """
        latitude = float(latitude) if latitude is not None else 12.9716
        longitude = float(longitude) if longitude is not None else 77.5946
        risk_score = float(risk_score) if risk_score is not None else 0.0
        confidence = float(confidence) if confidence is not None else 0.85
        affected_area_ha = float(affected_area_ha) if affected_area_ha is not None else 10.0

        rule_id = rule["rule_id"]
        key = f"{rule_id}:{target_id}"

        # Cooldown check
        if not force_reevaluate and key in self._last_trigger_timestamps:
            last_ts = self._last_trigger_timestamps[key]
            delta_days = (now - last_ts).total_seconds() / 86400.0
            cooldown = rule.get("cooldown_days", 7)
            if delta_days < cooldown:
                logger.info(f"Trigger suppressed by cooldown for {key} ({delta_days:.1f}d < {cooldown}d).")
                return {"deduplicated": True, "key": key}

        # Create new trigger
        trigger_id = f"TRG-{now.year}-{self._next_trigger_seq:04d}"
        self._next_trigger_seq += 1

        alert_id = None
        notif_id = None
        recipient_id = None
        recipient_name = None
        phone_number = None
        sms_status = None
        alert_created = False
        sms_sent = False

        if send_sms:
            # Dispatch through Module 19 MultiTemporalAlertEngine
            affected_sqkm = round(affected_area_ha / 100.0, 3)
            alert_res = self.alert_engine.create_multitemporal_alert(
                alert_type=rule["alert_type"],
                severity=rule["severity"],
                title=f"Early Warning: {rule['name']}",
                location_name=target_name,
                latitude=latitude,
                longitude=longitude,
                affected_area_sqkm=affected_sqkm,
                observation_start="2022-04-15",
                observation_end="2026-11-20",
                confidence=confidence,
                persistence_count=rule["thresholds"].get("min_persistence", 2),
                observation_count=8,
                previous_class=previous_class,
                current_class=current_class,
                threshold_config={
                    "rule_id": rule_id,
                    "risk_score": risk_score,
                    "escalation_tier": rule["escalation_tier"]
                }
            )

            if "id" in alert_res:
                alert_id = alert_res["id"]
                alert_created = True
                rec = alert_res.get("recipient")
                if rec:
                    recipient_id = rec.get("id")
                    recipient_name = rec.get("name")
                notif = alert_res.get("notification")
                if notif:
                    notif_id = notif.get("id")
                    phone_number = notif.get("phone_number")
                sms_status = alert_res.get("notification_status") or "SIMULATED"
                sms_sent = bool(sms_status in ["SIMULATED", "SENT"])

        trigger_record = {
            "trigger_id": trigger_id,
            "rule_id": rule_id,
            "rule_name": rule["name"],
            "target_id": target_id,
            "target_name": target_name,
            "target_type": target_type,
            "latitude": round(latitude, 4),
            "longitude": round(longitude, 4),
            "risk_score": round(risk_score, 4),
            "severity": rule["severity"],
            "confidence": round(confidence, 4),
            "affected_area_ha": round(affected_area_ha, 2),
            "status": "ACTIVE",
            "alert_id": alert_id,
            "notification_id": notif_id,
            "recipient_id": recipient_id,
            "recipient_name": recipient_name,
            "phone_number": phone_number,
            "sms_status": sms_status,
            "evidence_summary": evidence,
            "triggered_at": now.isoformat() + "Z"
        }

        self._triggers_db.append(trigger_record)
        self._last_trigger_timestamps[key] = now

        return {
            "deduplicated": False,
            "trigger": trigger_record,
            "alert_created": alert_created,
            "sms_sent": sms_sent
        }

    def simulate_trigger(
        self,
        risk_score: float,
        station_id: Optional[str] = None,
        custom_location_name: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        current_class: Optional[str] = "Cropland",
        target_class: Optional[str] = "Built-up",
        rule_id: Optional[str] = None,
        send_sms: bool = True
    ) -> Dict[str, Any]:
        """
        On-demand simulation of early warning trigger for hypothetical scenario or station.
        Bypasses cooldown to allow immediate interactive testing and recipient SMS verification.
        """
        now = datetime.datetime.utcnow()
        selected_rule = self._rules.get(rule_id) if rule_id else None

        # Determine target properties
        if station_id:
            station = self.risk_service.get_station_risk(station_id)
            if not station:
                target_name = f"Station {station_id}"
                lat = latitude or 12.9716
                lon = longitude or 77.5946
            else:
                target_name = station["station_name"]
                coords = station.get("coordinates")
                if coords and len(coords) >= 2:
                    lon = float(coords[0])
                    lat = float(coords[1])
                else:
                    lat = float(station.get("latitude") or 12.9716)
                    lon = float(station.get("longitude") or 77.5946)
                current_class = station["current_class"]
        else:
            target_name = custom_location_name or "Custom Study Site"
            lat = latitude or 12.9716
            lon = longitude or 77.5946

        # Auto-select rule if none specified
        if not selected_rule:
            if "Wetland" in target_name or "Lake" in target_name or current_class == "Water":
                selected_rule = self._rules["RULE-01-WETLAND"]
            elif current_class in ["Tree/Forest", "Vegetation"]:
                selected_rule = self._rules["RULE-03-VEGETATION-LOSS"]
            elif current_class == "Cropland":
                selected_rule = self._rules["RULE-04-AGRICULTURE-CONVERSION"]
            else:
                selected_rule = self._rules["RULE-05-HIGH-RISK-SURGE"]

        outcome = self._process_trigger(
            rule=selected_rule,
            target_id=station_id or f"SIM-{hashlib.sha256(target_name.encode()).hexdigest()[:6]}",
            target_name=target_name,
            target_type="STATION" if station_id else "CUSTOM_SITE",
            latitude=lat,
            longitude=lon,
            risk_score=risk_score,
            confidence=0.91,
            affected_area_ha=selected_rule["thresholds"].get("min_affected_area_ha", 15.0) * 1.5,
            evidence=f"Simulated stress test: hypothetical risk {risk_score:.3f} evaluated against {selected_rule['name']}.",
            previous_class=current_class,
            current_class=target_class,
            force_reevaluate=True,  # Simulation always forces evaluation
            send_sms=send_sms,
            now=now
        )

        return {
            "simulation_status": "SUCCESS",
            "rule_applied": selected_rule["rule_id"],
            "rule_name": selected_rule["name"],
            "trigger": outcome["trigger"],
            "alert_created": outcome.get("alert_created", False),
            "sms_sent": outcome.get("sms_sent", False)
        }
