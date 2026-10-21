import math
import logging
from typing import Dict, Any, List, Optional, Tuple

from app.services.lulc_service import LulcService
from app.services.lulc.constants import FEATURE_NAMES
from app.schemas.uncertainty import UncertaintyWeights, FactorBreakdown

logger = logging.getLogger(__name__)

DEFAULT_WEIGHTS = UncertaintyWeights(
    w_model=0.25,
    w_agreement=0.20,
    w_temporal=0.25,
    w_spatial=0.15,
    w_quality=0.15
)

def vectorize_features(features: Dict[str, float]) -> List[float]:
    """Maps feature dict with flexible aliases (e.g. b2 vs blue) to the 12-feature list."""
    key_alias = {
        "blue": ["blue", "b2", "b02"],
        "green": ["green", "b3", "b03"],
        "red": ["red", "b4", "b04"],
        "nir": ["nir", "b8", "b08"],
        "swir1": ["swir1", "b11"],
        "swir2": ["swir2", "b12"],
        "ndvi": ["ndvi"],
        "ndwi": ["ndwi"],
        "ndbi": ["ndbi"],
        "bsi": ["bsi"],
        "evi": ["evi"],
        "mndwi": ["mndwi"]
    }
    vec = []
    for fn in FEATURE_NAMES:
        val = 0.15
        for alias in key_alias.get(fn, [fn]):
            if alias in features:
                val = float(features[alias])
                break
        vec.append(val)
    return vec

