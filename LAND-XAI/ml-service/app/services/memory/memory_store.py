import math
import logging
import datetime
from typing import Dict, Any, List, Optional, Tuple
from app.services.datacube.datacube_engine import MultiTemporalDataCubeEngine
from app.services.events.event_store import EventStore

logger = logging.getLogger(__name__)

def calculate_haversine_distance(coord1: List[float], coord2: List[float]) -> float:
    """Calculates great-circle distance in kilometers using the Haversine formula."""
    lon1, lat1 = coord1
    lon2, lat2 = coord2
    R = 6371.0  # Earth radius in km

    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0)**2
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return round(R * c, 2)

def calculate_bearing_direction(coord1: List[float], coord2: List[float]) -> str:
    """Calculates compass heading direction (N, NE, E, SE, S, SW, W, NW) from coord1 to coord2."""
    lon1, lat1 = math.radians(coord1[0]), math.radians(coord1[1])
    lon2, lat2 = math.radians(coord2[0]), math.radians(coord2[1])

    d_lon = lon2 - lon1
    y = math.sin(d_lon) * math.cos(lat2)
    x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(d_lon)
    bearing = math.degrees(math.atan2(y, x))
    compass_bearing = (bearing + 360) % 360

    directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW", "N"]
    idx = int((compass_bearing + 22.5) // 45)
    return directions[idx]

class TransformationMemoryStore:
    """
    Central Append-Only Memory Ledger for Land Transformation Intelligence.
    Preserves all historical observations per spatial unit without overwrite.
    Tracks chronological trajectories, probability history, and neighboring events.
    """
    _instance = None

    def __new__(cls):
        if not cls._instance:
            cls._instance = super(TransformationMemoryStore, cls).__new__(cls)
            cls._instance._records: List[Dict[str, Any]] = []
            cls._instance._locations: Dict[str, Dict[str, Any]] = {}
            cls._instance._id_counter = 1000
            cls._instance._datacube_engine = MultiTemporalDataCubeEngine()
            cls._instance._event_store = EventStore()
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return
        self._seed_memory_from_datacube()
        self._initialized = True

    def _seed_memory_from_datacube(self):
        """Seeds transformation memory with multi-temporal sequences from benchmark data cube."""
        cube = self._datacube_engine.cubes.get("CUBE-BLR-2022-2026")
        if not cube:
            logger.warning("Default data cube CUBE-BLR-2022-2026 not found during memory seeding.")
            return

        for unit in cube.get("spatial_units", []):
            loc_id = unit["location_id"]
            self._locations[loc_id] = {
                "location_id": loc_id,
                "name": unit["name"],
                "zone": unit.get("zone", "Bengaluru Urban"),
                "study_area_id": 2,
                "study_area_name": "Bengaluru Urban",
                "coordinates": unit["coordinates"]
            }

            # Map matching event if registered
            matched_event = None
            for ev in self._event_store._events:
                if ev.get("location_id") == loc_id:
                    matched_event = ev
                    break

            for obs in unit.get("observations", []):
                self._id_counter += 1
                lulc_c = obs.get("lulc") or obs.get("lulc_class") or "Unknown"
                probs = obs.get("probabilities", {})
                q_score = 0.95
                if isinstance(obs.get("quality"), dict):
                    q_score = float(obs.get("quality", {}).get("quality_score", 0.95))
                elif "quality_score" in obs:
                    q_score = float(obs.get("quality_score", 0.95))

                conf = float(obs.get("confidence") or probs.get(lulc_c, 0.88))
                indices = obs.get("spectral_indices") or obs.get("indices", {})

                record = {
                    "id": self._id_counter,
                    "location_id": loc_id,
                    "study_area_id": 2,
                    "study_area_name": "Bengaluru Urban",
                    "coordinates": unit["coordinates"],
                    "observation_date": obs["date"],
                    "lulc_class": lulc_c,
                    "probabilities": probs,
                    "quality_score": round(q_score, 4),
                    "confidence": round(conf, 4),
                    "source": "sentinel2",
                    "change_event_id": matched_event["id"] if matched_event else None,
                    "event_code": matched_event["event_code"] if matched_event else None,
                    "spectral_indices": indices,
                    "season": obs.get("season", "general"),
                    "created_at": datetime.datetime.utcnow().isoformat() + "Z"
                }
                self._records.append(record)

        logger.info(f"Initialized TransformationMemoryStore with {len(self._records)} observation records across {len(self._locations)} spatial units.")

    def append_record(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Appends a new observation state to the historical memory.
        Enforces the foundational invariant: Historical states are NEVER overwritten.
        """
        loc_id = data["location_id"]
        obs_date = data["observation_date"]

        # Check for uniqueness of (location_id, observation_date)
        for existing in self._records:
            if existing["location_id"] == loc_id and existing["observation_date"] == obs_date:
                raise ValueError(
                    f"Historical memory record already exists for location '{loc_id}' on date '{obs_date}'. "
                    f"Overwriting historical observations is prohibited by system policy."
                )

        self._id_counter += 1
        coords = data.get("coordinates")
        if not coords and loc_id in self._locations:
            coords = self._locations[loc_id]["coordinates"]

        # Check if this location has an associated change event
        matched_event = None
        for ev in self._event_store._events:
            if ev.get("location_id") == loc_id:
                matched_event = ev
                break

        record = {
            "id": self._id_counter,
            "location_id": loc_id,
            "study_area_id": data.get("study_area_id", 2),
            "study_area_name": data.get("study_area_name", "Bengaluru Urban"),
            "coordinates": coords or [77.5946, 12.9716],
            "observation_date": obs_date,
            "lulc_class": data["lulc_class"],
            "probabilities": data.get("probabilities", {data["lulc_class"]: 0.90}),
            "quality_score": float(data.get("quality_score", 0.95)),
            "confidence": float(data.get("confidence", 0.88)),
            "source": data.get("source", "sentinel2"),
            "change_event_id": data.get("change_event_id") or (matched_event["id"] if matched_event else None),
            "event_code": matched_event["event_code"] if matched_event else None,
            "spectral_indices": data.get("spectral_indices", {}),
            "created_at": datetime.datetime.utcnow().isoformat() + "Z"
        }

        # Update or register location metadata
        if loc_id not in self._locations:
            self._locations[loc_id] = {
                "location_id": loc_id,
                "name": data.get("location_name", loc_id),
                "zone": data.get("zone", "Custom Observation Unit"),
                "study_area_id": record["study_area_id"],
                "study_area_name": record["study_area_name"],
                "coordinates": record["coordinates"]
            }

        self._records.append(record)
        # Sort records chronologically
        self._records.sort(key=lambda r: (r["location_id"], r["observation_date"]))
        logger.info(f"Appended memory record #{record['id']} for {loc_id} on {obs_date} ({record['lulc_class']})")
        return record

    def find_neighboring_events(self, coordinates: List[float], max_radius_km: float = 25.0) -> List[Dict[str, Any]]:
        """Identifies all transformation events within max_radius_km of given coordinates."""
        neighbors = []
        for ev in self._event_store._events:
            ev_coords = ev.get("coordinates")
            if not ev_coords and ev.get("geometry"):
                ev_coords = ev["geometry"].get("coordinates")
            if not ev_coords:
                continue

            dist = calculate_haversine_distance(coordinates, ev_coords)
            if dist <= max_radius_km:
                direction = calculate_bearing_direction(coordinates, ev_coords)
                neighbors.append({
                    "event_code": ev.get("event_code"),
                    "location_id": ev.get("location_id"),
                    "location_name": ev.get("location_name"),
                    "distance_km": dist,
                    "direction": direction,
                    "transition": f"{ev.get('previous_class')} -> {ev.get('current_class')}",
                    "change_type": ev.get("change_type", "persistent"),
                    "severity": float(ev.get("severity", 0.70)),
                    "confirmed_date": ev.get("confirmed_date")
                })

        neighbors.sort(key=lambda n: n["distance_km"])
        return neighbors

    def get_unit_timeline(self, location_id: str) -> Optional[Dict[str, Any]]:
        """Constructs full chronological memory sequence and temporal stability metrics for a spatial unit."""
        loc_records = [r for r in self._records if r["location_id"] == location_id]
        if not loc_records:
            return None

        loc_records.sort(key=lambda r: r["observation_date"])
        loc_meta = self._locations.get(location_id, {
            "name": location_id,
            "zone": "Bengaluru Urban",
            "study_area_id": 2,
            "study_area_name": "Bengaluru Urban",
            "coordinates": loc_records[0]["coordinates"]
        })

        coords = loc_meta["coordinates"]
        classes = [r["lulc_class"] for r in loc_records]
        initial_class = classes[0]
        current_class = classes[-1]
        is_transformed = initial_class != current_class

        # Class prevalence distribution (%)
        total_obs = len(classes)
        prevalence = {}
        for c in classes:
            prevalence[c] = round((classes.count(c) / total_obs) * 100.0, 1)

        # Transitions count
        transitions = 0
        for i in range(1, len(classes)):
            if classes[i] != classes[i-1]:
                transitions += 1

        # Persistence duration in days of the current streak
        streak_start_date = loc_records[-1]["observation_date"]
        for r in reversed(loc_records):
            if r["lulc_class"] == current_class:
                streak_start_date = r["observation_date"]
            else:
                break

        try:
            d_start = datetime.date.fromisoformat(streak_start_date)
            d_end = datetime.date.fromisoformat(loc_records[-1]["observation_date"])
            persistence_days = max(1, (d_end - d_start).days)
        except Exception:
            persistence_days = 365

        # Neighboring events
        neighbors = self.find_neighboring_events(coords, max_radius_km=30.0)

        # Format timeline steps
        timeline_steps = []
        for r in loc_records:
            timeline_steps.append({
                "date": r["observation_date"],
                "season": r.get("season", "general"),
                "lulc_class": r["lulc_class"],
                "confidence": r["confidence"],
                "quality_score": r["quality_score"],
                "probabilities": r.get("probabilities", {}),
                "spectral_indices": r.get("spectral_indices", {})
            })

        return {
            "location_id": location_id,
            "location_name": loc_meta.get("name", location_id),
            "zone": loc_meta.get("zone", "Bengaluru Urban"),
            "coordinates": coords,
            "study_area_id": loc_meta.get("study_area_id", 2),
            "study_area_name": loc_meta.get("study_area_name", "Bengaluru Urban"),
            "total_observations": total_obs,
            "first_observed_date": loc_records[0]["observation_date"],
            "latest_observed_date": loc_records[-1]["observation_date"],
            "current_class": current_class,
            "initial_class": initial_class,
            "is_transformed": is_transformed,
            "persistence_days": persistence_days,
            "class_prevalence": prevalence,
            "transitions_count": transitions,
            "trajectory": classes,
            "timeline": timeline_steps,
            "neighboring_events": neighbors
        }

    def query_memory(
        self,
        location_id: Optional[str] = None,
        lulc_class: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        min_confidence: Optional[float] = None,
        has_event: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[int, List[Dict[str, Any]]]:
        """Queries memory records with multi-attribute filtering."""
        filtered = self._records

        if location_id:
            filtered = [r for r in filtered if r["location_id"] == location_id]
        if lulc_class and lulc_class != "ALL":
            filtered = [r for r in filtered if r["lulc_class"] == lulc_class]
        if start_date:
            filtered = [r for r in filtered if r["observation_date"] >= start_date]
        if end_date:
            filtered = [r for r in filtered if r["observation_date"] <= end_date]
        if min_confidence is not None:
            filtered = [r for r in filtered if r["confidence"] >= min_confidence]
        if has_event is True:
            filtered = [r for r in filtered if r.get("change_event_id") is not None]
        elif has_event is False:
            filtered = [r for r in filtered if r.get("change_event_id") is None]

        total = len(filtered)
        paged = filtered[offset: offset + limit]
        return total, paged

    def get_stats(self) -> Dict[str, Any]:
        """Calculates system-wide transformation memory metrics."""
        total_records = len(self._records)
        unique_locs = len(self._locations)

        dates = [r["observation_date"] for r in self._records]
        min_date = min(dates) if dates else "2022-01-01"
        max_date = max(dates) if dates else "2026-12-31"

        overall_counts = {}
        for r in self._records:
            c = r["lulc_class"]
            overall_counts[c] = overall_counts.get(c, 0) + 1

        # Latest observations per location
        latest_counts = {}
        total_transitions = 0
        locs_with_events = set()

        for loc_id in self._locations:
            loc_recs = [r for r in self._records if r["location_id"] == loc_id]
            if not loc_recs:
                continue
            loc_recs.sort(key=lambda r: r["observation_date"])
            latest_c = loc_recs[-1]["lulc_class"]
            latest_counts[latest_c] = latest_counts.get(latest_c, 0) + 1

            # Count transitions
            for i in range(1, len(loc_recs)):
                if loc_recs[i]["lulc_class"] != loc_recs[i-1]["lulc_class"]:
                    total_transitions += 1

            if any(r.get("change_event_id") is not None for r in loc_recs):
                locs_with_events.add(loc_id)

        return {
            "total_records": total_records,
            "unique_locations": unique_locs,
            "date_range": {"earliest": min_date, "latest": max_date},
            "class_distribution_overall": overall_counts,
            "class_distribution_latest": latest_counts,
            "total_transitions_logged": total_transitions,
            "locations_with_events_count": len(locs_with_events)
        }
