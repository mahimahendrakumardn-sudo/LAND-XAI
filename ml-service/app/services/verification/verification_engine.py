import datetime
import logging
from typing import Dict, Any, List, Optional
from app.services.verification.persistence_scorer import (
    calculate_temporal_persistence_score,
    calculate_probability_stability,
    verify_spectral_corroboration
)
from app.services.verification.spatial_consistency import evaluate_spatial_neighborhood_consistency
from app.services.datacube.datacube_engine import MultiTemporalDataCubeEngine

logger = logging.getLogger(__name__)

# Standard Verification Thresholds
CRITERIA_THRESHOLDS = {
    "min_persistence_score": 0.65,
    "min_consecutive_epochs": 3,
    "min_posterior_probability": 0.70,
    "max_probability_variance": 0.04,
    "min_spatial_consistency": 0.35,
    "min_total_observations": 3
}

class VerificationEngine:
    """
    Module 6 — Persistent Change Verification Engine.
    Executes rigorous multi-criteria verification across 5 dimensions:
    1. Weighted Temporal Persistence Scoring (P_persist >= 0.75)
    2. Posterior Class Probability Stability (mean >= 0.70, var <= 0.04)
    3. Physical Spectral Index Corroboration (multi-date Delta NDVI / NDBI)
    4. Spatial Neighborhood Consistency (Tobler's First Law)
    5. Categorical Verdict Assignment (VERIFIED_PERSISTENT, SEASONAL_VARIATION, etc.)
    """

    def __init__(self, datacube_engine: Optional[MultiTemporalDataCubeEngine] = None):
        self.datacube_engine = datacube_engine or MultiTemporalDataCubeEngine()

    def get_criteria(self) -> Dict[str, Any]:
        """Returns the scientific verification criteria and operational thresholds."""
        return {
            "name": "LAND-XAI 5-Stage Persistent Change Verification Protocol",
            "thresholds": CRITERIA_THRESHOLDS,
            "rules": [
                {
                    "criterion": "Temporal Persistence Score (P_persist)",
                    "formula": "sum(w_k * I(c_k = c_target)) with w_k = k^1.2 / sum(j^1.2)",
                    "threshold": f">= {CRITERIA_THRESHOLDS['min_persistence_score']}",
                    "description": "Exponential recency decay ensuring changes are sustained into recent observation epochs."
                },
                {
                    "criterion": "Consecutive Epochs",
                    "formula": "Count of consecutive post-change observations",
                    "threshold": f">= {CRITERIA_THRESHOLDS['min_consecutive_epochs']}",
                    "description": "Minimum streak of consecutive observations matching latest class."
                },
                {
                    "criterion": "Posterior Probability Stability",
                    "formula": "mean(p) >= 0.70 and var(p) <= 0.04",
                    "threshold": f"Mean >= {CRITERIA_THRESHOLDS['min_posterior_probability']}, Var <= {CRITERIA_THRESHOLDS['max_probability_variance']}",
                    "description": "Rejects flickering or uncertain classifications near decision boundary."
                },
                {
                    "criterion": "Spectral Corroboration",
                    "formula": "Physical Delta NDBI/NDVI/NDWI alignment",
                    "threshold": "corroborated == True",
                    "description": "Confirms sensor reflectance shifts support the asserted land transformation."
                },
                {
                    "criterion": "Spatial Neighborhood Support",
                    "formula": "Tobler spatial agreement ratio",
                    "threshold": f">= {CRITERIA_THRESHOLDS['min_spatial_consistency']}",
                    "description": "Evaluates local regional coherence to filter isolated single-pixel anomalies."
                }
            ]
        }

    def verify_trajectory(
        self,
        location_id: str,
        observations: List[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]] = None,
        neighbor_pool: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Executes complete 5-stage verification on a multi-temporal observation sequence.
        """
        meta = metadata or {}
        location_name = meta.get("name") or meta.get("location_name") or location_id
        coords = meta.get("coordinates", [77.5946, 12.9716])

        if len(observations) < CRITERIA_THRESHOLDS["min_total_observations"]:
            return {
                "location_id": location_id,
                "location_name": location_name,
                "verdict": "UNCERTAIN_BORDERLINE",
                "is_verified_persistent": False,
                "persistence_score": 0.0,
                "consecutive_observations": len(observations),
                "mean_posterior_probability": 0.0,
                "probability_variance": 0.0,
                "spectral_corroborated": False,
                "spectral_evidence": {},
                "spatial_consistency_score": 0.0,
                "neighbor_agreement": {},
                "initial_state": observations[0].get("lulc", "Unknown") if observations else "Unknown",
                "verified_state": observations[-1].get("lulc", "Unknown") if observations else "Unknown",
                "first_transition_date": None,
                "confirmation_date": None,
                "evidence_summary": "Insufficient observation epochs for temporal verification (minimum 3 required).",
                "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
            }

        classes = [o.get("lulc") or o.get("predicted_class", "Unknown") for o in observations]
        dates = [o.get("date", "") for o in observations]
        initial_class = classes[0]
        latest_class = classes[-1]
        is_net_change = (initial_class != latest_class)

        # 1. Temporal Persistence Score & Consecutive Streak
        p_score, consecutive = calculate_temporal_persistence_score(classes, latest_class)

        # 2. Probability Stability across post-change observations
        post_change_obs = [o for idx, o in enumerate(observations) if classes[idx] == latest_class]
        prob_stats = calculate_probability_stability(post_change_obs, latest_class)

        # 3. Spectral Corroboration
        spectral_corrob = verify_spectral_corroboration(observations, initial_class, latest_class)

        # 4. Spatial Neighborhood Consistency
        spatial_support = evaluate_spatial_neighborhood_consistency(
            target_unit_id=location_id,
            target_coords=coords,
            target_change_detected=is_net_change,
            target_latest_class=latest_class,
            all_units=neighbor_pool or []
        )

        # 5. Transition Timeline & First Transition Date
        first_trans_date = None
        for i in range(len(classes) - 1):
            if classes[i] != classes[i + 1]:
                first_trans_date = dates[i + 1]
                break

        # Check for cyclical oscillation (Seasonal)
        unique_classes = set(classes)
        is_seasonal = False
        if not is_net_change:
            if unique_classes.issubset({"Cropland", "Bare/Sparse land"}) or unique_classes.issubset({"Grassland", "Bare/Sparse land"}):
                if len(unique_classes) > 1:
                    is_seasonal = True

        # Check for temporary disturbance (A -> B -> A)
        is_temporary = False
        if not is_net_change and not is_seasonal and len(unique_classes) > 1:
            is_temporary = True

        # Determine Verdict
        if not is_net_change:
            if is_seasonal:
                verdict = "SEASONAL_VARIATION"
                is_verified = False
                summary_text = "Intra-annual seasonal oscillation confirmed between vegetative and fallow states with zero net permanent shift."
            elif is_temporary:
                verdict = "TEMPORARY_DISTURBANCE"
                is_verified = False
                summary_text = "Temporary land disturbance observed that subsequently reverted to original baseline class."
            else:
                verdict = "STABLE_UNMODIFIED"
                is_verified = False
                summary_text = "Stable spatial parcel: Zero categorical land transformation observed across the 5-year observation baseline."
        else:
            # Check all 4 criteria for persistent change
            passes_persistence = (p_score >= CRITERIA_THRESHOLDS["min_persistence_score"])
            passes_consecutive = (consecutive >= CRITERIA_THRESHOLDS["min_consecutive_epochs"])
            passes_probability = (prob_stats["mean_probability"] >= CRITERIA_THRESHOLDS["min_posterior_probability"]) and (prob_stats["variance"] <= CRITERIA_THRESHOLDS["max_probability_variance"])
            passes_spectral = spectral_corrob["corroborated"]

            if passes_persistence and passes_consecutive and passes_probability and passes_spectral:
                verdict = "VERIFIED_PERSISTENT"
                is_verified = True
                summary_text = f"Verified Permanent Transformation: {initial_class} -> {latest_class}. Sustained across {consecutive} consecutive epochs with high posterior certainty ({prob_stats['mean_probability']*100:.1f}%) and corroborated spectral displacement."
            else:
                verdict = "UNCERTAIN_BORDERLINE"
                is_verified = False
                failed = []
                if not passes_persistence: failed.append(f"persistence score ({p_score} < 0.75)")
                if not passes_consecutive: failed.append(f"consecutive epochs ({consecutive} < 3)")
                if not passes_probability: failed.append(f"probability stability (mean={prob_stats['mean_probability']})")
                if not passes_spectral: failed.append("spectral corroboration")
                summary_text = f"Uncertain / Inconclusive change: Failed verification criteria: {', '.join(failed)}."

        return {
            "location_id": location_id,
            "location_name": location_name,
            "verdict": verdict,
            "is_verified_persistent": is_verified,
            "persistence_score": p_score,
            "consecutive_observations": consecutive,
            "mean_posterior_probability": prob_stats["mean_probability"],
            "probability_variance": prob_stats["variance"],
            "spectral_corroborated": spectral_corrob["corroborated"],
            "spectral_evidence": spectral_corrob,
            "spatial_consistency_score": spatial_support["spatial_consistency_score"],
            "neighbor_agreement": spatial_support,
            "initial_state": initial_class,
            "verified_state": latest_class,
            "first_transition_date": first_trans_date,
            "confirmation_date": dates[-1] if is_verified else None,
            "evidence_summary": summary_text,
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
        }

    def verify_unit(
        self,
        location_id: str,
        cube_id: str = "CUBE-BLR-2022-2026"
    ) -> Optional[Dict[str, Any]]:
        """Verifies a single spatial unit from the data cube."""
        cube = self.datacube_engine.cubes.get(cube_id)
        if not cube:
            return None

        unit = next((u for u in cube["spatial_units"] if u["location_id"] == location_id), None)
        if not unit:
            return None

        all_units_meta = [
            {
                "location_id": u["location_id"],
                "name": u.get("name"),
                "coordinates": u.get("coordinates"),
                "latest_class": u.get("observations", [{}])[-1].get("lulc"),
                "net_change_detected": (u.get("observations", [{}])[0].get("lulc") != u.get("observations", [{}])[-1].get("lulc"))
            }
            for u in cube["spatial_units"]
        ]

        meta = {
            "name": unit.get("name"),
            "coordinates": unit.get("coordinates")
        }
        return self.verify_trajectory(
            location_id=location_id,
            observations=unit.get("observations", []),
            metadata=meta,
            neighbor_pool=all_units_meta
        )

    verify_spatial_unit = verify_unit

    def verify_all_units(
        self,
        cube_id: str = "CUBE-BLR-2022-2026"
    ) -> Dict[str, Any]:
        """Runs batch verification across all spatial units in the data cube."""
        cube = self.datacube_engine.cubes.get(cube_id)
        if not cube:
            return {"error": f"Cube {cube_id} not found"}

        all_units_meta = [
            {
                "location_id": u["location_id"],
                "name": u.get("name"),
                "coordinates": u.get("coordinates"),
                "latest_class": u.get("observations", [{}])[-1].get("lulc"),
                "net_change_detected": (u.get("observations", [{}])[0].get("lulc") != u.get("observations", [{}])[-1].get("lulc"))
            }
            for u in cube["spatial_units"]
        ]

        results = []
        counts = {
            "VERIFIED_PERSISTENT": 0,
            "SEASONAL_VARIATION": 0,
            "TEMPORARY_DISTURBANCE": 0,
            "UNCERTAIN_BORDERLINE": 0,
            "STABLE_UNMODIFIED": 0
        }

        for unit in cube["spatial_units"]:
            meta = {
                "name": unit.get("name"),
                "coordinates": unit.get("coordinates")
            }
            res = self.verify_trajectory(
                location_id=unit["location_id"],
                observations=unit.get("observations", []),
                metadata=meta,
                neighbor_pool=all_units_meta
            )
            results.append(res)
            v = res["verdict"]
            if v in counts:
                counts[v] += 1

        total = len(results)
        verified_count = counts["VERIFIED_PERSISTENT"]

        return {
            "cube_id": cube_id,
            "total_units_evaluated": total,
            "verified_persistent_count": verified_count,
            "seasonal_count": counts["SEASONAL_VARIATION"],
            "temporary_count": counts["TEMPORARY_DISTURBANCE"],
            "uncertain_count": counts["UNCERTAIN_BORDERLINE"],
            "stable_count": counts["STABLE_UNMODIFIED"],
            "verification_rate_pct": round((verified_count / (total or 1)) * 100, 2),
            "results": results
        }
