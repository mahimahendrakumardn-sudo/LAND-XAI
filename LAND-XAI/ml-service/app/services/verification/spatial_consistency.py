import math
from typing import Dict, Any, List

def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometers using Haversine formula."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0)**2
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return R * c

def evaluate_spatial_neighborhood_consistency(
    target_unit_id: str,
    target_coords: List[float],
    target_change_detected: bool,
    target_latest_class: str,
    all_units: List[Dict[str, Any]],
    max_radius_km: float = 25.0
) -> Dict[str, Any]:
    """
    Evaluates neighborhood context using Tobler's First Law of Geography:
    Checks if surrounding spatial units within radius exhibit consistent transformation trends.
    """
    lon1, lat1 = target_coords[0], target_coords[1]
    neighbors = []

    for unit in all_units:
        u_id = unit.get("location_id")
        if u_id == target_unit_id:
            continue

        u_coords = unit.get("coordinates", [77.5946, 12.9716])
        dist = round(haversine_km(lat1, lon1, u_coords[1], u_coords[0]), 2)
        if dist <= max_radius_km:
            neighbors.append({
                "location_id": u_id,
                "name": unit.get("name") or unit.get("location_name"),
                "distance_km": dist,
                "latest_class": unit.get("latest_class") or unit.get("summary", {}).get("latest_state"),
                "net_change": unit.get("net_change_detected", False)
            })

    # Sort by distance
    neighbors.sort(key=lambda x: x["distance_km"])

    if not neighbors:
        return {
            "spatial_consistency_score": 0.85, # Default neutral if isolated
            "neighbor_count": 0,
            "neighbors_analyzed": [],
            "agreement_ratio": 1.0,
            "regional_context": "isolated_sampling_unit"
        }

    # Calculate agreement:
    # If target experienced change, do nearby units also show dynamic transition or similar class?
    agreed_neighbors = 0
    for n in neighbors:
        if target_change_detected:
            if n["net_change"] or n["latest_class"] == target_latest_class:
                agreed_neighbors += 1
        else:
            if not n["net_change"]:
                agreed_neighbors += 1

    ratio = round(agreed_neighbors / len(neighbors), 4)

    # Contextual interpretation
    if ratio >= 0.70:
        context = "strong_regional_clustering"
    elif ratio >= 0.40:
        context = "heterogeneous_periurban_mosaic"
    else:
        context = "localized_discrete_transformation"

    return {
        "spatial_consistency_score": ratio,
        "neighbor_count": len(neighbors),
        "neighbors_analyzed": neighbors[:4],
        "agreement_ratio": ratio,
        "regional_context": context
    }
