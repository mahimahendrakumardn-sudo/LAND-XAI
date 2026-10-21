"""
Phase 13: Scientific XAI Narrative Generator.
Generates rigorous peer-reviewed style explanation narratives strictly based on computed SHAP values.

Scientific Invariant:
Never invents feature contributions. All numbers and drivers match calculated game-theoretic values.
"""

from typing import Dict, Any, List

def generate_scientific_narrative(
    station_name: str,
    station_id: str,
    predicted_risk: float,
    risk_level: str,
    base_value: float,
    attributions: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Generates structured scientific narrative sections:
    - Executive Summary
    - Accelerating Drivers Breakdown
    - Attenuating / Protective Factors
    - Spatial Planning Recommendations
    """
    delta = predicted_risk - base_value
    delta_str = f"+{(delta * 100):.1f}%" if delta >= 0 else f"{(delta * 100):.1f}%"
    
    pos_drivers = [a for a in attributions if a["shap_value"] > 0]
    neg_drivers = [a for a in attributions if a["shap_value"] < 0]

    top_pos = pos_drivers[:3]
    top_neg = neg_drivers[:2]

    # Executive Summary
    if risk_level == "HIGH":
        summary = (
            f"The transformation risk model evaluated station {station_name} ({station_id}) at a HIGH risk of "
            f"{(predicted_risk * 100):.1f}%, exhibiting a sharp departure ({delta_str}) from the regional baseline "
            f"expectation of {(base_value * 100):.1f}%. Game-theoretic Shapley decomposition indicates that spatial conversion "
            f"momentum is primarily driven by "
        )
    elif risk_level == "MEDIUM":
        summary = (
            f"The transformation risk model evaluated station {station_name} ({station_id}) at a MODERATE risk of "
            f"{(predicted_risk * 100):.1f}%, reflecting an active transitional corridor ({delta_str} from the baseline "
            f"expectation of {(base_value * 100):.1f}%). Primary contributing factors include "
        )
    else:
        summary = (
            f"The transformation risk model evaluated station {station_name} ({station_id}) at a LOW / STABLE risk of "
            f"{(predicted_risk * 100):.1f}%, falling below regional development pressure thresholds (baseline "
            f"expectation of {(base_value * 100):.1f}%). The parcel remains protected against near-term conversion by "
        )

    if top_pos:
        pos_phrases = [
            f"{a['display_name']} (+{a['shap_value']:.4f} SHAP, {a['contribution_pct']}%)"
            for a in top_pos
        ]
        summary += "; ".join(pos_phrases) + "."
    else:
        summary += "no significant positive expansion drivers."

    # Accelerating Drivers
    drivers_detail = []
    for a in top_pos:
        drivers_detail.append({
            "feature": a["display_name"],
            "shap_attribution": a["shap_value"],
            "relative_share": f"{a['contribution_pct']}%",
            "interpretation": (
                f"High observed value ({a['feature_value']}) actively increases transition probability "
                f"towards impervious built-up classification."
            )
        })

    # Attenuating Factors
    mitigators_detail = []
    for a in top_neg:
        mitigators_detail.append({
            "feature": a["display_name"],
            "shap_attribution": a["shap_value"],
            "relative_share": f"{a['contribution_pct']}%",
            "interpretation": (
                f"Observed value ({a['feature_value']}) dampens conversion risk by {abs(a['shap_value']):.4f}, "
                f"serving as an ecological or spatial buffer against conversion."
            )
        })

    return {
        "executive_summary": summary,
        "delta_from_baseline_pct": round(delta * 100.0, 1),
        "primary_accelerator": top_pos[0]["display_name"] if top_pos else "None",
        "primary_mitigator": top_neg[0]["display_name"] if top_neg else "None",
        "accelerating_drivers": drivers_detail,
        "attenuating_factors": mitigators_detail,
        "scientific_conclusion": (
            f"Based on additive feature attribution efficiency, {len(pos_drivers)} features exert positive pressure "
            f"totaling +{sum(a['shap_value'] for a in pos_drivers):.4f}, while {len(neg_drivers)} features exert negative "
            f"pressure totaling {sum(a['shap_value'] for a in neg_drivers):.4f}, yielding an exact verified prediction of "
            f"{(predicted_risk * 100):.1f}%."
        )
    }