class CompositeUncertaintyEngine:
    """
    Module 9 — Scientific Uncertainty Engine.
    Quantifies epistemic and aleatoric uncertainty in land transformation intelligence
    using a 5-factor composite formulation combining posterior probability entropy,
    multi-model architecture agreement, temporal sequence stability,
    spatial neighborhood consistency, and radiometric observation quality.
    """
    def __init__(self):
        self.lulc_service = LulcService()

    def compute_shannon_entropy(self, probabilities: Dict[str, float]) -> float:
        """
        Calculates normalized Shannon entropy H_n(p) in [0.0, 1.0] across LULC classes.
        H_n = - (1 / ln(K)) * sum(p_k * ln(p_k))
        """
        if not probabilities:
            return 1.0
        vals = [max(1e-12, float(v)) for v in probabilities.values()]
        k = len(vals)
        if k <= 1:
            return 0.0

        h = -sum(p * math.log(p) for p in vals)
        h_max = math.log(k)
        return min(1.0, max(0.0, round(h / h_max, 4)))

    def compute_model_confidence(self, probabilities: Dict[str, float]) -> Tuple[float, float]:
        """
        Calculates posterior probability confidence penalised by normalized entropy:
        C_model = p_max * (1.0 - 0.5 * H_n)
        Returns (C_model, H_n)
        """
        if not probabilities:
            return 0.50, 1.0
        p_max = max(probabilities.values())
        entropy = self.compute_shannon_entropy(probabilities)
        c_model = p_max * (1.0 - 0.5 * entropy)
        return round(min(1.0, max(0.0, c_model)), 4), entropy

    def compute_multi_model_agreement(self, features: Dict[str, float]) -> Tuple[float, Dict[str, str]]:
        """
        Evaluates consensus across calibrated Random Forest, XGBoost, and Prithvi-EO foundation representations.
        Returns (agreement_score, consensus_dict)
        """
        vec = vectorize_features(features)
        pred_rf = self.lulc_service.engine.predict_features(vec, model_name="random_forest")["predicted_class"]
        pred_xgb = self.lulc_service.engine.predict_features(vec, model_name="xgboost")["predicted_class"]
        pred_prithvi = self.lulc_service.engine.predict_features(vec, model_name="prithvi_eo")["predicted_class"]

        consensus = {
            "random_forest": pred_rf,
            "xgboost": pred_xgb,
            "prithvi_eo": pred_prithvi
        }

        preds = [pred_rf, pred_xgb, pred_prithvi]
        counts = {p: preds.count(p) for p in preds}
        max_agreement = max(counts.values())

        if max_agreement == 3:
            agreement_score = 1.0
        elif max_agreement == 2:
            agreement_score = 0.67
        else:
            agreement_score = 0.33

        return round(agreement_score, 4), consensus

    def compute_temporal_consistency(self, streak_length: int, probability_variance: float) -> float:
        """
        Scores temporal consistency:
        C_temp = min(1.0, 0.40 + 0.15 * streak) * max(0.20, 1.0 - 5.0 * var)
        """
        streak_factor = min(1.0, 0.40 + (0.15 * max(1, streak_length)))
        var_penalty = max(0.20, 1.0 - (5.0 * max(0.0, probability_variance)))
        return round(min(1.0, max(0.0, streak_factor * var_penalty)), 4)

    def compute_spatial_consistency(self, neighborhood_agreement: float) -> float:
        """Scores spatial consistency based on Tobler's First Law neighborhood agreement."""
        return round(min(1.0, max(0.0, float(neighborhood_agreement))), 4)

    def compute_observation_quality(self, quality_score: float, cloud_cover_pct: float) -> float:
        """
        Scores radiometric observation quality:
        C_qual = quality_score * (1.0 - cloud_cover / 100.0)
        """
        cloud_factor = max(0.0, 1.0 - (cloud_cover_pct / 100.0))
        return round(min(1.0, max(0.0, quality_score * cloud_factor)), 4)

    def evaluate_composite_uncertainty(
        self,
        probabilities: Dict[str, float],
        features: Optional[Dict[str, float]] = None,
        temporal_streak: int = 4,
        prob_variance: float = 0.02,
        spatial_agreement: float = 0.85,
        quality_score: float = 0.95,
        cloud_cover_pct: float = 4.0,
        weights: Optional[UncertaintyWeights] = None
    ) -> Dict[str, Any]:
        """
        Computes 5-factor composite confidence and uncertainty.
        C_composite = w1*C_model + w2*C_agree + w3*C_temp + w4*C_spat + w5*C_qual
        """
        w = weights or DEFAULT_WEIGHTS

        # Normalize weights to sum to 1.0
        w_sum = w.w_model + w.w_agreement + w.w_temporal + w.w_spatial + w.w_quality
        w1 = w.w_model / w_sum
        w2 = w.w_agreement / w_sum
        w3 = w.w_temporal / w_sum
        w4 = w.w_spatial / w_sum
        w5 = w.w_quality / w_sum

        # 1. Model Factor
        c_model, entropy = self.compute_model_confidence(probabilities)
        pred_class = max(probabilities.items(), key=lambda x: x[1])[0] if probabilities else "Unknown"

        # 2. Multi-Model Agreement Factor
        if features:
            c_agree, consensus = self.compute_multi_model_agreement(features)
        else:
            c_agree = 0.85
            consensus = {"random_forest": pred_class, "xgboost": pred_class, "prithvi_eo": pred_class}

        # 3. Temporal Factor
        c_temp = self.compute_temporal_consistency(temporal_streak, prob_variance)

        # 4. Spatial Factor
        c_spat = self.compute_spatial_consistency(spatial_agreement)

        # 5. Radiometric Quality Factor
        c_qual = self.compute_observation_quality(quality_score, cloud_cover_pct)

        # Composite Confidence
        c_composite = round((w1 * c_model) + (w2 * c_agree) + (w3 * c_temp) + (w4 * c_spat) + (w5 * c_qual), 4)
        c_composite = min(1.0, max(0.0, c_composite))
        u_composite = round(1.0 - c_composite, 4)

        # Determine Tier
        if c_composite >= 0.80:
            tier = "LOW_UNCERTAINTY"
            interp = "High certainty: robust multi-model consensus, sustained temporal streak, and clean radiometric quality."
        elif c_composite >= 0.65:
            tier = "MODERATE_UNCERTAINTY"
            interp = "Moderate certainty: suitable for monitoring; mild variance in temporal sequence or neighborhood support."
        else:
            tier = "HIGH_UNCERTAINTY"
            interp = "High uncertainty: significant class ambiguity, model disagreement, or atmospheric degradation."

        is_reliable = c_composite >= 0.70

        factors = FactorBreakdown(
            model_confidence=c_model,
            shannon_entropy=entropy,
            multi_model_agreement=c_agree,
            models_consensus=consensus,
            temporal_consistency=c_temp,
            temporal_streak=temporal_streak,
            probability_variance=round(prob_variance, 4),
            spatial_consistency=c_spat,
            spatial_neighbors_count=8,
            observation_quality=c_qual,
            cloud_cover_pct=cloud_cover_pct
        )

        return {
            "predicted_class": pred_class,
            "composite_confidence": c_composite,
            "composite_uncertainty": u_composite,
            "uncertainty_tier": tier,
            "factors": factors,
            "weights_used": UncertaintyWeights(w_model=w1, w_agreement=w2, w_temporal=w3, w_spatial=w4, w_quality=w5),
            "is_decision_reliable": is_reliable,
            "interpretation": interp
        }
