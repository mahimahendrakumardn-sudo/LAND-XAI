import math
from typing import Dict, Any, List, Tuple, Optional

def compute_pairwise_spectral_diff(
    obs1: Dict[str, Any],
    obs2: Dict[str, Any]
) -> Dict[str, float]:
    """
    Computes spectral differences and vector Euclidean distance between two observations.
    Positive delta means index value increased from obs1 to obs2.
    """
    indices = ["ndvi", "ndbi", "ndwi", "bsi", "evi", "mndwi"]
    diffs = {}
    sq_sum = 0.0

    for idx in indices:
        val1 = float(obs1.get(idx, 0.0))
        val2 = float(obs2.get(idx, 0.0))
        diff = round(val2 - val1, 4)
        diffs[f"delta_{idx}"] = diff
        sq_sum += diff * diff

    diffs["spectral_euclidean_distance"] = round(math.sqrt(sq_sum), 4)
    return diffs

def compute_temporal_spectral_trends(
    observations: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Analyzes multi-temporal spectral index trajectory over time.
    Calculates overall change, linear slope, and trend direction for key indices.
    """
    if len(observations) < 2:
        return {
            "net_ndvi_change": 0.0,
            "net_ndbi_change": 0.0,
            "net_ndwi_change": 0.0,
            "ndvi_trend": "stable",
            "ndbi_trend": "stable"
        }

    # Extract time steps and indices
    ndvis = [float(o.get("ndvi", 0.0)) for o in observations]
    ndbis = [float(o.get("ndbi", 0.0)) for o in observations]
    ndwis = [float(o.get("ndwi", 0.0)) for o in observations]

    n = len(observations)
    t = list(range(n))

    # Calculate simple linear slope: sum((t - mean_t) * (y - mean_y)) / sum((t - mean_t)^2)
    mean_t = sum(t) / n
    denom = sum((x - mean_t) ** 2 for x in t) or 1e-6

    def calc_slope(values):
        mean_y = sum(values) / n
        num = sum((t[i] - mean_t) * (values[i] - mean_y) for i in range(n))
        return num / denom

    slope_ndvi = round(calc_slope(ndvis), 4)
    slope_ndbi = round(calc_slope(ndbis), 4)
    slope_ndwi = round(calc_slope(ndwis), 4)

    net_ndvi = round(ndvis[-1] - ndvis[0], 4)
    net_ndbi = round(ndbis[-1] - ndbis[0], 4)
    net_ndwi = round(ndwis[-1] - ndwis[0], 4)

    # Determine trend label
    if slope_ndvi < -0.02 and slope_ndbi > 0.02:
        trend = "progressive_urbanization"
    elif slope_ndvi > 0.02:
        trend = "vegetation_greening"
    elif slope_ndwi < -0.03:
        trend = "water_loss"
    elif abs(net_ndvi) < 0.08 and abs(net_ndbi) < 0.08:
        trend = "structurally_stable"
    else:
        trend = "fluctuating"

    return {
        "net_ndvi_change": net_ndvi,
        "net_ndbi_change": net_ndbi,
        "net_ndwi_change": net_ndwi,
        "ndvi_slope_per_epoch": slope_ndvi,
        "ndbi_slope_per_epoch": slope_ndbi,
        "ndwi_slope_per_epoch": slope_ndwi,
        "overall_trend": trend
    }
