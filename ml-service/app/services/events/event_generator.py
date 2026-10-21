import threading
import datetime
from typing import Dict, Any, List, Optional
from app.services.change.change_types import get_ecological_severity

class EventCodeSequence:
    """Thread-safe sequential generator for standardized KRL-NNNNNN event codes."""
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(EventCodeSequence, cls).__new__(cls)
                    cls._instance._counter = 100
        return cls._instance

    def next_code(self) -> str:
        with self._lock:
            self._counter += 1
            return f"KRL-{self._counter:06d}"

code_generator = EventCodeSequence()

def build_event_from_verification(
    verification_data: Dict[str, Any],
    study_area_id: int = 2,
    study_area_name: str = "Bengaluru Urban",
    area_sqm: float = 250000.0,
    model_version_id: int = 1
) -> Dict[str, Any]:
    """
    Constructs a formal LAND-XAI Land Transformation Event from a Phase 6 verified qualification record.
    Assigns sequential KRL-NNNNNN code and calculates multi-factor composite confidence and severity.
    """
    event_code = code_generator.next_code()
    initial_class = verification_data.get("initial_state", "Unknown")
    verified_class = verification_data.get("verified_state", "Unknown")
    
    # 1. Composite Confidence Calculation
    # Combines mean posterior probability (40%), persistence score (35%), and spatial neighborhood support (25%)
    p_mean = float(verification_data.get("mean_posterior_probability", 0.80))
    p_persist = float(verification_data.get("persistence_score", 0.75))
    s_spatial = float(verification_data.get("spatial_consistency_score", 0.80))

    composite_confidence = round(
        (0.40 * p_mean) + (0.35 * p_persist) + (0.25 * s_spatial), 4
    )

    # 2. Ecological Severity Calculation
    base_severity = get_ecological_severity(initial_class, verified_class)
    # Boost slightly if area is large (> 200,000 sqm)
    area_multiplier = min(1.15, max(0.90, area_sqm / 200000.0))
    composite_severity = round(min(1.0, base_severity * area_multiplier), 4)

    # 3. Format Location Geometry (GeoJSON Point)
    coords = verification_data.get("neighbor_agreement", {}).get("coordinates") or [77.5946, 12.9716]
    geometry = {
        "type": "Point",
        "coordinates": coords
    }

    first_date = verification_data.get("first_transition_date") or "2023-04-15"
    conf_date = verification_data.get("confirmation_date") or datetime.date.today().isoformat()

    return {
        "event_code": event_code,
        "study_area_id": study_area_id,
        "study_area_name": study_area_name,
        "location_id": verification_data.get("location_id"),
        "location_name": verification_data.get("location_name"),
        "geometry": geometry,
        "coordinates": coords,
        "previous_class": initial_class,
        "current_class": verified_class,
        "trajectory": [initial_class, "Bare/Sparse land", verified_class],
        "change_type": "persistent",
        "persistence_level": "persistent",
        "first_detected_date": first_date,
        "confirmed_date": conf_date,
        "confidence": composite_confidence,
        "severity": composite_severity,
        "area_affected_sqm": area_sqm,
        "area_affected_hectares": round(area_sqm / 10000.0, 2),
        "spectral_evidence": verification_data.get("spectral_evidence", {}),
        "spatial_consistency": s_spatial,
        "observation_count": verification_data.get("consecutive_observations", 4),
        "model_version_id": model_version_id,
        "metadata": {
            "source_verdict": verification_data.get("verdict"),
            "evidence_summary": verification_data.get("evidence_summary"),
            "regional_context": verification_data.get("neighbor_agreement", {}).get("regional_context")
        },
        "created_at": datetime.datetime.utcnow().isoformat() + "Z",
        "updated_at": datetime.datetime.utcnow().isoformat() + "Z"
    }
