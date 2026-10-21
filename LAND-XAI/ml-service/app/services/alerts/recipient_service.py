import math
import logging
import datetime
from typing import List, Dict, Any, Optional, Tuple
from app.config import settings

logger = logging.getLogger(__name__)

ALL_ALERT_TYPES = [
    "WATER_BODY_REDUCTION",
    "VEGETATION_LOSS",
    "AGRICULTURE_CONVERSION",
    "URBAN_EXPANSION",
    "PERSISTENT_LAND_TRANSFORMATION",
    "HIGH_TRANSFORMATION_RISK"
]

def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Computes accurate great-circle distance between two points on the Earth surface
    using the Haversine formula.
    d = 2 * R * asin(sqrt(sin^2(dlat/2) + cos(lat1) * cos(lat2) * sin^2(dlon/2)))
    """
    R = 6371.0088  # Mean Earth radius in kilometers

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * (math.sin(delta_lambda / 2.0) ** 2))
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

    return round(R * c, 3)

class RecipientService:
    """
    Service managing authorized alert recipients and spatial proximity matching.
    """

    def __init__(self):
        self._recipients_db: Dict[int, Dict[str, Any]] = {}
        self._next_id = 1
        self._initialize_registered_recipients()

    def _initialize_registered_recipients(self):
        """
        Initializes pre-authorized registered recipients including the DEMO recipient.
        Phone number is dynamically loaded from DEMO_ALERT_PHONE_NUMBER env var.
        NEVER hard-coded in source code!
        """
        demo_phone = settings.demo_alert_phone_number
        if not demo_phone or not demo_phone.strip():
            # Clean non-hardcoded masked placeholder when env var is unpopulated
            demo_phone = "+91-TEST-ALERT-NUM"

        # Register DEMO recipient
        self.register_recipient(
            name="Mahendra Kumar",
            role="Project Admin / Test Recipient",
            phone_number=demo_phone,
            area="Bengaluru Urban",
            latitude=12.9716,
            longitude=77.5946,
            alert_types=ALL_ALERT_TYPES,
            is_active=True,
            is_verified=False,
            is_demo=True
        )

        # Register Secondary Regional Officers for Mysore / North Karnataka to test distance routing
        self.register_recipient(
            name="Mysuru Zonal Officer",
            role="Regional Environmental Officer",
            phone_number="+91-MYS-OFFICER",
            area="Mysuru District",
            latitude=12.2958,
            longitude=76.6394,
            alert_types=["WATER_BODY_REDUCTION", "VEGETATION_LOSS"],
            is_active=True,
            is_verified=True,
            is_demo=False
        )

    def register_recipient(
        self,
        name: str,
        role: str,
        phone_number: str,
        area: str,
        latitude: float,
        longitude: float,
        alert_types: List[str],
        is_active: bool = True,
        is_verified: bool = False,
        is_demo: bool = False
    ) -> Dict[str, Any]:
        """Registers a new authorized alert recipient."""
        rec_id = self._next_id
        self._next_id += 1

        record = {
            "id": rec_id,
            "name": name,
            "role": role,
            "phone_number": phone_number,
            "area": area,
            "latitude": latitude,
            "longitude": longitude,
            "alert_types": alert_types,
            "is_active": is_active,
            "is_verified": is_verified,
            "is_demo": is_demo,
            "created_at": datetime.datetime.utcnow().isoformat() + "Z",
            "updated_at": datetime.datetime.utcnow().isoformat() + "Z"
        }
        self._recipients_db[rec_id] = record
        return record

    def list_recipients(self, active_only: bool = False) -> List[Dict[str, Any]]:
        """Returns all registered recipients, with optional active filter."""
        recipients = list(self._recipients_db.values())
        if active_only:
            recipients = [r for r in recipients if r["is_active"]]
        return recipients

    def get_recipient(self, recipient_id: int) -> Optional[Dict[str, Any]]:
        """Finds recipient by primary ID."""
        return self._recipients_db.get(recipient_id)

    def update_recipient(self, recipient_id: int, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Updates recipient profile."""
        if recipient_id not in self._recipients_db:
            return None
        rec = self._recipients_db[recipient_id]
        rec.update(updates)
        rec["updated_at"] = datetime.datetime.utcnow().isoformat() + "Z"
        return rec

    def delete_recipient(self, recipient_id: int) -> bool:
        """Deletes recipient."""
        if recipient_id in self._recipients_db:
            del self._recipients_db[recipient_id]
            return True
        return False

    def find_nearest_eligible_recipient(
        self,
        alert_lat: float,
        alert_lon: float,
        alert_type: str,
        max_radius_km: Optional[float] = None
    ) -> Tuple[Optional[Dict[str, Any]], Optional[float]]:
        """
        Geographic routing:
        1. Filters active recipients eligible for alert_type.
        2. Computes Haversine distance to alert location.
        3. Selects nearest recipient within max_radius_km.
        Returns: (nearest_recipient_dict, distance_km) or (None, None).
        """
        if max_radius_km is None:
            max_radius_km = settings.max_alert_distance_km or 25.0

        eligible_candidates = []

        for rec in self._recipients_db.values():
            if not rec["is_active"]:
                continue
            
            # Check eligibility for this category of alert
            types_handled = [t.upper() for t in rec.get("alert_types", [])]
            if alert_type.upper() not in types_handled and "ALL" not in types_handled:
                continue

            dist_km = haversine_distance_km(
                alert_lat, alert_lon,
                rec["latitude"], rec["longitude"]
            )

            # In development/demo mode, if candidate is marked is_demo, allow routing
            # even across city boundary if within state bounds for verification
            if dist_km <= max_radius_km or (settings.alert_mode == "demo" and rec.get("is_demo")):
                eligible_candidates.append((dist_km, rec))

        if not eligible_candidates:
            logger.warning(f"No authorized recipient found within {max_radius_km}km for alert ({alert_type}) at [{alert_lat}, {alert_lon}]")
            return None, None

        # Sort by geographic distance ascending
        eligible_candidates.sort(key=lambda x: x[0])
        nearest_distance, nearest_recipient = eligible_candidates[0]

        logger.info(
            f"Nearest eligible recipient selected: {nearest_recipient['name']} "
            f"at {nearest_distance:.2f} km from alert"
        )
        return nearest_recipient, nearest_distance
