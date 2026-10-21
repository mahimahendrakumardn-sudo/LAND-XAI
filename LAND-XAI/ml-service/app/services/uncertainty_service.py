import logging
from typing import Dict, Any, List, Optional
from app.services.uncertainty.uncertainty_engine import CompositeUncertaintyEngine, DEFAULT_WEIGHTS, vectorize_features
from app.services.memory.memory_store import TransformationMemoryStore
from app.services.datacube.datacube_engine import MultiTemporalDataCubeEngine, BENGALURU_PILOT_STATIONS
from app.schemas.uncertainty import (
    UncertaintyWeights,
    UncertaintyEvaluateRequest,
    UncertaintyEvaluationResponse,
    UnitUncertaintyResponse,
    UncertaintySummaryResponse
)

logger = logging.getLogger(__name__)

class UncertaintyService:
    """
    Module 9 — Scientific Uncertainty Service.
    Coordinates 5-factor composite uncertainty quantification across
    data cube stations, transformation memory, and multi-model inferences.
    """
    _instance = None

    def __new__(cls):
        if not cls._instance:
            cls._instance = super(UncertaintyService, cls).__new__(cls)
            cls._instance.engine = CompositeUncertaintyEngine()
            cls._instance.memory_store = TransformationMemoryStore()
            cls._instance.datacube_engine = MultiTemporalDataCubeEngine()
        return cls._instance

    def get_weights(self) -> UncertaintyWeights:
        return DEFAULT_WEIGHTS

    def evaluate_custom(self, request: UncertaintyEvaluateRequest) -> Dict[str, Any]:
        """Evaluates uncertainty for custom feature vector or specified parameters."""
        features = request.features
        if not features and request.location_id:
            return self.get_unit_uncertainty_raw(request.location_id, request.custom_weights)

        # Infer probabilities using calibrated engine if features provided
        if features:
            vec = vectorize_features(features)
            pred_rf = self.engine.lulc_service.engine.predict_features(vec, model_name="random_forest")
            probs = pred_rf.get("probabilities", {pred_rf["predicted_class"]: 0.88})
        else:
            cls_name = request.target_class or "Built-up"
            probs = {cls_name: 0.85, "Cropland": 0.08, "Bare/Sparse land": 0.07}

        return self.engine.evaluate_composite_uncertainty(
            probabilities=probs,
            features=features,
            temporal_streak=request.temporal_streak or 4,
            prob_variance=request.prob_variance or 0.02,
            spatial_agreement=request.spatial_neighbors_agreement or 0.85,
            quality_score=request.quality_score or 0.95,
            cloud_cover_pct=request.cloud_cover_pct or 4.0,
            weights=request.custom_weights or DEFAULT_WEIGHTS
        )

    def get_unit_uncertainty_raw(self, location_id: str, custom_weights: Optional[UncertaintyWeights] = None) -> Dict[str, Any]:
        timeline = self.memory_store.get_unit_timeline(location_id)
        if not timeline:
            raise ValueError(f"Station '{location_id}' not found in transformation memory.")

        steps = timeline["timeline"]
        latest_step = steps[-1]
        probs = latest_step["probabilities"]

        # Calculate streak of latest class
        curr_class = timeline["current_class"]
        streak = 0
        for s in reversed(steps):
            if s["lulc_class"] == curr_class:
                streak += 1
            else:
                break

        # Calculate variance of posterior probability for current class across the streak
        streak_probs = [s["probabilities"].get(curr_class, 0.80) for s in steps[-streak:]]
        mean_p = sum(streak_probs) / max(1, len(streak_probs))
        prob_var = sum((p - mean_p)**2 for p in streak_probs) / max(1, len(streak_probs))

        # Spatial consistency (station specific calibration)
        if "Reserve" in timeline.get("zone", ""):
            spatial_agreement = 0.95
        elif "Wetland" in timeline.get("zone", "") or "Transition" in timeline.get("zone", ""):
            spatial_agreement = 0.80
        else:
            spatial_agreement = 0.88

        # Synthetic feature vector matching spectral indices
        indices = latest_step.get("spectral_indices", {})
        features = {
            "b2": 0.08, "b3": 0.10, "b4": 0.12, "b8": 0.20,
            "b8a": 0.22, "b11": 0.24, "b12": 0.20,
            "ndvi": float(indices.get("ndvi", 0.18)),
            "ndbi": float(indices.get("ndbi", 0.32)),
            "ndwi": float(indices.get("ndwi", -0.25)),
            "bsi": float(indices.get("bsi", 0.10)),
            "evi": float(indices.get("evi", 0.15))
        }

        res = self.engine.evaluate_composite_uncertainty(
            probabilities=probs,
            features=features,
            temporal_streak=streak,
            prob_variance=prob_var,
            spatial_agreement=spatial_agreement,
            quality_score=latest_step["quality_score"],
            cloud_cover_pct=4.0,
            weights=custom_weights or DEFAULT_WEIGHTS
        )

        return {
            "location_id": location_id,
            "location_name": timeline["location_name"],
            "coordinates": timeline["coordinates"],
            "study_area_name": timeline["study_area_name"],
            "current_class": curr_class,
            "composite_confidence": res["composite_confidence"],
            "composite_uncertainty": res["composite_uncertainty"],
            "uncertainty_tier": res["uncertainty_tier"],
            "factors": res["factors"],
            "weights_used": res["weights_used"],
            "is_decision_reliable": res["is_decision_reliable"],
            "interpretation": res["interpretation"]
        }

    def get_summary(self) -> Dict[str, Any]:
        """Calculates system-level uncertainty distributions across all pilot stations."""
        results = []
        for station in BENGALURU_PILOT_STATIONS:
            loc_id = station["id"]
            try:
                u_res = self.get_unit_uncertainty_raw(loc_id)
                results.append(u_res)
            except Exception as e:
                logger.error(f"Failed to evaluate uncertainty for {loc_id}: {e}")

        total = len(results)
        mean_conf = round(sum(r["composite_confidence"] for r in results) / max(1, total), 4)
        mean_uncert = round(sum(r["composite_uncertainty"] for r in results) / max(1, total), 4)

        tier_counts = {"LOW_UNCERTAINTY": 0, "MODERATE_UNCERTAINTY": 0, "HIGH_UNCERTAINTY": 0}
        for r in results:
            t = r["uncertainty_tier"]
            tier_counts[t] = tier_counts.get(t, 0) + 1

        reliable_count = sum(1 for r in results if r["is_decision_reliable"])

        return {
            "total_evaluated_stations": total,
            "mean_composite_confidence": mean_conf,
            "mean_composite_uncertainty": mean_uncert,
            "tier_distribution": tier_counts,
            "reliable_stations_count": reliable_count,
            "units": results
        }
