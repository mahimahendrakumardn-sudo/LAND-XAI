from typing import Dict, Any, List, Tuple
from app.services.change.change_types import get_ecological_severity
from app.services.change.spectral_diff import compute_temporal_spectral_trends, compute_pairwise_spectral_diff

def analyze_temporal_trajectory(
    location_id: str,
    observations: List[Dict[str, Any]],
    metadata: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Parses a multi-temporal observation sequence (e.g. 2022 to 2026),
    identifies state transitions, calculates persistence metrics, and categorizes
    the transformation into one of the 5 canonical types.
    """
    if not observations:
        return {"error": "Empty observation sequence"}

    meta = metadata or {}
    total_obs = len(observations)
    classes = [o.get("lulc") or o.get("predicted_class", "Unknown") for o in observations]
    dates = [o.get("date", "") for o in observations]
    confidences = [float(o.get("confidence", 0.8)) for o in observations]

    initial_class = classes[0]
    latest_class = classes[-1]
    is_net_change = (initial_class != latest_class)

    # 1. Identify discrete transitions
    transitions = []
    for i in range(len(classes) - 1):
        c1, c2 = classes[i], classes[i + 1]
        if c1 != c2:
            spec_diff = compute_pairwise_spectral_diff(observations[i], observations[i + 1])
            transitions.append({
                "from_index": i,
                "to_index": i + 1,
                "from_date": dates[i],
                "to_date": dates[i + 1],
                "from_class": c1,
                "to_class": c2,
                "transition_label": f"{c1} -> {c2}",
                "spectral_diff": spec_diff
            })

    transition_count = len(transitions)

    # 2. Check for seasonal oscillation (e.g. Cropland <-> Bare/Sparse land)
    is_seasonal = False
    unique_classes = set(classes)
    if not is_net_change and transition_count >= 2:
        if unique_classes.issubset({"Cropland", "Bare/Sparse land"}) or unique_classes.issubset({"Grassland", "Bare/Sparse land"}):
            is_seasonal = True

    # 3. Check for single-epoch ephemeral anomaly (A -> B -> A)
    is_anomalous = False
    if transition_count == 2 and not is_net_change:
        # Check if exactly one observation deviated
        deviations = [idx for idx, c in enumerate(classes) if c != initial_class]
        if len(deviations) == 1:
            is_anomalous = True

    # 4. Check for persistence and sudden vs gradual
    consecutive_latest = 0
    for c in reversed(classes):
        if c == latest_class:
            consecutive_latest += 1
        else:
            break

    # Determine Change Type & Persistence Level
    if transition_count == 0:
        change_type = "persistent" # stably persistent in current state
        persistence_level = "stable"
    elif is_seasonal:
        change_type = "seasonal"
        persistence_level = "seasonal"
    elif is_anomalous:
        change_type = "anomalous"
        persistence_level = "temporary"
    elif is_net_change:
        # Has permanent shift
        if consecutive_latest >= 3 and confidences[-1] >= 0.70:
            persistence_level = "persistent"
        elif consecutive_latest >= 2:
            persistence_level = "uncertain"
        else:
            persistence_level = "temporary"

        # Differentiate Sudden vs Gradual vs Persistent
        first_trans = transitions[0]
        step_diff = first_trans.get("spectral_diff", {})
        delta_ndvi = abs(step_diff.get("delta_ndvi", 0.0))
        delta_ndbi = abs(step_diff.get("delta_ndbi", 0.0))

        if transition_count == 1 and (delta_ndvi > 0.28 or delta_ndbi > 0.24):
            change_type = "sudden"
        elif transition_count > 1 and "Bare" in [t["to_class"] for t in transitions[:-1]]:
            change_type = "gradual" # intermediate bare soil clearing step
        elif persistence_level == "persistent":
            change_type = "persistent"
        else:
            change_type = "gradual"
    else:
        change_type = "anomalous"
        persistence_level = "uncertain"

    # 5. Ecological Severity & Confidence Calculation
    mean_confidence = round(sum(confidences) / len(confidences), 4)
    severity = get_ecological_severity(initial_class, latest_class) if is_net_change else 0.0

    # Boost severity if sudden conversion to built-up
    if change_type == "sudden" and latest_class == "Built-up":
        severity = min(1.0, severity + 0.10)

    # 6. Spectral Trend Analysis
    spectral_trends = compute_temporal_spectral_trends(observations)

    # 7. Build Step-by-Step Trajectory
    steps = []
    for idx, obs in enumerate(observations):
        steps.append({
            "step_index": idx,
            "date": obs.get("date"),
            "season": obs.get("season", "unknown"),
            "lulc_class": classes[idx],
            "confidence": confidences[idx],
            "ndvi": obs.get("ndvi"),
            "ndbi": obs.get("ndbi"),
            "ndwi": obs.get("ndwi")
        })

    return {
        "location_id": location_id,
        "location_name": meta.get("name", location_id),
        "zone": meta.get("zone", "General"),
        "coordinates": meta.get("coordinates", [77.5946, 12.9716]),
        "total_observations": total_obs,
        "temporal_range": f"{dates[0][:4]} - {dates[-1][:4]}",
        "initial_class": initial_class,
        "latest_class": latest_class,
        "net_change_detected": is_net_change,
        "change_type": change_type,
        "persistence_level": persistence_level,
        "transition_count": transition_count,
        "consecutive_latest_count": consecutive_latest,
        "mean_confidence": mean_confidence,
        "ecological_severity": round(severity, 3),
        "class_sequence": classes,
        "transitions": transitions,
        "spectral_trends": spectral_trends,
        "steps": steps
    }
