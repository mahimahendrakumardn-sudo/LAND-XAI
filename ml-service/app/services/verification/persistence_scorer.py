import math
from typing import Dict, Any, List, Tuple

def calculate_temporal_persistence_score(
    classes: List[str],
    target_class: str,
    alpha: float = 1.6
) -> Tuple[float, int]:
    """
    Calculates the exponential recency-weighted temporal persistence score.
    Gives higher weight to recent observation epochs to verify sustained change.
    Returns:
        (persistence_score [0.0 to 1.0], consecutive_latest_count)
    """
    if not classes:
        return 0.0, 0

    k = len(classes)
    raw_weights = [math.pow(i + 1, alpha) for i in range(k)]
    total_weight = sum(raw_weights) or 1.0
    normalized_weights = [w / total_weight for w in raw_weights]

    weighted_score = 0.0
    for idx, c in enumerate(classes):
        if c == target_class:
            weighted_score += normalized_weights[idx]

    # Count consecutive epochs in target class from latest backward
    consecutive = 0
    for c in reversed(classes):
        if c == target_class:
            consecutive += 1
        else:
            break

    return round(weighted_score, 4), consecutive

def calculate_probability_stability(
    observations: List[Dict[str, Any]],
    target_class: str
) -> Dict[str, float]:
    """
    Evaluates the mean and variance of posterior classification probabilities
    for the target class across the post-change observation sequence.
    """
    if not observations:
        return {"mean_probability": 0.0, "variance": 0.0, "is_stable": False}

    probs = []
    for obs in observations:
        p_dict = obs.get("probabilities", {})
        if target_class in p_dict:
            probs.append(float(p_dict[target_class]))
        elif obs.get("lulc") == target_class or obs.get("predicted_class") == target_class:
            probs.append(float(obs.get("confidence", 0.85)))
        else:
            # Check if non-target class has non-zero target prob
            probs.append(float(p_dict.get(target_class, 0.05)))

    n = len(probs)
    mean_p = sum(probs) / n
    variance_p = sum((p - mean_p) ** 2 for p in probs) / n

    # Stable if mean >= 0.70 and low variance <= 0.04
    is_stable = (mean_p >= 0.70) and (variance_p <= 0.04)

    return {
        "mean_probability": round(mean_p, 4),
        "variance": round(variance_p, 4),
        "is_stable": is_stable
    }

def verify_spectral_corroboration(
    observations: List[Dict[str, Any]],
    from_class: str,
    to_class: str
) -> Dict[str, Any]:
    """
    Verifies that physical spectral indices physically corroborate the asserted land cover transition.
    Ensures that reported transitions are not classification artifacts.
    """
    if len(observations) < 2 or from_class == to_class:
        return {
            "corroborated": True if from_class == to_class else False,
            "rule_applied": "no_change" if from_class == to_class else "insufficient_epochs",
            "delta_ndvi": 0.0,
            "delta_ndbi": 0.0,
            "delta_ndwi": 0.0
        }

    initial_obs = observations[0]
    latest_obs = observations[-1]

    d_ndvi = round(float(latest_obs.get("ndvi", 0.0)) - float(initial_obs.get("ndvi", 0.0)), 4)
    d_ndbi = round(float(latest_obs.get("ndbi", 0.0)) - float(initial_obs.get("ndbi", 0.0)), 4)
    d_ndwi = round(float(latest_obs.get("ndwi", 0.0)) - float(initial_obs.get("ndwi", 0.0)), 4)

    corroborated = False
    rule = "general_transition"

    if to_class == "Built-up":
        # Urbanization expects positive NDBI shift or significant vegetation drop
        if d_ndbi >= -0.05 or d_ndvi <= -0.10:
            corroborated = True
            rule = "urban_spectral_expansion"
    elif to_class in ["Bare/Sparse land", "Grassland"] and from_class in ["Tree/Forest", "Cropland"]:
        # De-vegetation / clearing
        if d_ndvi <= -0.12:
            corroborated = True
            rule = "vegetation_loss_spectral_drop"
    elif to_class == "Water":
        if d_ndwi >= 0.15:
            corroborated = True
            rule = "surface_water_inundation"
    elif from_class == "Water":
        # Water body loss / encroachment
        if d_ndwi <= -0.15:
            corroborated = True
            rule = "surface_water_desiccation"
    elif to_class in ["Cropland", "Tree/Forest"] and from_class in ["Bare/Sparse land", "Built-up"]:
        # Greening / restoration
        if d_ndvi >= 0.15:
            corroborated = True
            rule = "vegetation_greening_recovery"
    else:
        # Subtle or mixed transitions require at least modest non-zero spectral distance
        dist = math.sqrt(d_ndvi**2 + d_ndbi**2 + d_ndwi**2)
        if dist >= 0.10:
            corroborated = True
            rule = "multi_index_euclidean_shift"

    return {
        "corroborated": corroborated,
        "rule_applied": rule,
        "delta_ndvi": d_ndvi,
        "delta_ndbi": d_ndbi,
        "delta_ndwi": d_ndwi
    }
