"""
Phase 11: Core Future Transformation Risk Engine.
Manages feature extraction, multi-model evaluation (Random Forest, XGBoost, Consensus),
calibrated risk scoring, scientific risk tiers, and multi-horizon projections.
"""

import math
import logging
import datetime
import numpy as np
from typing import Dict, Any, List, Optional, Tuple

from app.services.risk.constants import (
    RISK_FEATURE_NAMES,
    RISK_FEATURE_METADATA,
    CLASS_BASELINE_VULNERABILITY,
    RISK_TIERS,
    BENGALURU_ROAD_CORRIDORS,
    BENGALURU_SENSITIVE_WATER_BODIES
)
from app.services.risk.risk_dataset import generate_risk_training_data
from app.services.risk.models.rf_risk_model import RandomForestRiskModel
from app.services.risk.models.xgb_risk_model import XGBoostRiskModel

logger = logging.getLogger(__name__)

def haversine_distance(coord1: List[float], coord2: List[float]) -> float:
    """Calculates great-circle distance in km between [lon1, lat1] and [lon2, lat2]."""
    lon1, lat1 = coord1
    lon2, lat2 = coord2
    R = 6371.0  # Earth radius in km

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2.0) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return R * c

class RiskEngine:
    def __init__(self):
        self.models: Dict[str, Any] = {
            "random_forest": RandomForestRiskModel(),
            "xgboost": XGBoostRiskModel()
        }
        self.feature_names = RISK_FEATURE_NAMES
        self.feature_metadata = RISK_FEATURE_METADATA
        self._train_and_calibrate()

    def _train_and_calibrate(self):
        """Calibrates both risk models on the synthesized Karnataka peri-urban dataset."""
        logger.info("Calibrating Transformation Risk Predictors (RF & XGBoost)...")
        X_train, X_val, y_train, y_val = generate_risk_training_data(n_samples=1200, random_state=42)

        for name, model in self.models.items():
            model.fit(X_train, y_train)
            metrics = model.evaluate(X_val, y_val)
            logger.info(f"Risk Model [{name}] calibrated: AUC={metrics['roc_auc']}, F1={metrics['f1_score']}, Acc={metrics['accuracy']}")

    def get_models_info(self) -> List[Dict[str, Any]]:
        """Returns registration and validation metrics for both risk models."""
        info = []
        for name, model in self.models.items():
            info.append({
                "model_name": name,
                "version": model.version,
                "is_trained": model.is_trained,
                "metrics": model.metrics,
                "feature_importances": model.get_feature_importances()
            })
        return info

    def get_features_info(self) -> List[Dict[str, Any]]:
        """Returns standardized risk features metadata."""
        return [
            {
                "name": name,
                **self.feature_metadata[name]
            }
            for name in self.feature_names
        ]

    def extract_station_features(
        self, 
        station_data: Dict[str, Any],
        evaluation_year: Optional[int] = None
    ) -> Tuple[np.ndarray, Dict[str, float]]:
        """
        Dynamically extracts the 8 risk features from station observations and spatial topology.
        """
        coords = station_data.get("coordinates", [77.5946, 12.9716])
        observations = station_data.get("observations", [])
        if evaluation_year:
            observations = [o for o in observations if o.get("year", 9999) <= evaluation_year] or observations

        loc_id = station_data.get("location_id", "")
        zone = station_data.get("zone", "")

        # 1. Road Corridor Proximity (exponential decay)
        min_road_dist = min(
            haversine_distance(coords, corridor["coords"])
            for corridor in BENGALURU_ROAD_CORRIDORS
        )
        road_proximity_score = round(math.exp(-min_road_dist / 6.0), 4)

        # 2. Sensitive Wetland / Lake Buffer Proximity (exponential decay)
        min_water_dist = min(
            haversine_distance(coords, lake["coords"])
            for lake in BENGALURU_SENSITIVE_WATER_BODIES
        )
        water_buffer_score = round(math.exp(-min_water_dist / 4.0), 4)

        # 3. Neighborhood Built-up Density (based on station zone and known urban pressure)
        zone_density_map = {
            "East Tech Corridor": 0.82,
            "South Industrial": 0.78,
            "South-East Expansion": 0.68,
            "West Sub-Urban": 0.62,
            "North Lake System": 0.54,
            "North Peri-Urban": 0.48,
            "Wetland Ecology": 0.45,
            "North-West Ecological Reserve": 0.18
        }
        neighbor_density = zone_density_map.get(zone, 0.50)

        # 4. Multi-temporal Spectral Trends from observations
        if len(observations) >= 4:
            # Sort by date
            sorted_obs = sorted(observations, key=lambda x: x.get("date", ""))
            first_obs = sorted_obs[0]
            last_obs = sorted_obs[-1]

            first_indices = first_obs.get("spectral_indices") or first_obs.get("indices") or {}
            last_indices = last_obs.get("spectral_indices") or last_obs.get("indices") or {}

            ndvi_start = first_indices.get("ndvi", 0.45)
            ndvi_end = last_indices.get("ndvi", 0.35)
            delta_ndvi = ndvi_end - ndvi_start
            # Positive vegetation loss trend means canopy loss
            veg_loss_trend = round(max(0.0, min(1.0, -delta_ndvi * 2.5)), 4)

            ndbi_start = first_indices.get("ndbi", -0.15)
            ndbi_end = last_indices.get("ndbi", 0.10)
            delta_ndbi = ndbi_end - ndbi_start
            buildup_trend = round(max(0.0, min(1.0, delta_ndbi * 3.0)), 4)

            # Trajectory state transitions
            distinct_classes = set(
                (obs.get("lulc") or obs.get("lulc_class"))
                for obs in sorted_obs
                if (obs.get("lulc") or obs.get("lulc_class"))
            )
            transition_freq = round(min(1.0, max(0, len(distinct_classes) - 1) / 3.0), 4)

            current_class = last_obs.get("lulc") or last_obs.get("lulc_class") or "Cropland"
        else:
            veg_loss_trend = 0.30
            buildup_trend = 0.35
            transition_freq = 0.33
            current_class = "Cropland"

        # 5. Baseline Class Vulnerability
        class_vuln = CLASS_BASELINE_VULNERABILITY.get(current_class, 0.50)

        # 6. Historical Persistence Vulnerability
        if current_class == "Built-up":
            persistence_vuln = 0.05
        elif current_class in ["Tree/Forest", "Water"]:
            persistence_vuln = 0.20
        elif current_class == "Cropland":
            persistence_vuln = 0.65
        else:
            persistence_vuln = 0.80

        features_dict = {
            "neighborhood_built_up_density": neighbor_density,
            "road_corridor_proximity_score": road_proximity_score,
            "vegetation_loss_trend": veg_loss_trend,
            "buildup_index_trend": buildup_trend,
            "transition_frequency": transition_freq,
            "historical_persistence_vulnerability": persistence_vuln,
            "water_buffer_proximity_score": water_buffer_score,
            "current_class_vulnerability": class_vuln
        }

        feature_vector = np.array([features_dict[name] for name in self.feature_names])
        return feature_vector, features_dict

    def predict_features(
        self,
        feature_vector: np.ndarray,
        model_name: str = "ensemble"
    ) -> Tuple[float, float, float]:
        """
        Runs inference and returns (rf_prob, xgb_prob, ensemble_prob).
        """
        X = feature_vector.reshape(1, -1)
        rf_prob = float(self.models["random_forest"].predict_proba(X)[0, 1])
        xgb_prob = float(self.models["xgboost"].predict_proba(X)[0, 1])
        ensemble_prob = float(0.50 * rf_prob + 0.50 * xgb_prob)

        return round(rf_prob, 4), round(xgb_prob, 4), round(ensemble_prob, 4)

    def determine_risk_tier(self, score: float) -> str:
        """Categorizes continuous score into LOW, MEDIUM, HIGH."""
        if score < 0.35:
            return "LOW"
        elif score < 0.65:
            return "MEDIUM"
        else:
            return "HIGH"

    def compute_multi_horizon_projections(
        self,
        base_score: float,
        momentum: float
    ) -> List[Dict[str, Any]]:
        """
        Calculates 1-year, 3-year, and 5-year compounding risk trajectories.
        """
        current_year = datetime.datetime.now().year

        # 1-Year Horizon: immediate momentum weighting
        score_1y = min(0.99, max(0.01, base_score * 0.80 + momentum * 0.20))
        # 3-Year Horizon: baseline calibrated horizon
        score_3y = min(0.99, max(0.01, 1.0 - (1.0 - base_score) ** 1.8))
        # 5-Year Horizon: long-term compound development exposure
        score_5y = min(0.99, max(0.01, 1.0 - (1.0 - base_score) ** 2.8))

        horizons = [
            {
                "horizon_years": 1,
                "projected_year": current_year + 1,
                "risk_score": round(score_1y, 4),
                "risk_level": self.determine_risk_tier(score_1y),
                "description": "Short-term immediate vulnerability"
            },
            {
                "horizon_years": 3,
                "projected_year": current_year + 3,
                "risk_score": round(score_3y, 4),
                "risk_level": self.determine_risk_tier(score_3y),
                "description": "Mid-term transformation outlook"
            },
            {
                "horizon_years": 5,
                "projected_year": current_year + 5,
                "risk_score": round(score_5y, 4),
                "risk_level": self.determine_risk_tier(score_5y),
                "description": "Long-term compounding urban pressure"
            }
        ]
        return horizons

    def compute_feature_contributions(
        self,
        features_dict: Dict[str, float]
    ) -> List[Dict[str, Any]]:
        """
        Computes local feature contribution rankings.
        """
        contributions = []
        # Representative empirical feature weights
        weights = {
            "neighborhood_built_up_density": 0.25,
            "road_corridor_proximity_score": 0.20,
            "vegetation_loss_trend": 0.18,
            "buildup_index_trend": 0.15,
            "current_class_vulnerability": 0.10,
            "transition_frequency": 0.05,
            "historical_persistence_vulnerability": 0.04,
            "water_buffer_proximity_score": 0.03
        }

        for name in self.feature_names:
            val = features_dict.get(name, 0.0)
            w = weights.get(name, 0.10)
            contrib = round(val * w, 4)
            direction = "INCREASING_RISK" if val > 0.40 else "MITIGATING_RISK"
            contributions.append({
                "feature_name": name,
                "label": self.feature_metadata[name]["label"],
                "value": round(val, 4),
                "importance": w,
                "contribution_score": contrib,
                "direction": direction
            })

        contributions.sort(key=lambda x: x["contribution_score"], reverse=True)
        return contributions

    def evaluate_station_risk(
        self,
        station_data: Dict[str, Any],
        model_name: str = "ensemble",
        horizon_years: int = 3,
        evaluation_year: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Evaluates a complete risk profile for a single spatial station.
        """
        vec, features_dict = self.extract_station_features(station_data, evaluation_year=evaluation_year)
        rf_p, xgb_p, ens_p = self.predict_features(vec, model_name)

        if model_name == "random_forest":
            chosen_score = rf_p
        elif model_name == "xgboost":
            chosen_score = xgb_p
        else:
            chosen_score = ens_p

        # If current class is already Built-up, transformation risk is minimal
        observations = station_data.get("observations", [])
        if evaluation_year:
            observations = [o for o in observations if o.get("year", 9999) <= evaluation_year] or observations
        last_obs = observations[-1] if observations else {}
        current_class = last_obs.get("lulc") or last_obs.get("lulc_class") or "Cropland"
        if current_class == "Built-up":
            chosen_score = 0.02
            tier = "LOW"
            warning = "Established Built-up parcel. Baseline urban transformation already achieved."
        else:
            tier = self.determine_risk_tier(chosen_score)
            warning = RISK_TIERS[tier]["recommendation"]

        momentum = (features_dict["vegetation_loss_trend"] + features_dict["buildup_index_trend"]) / 2.0
        horizons = self.compute_multi_horizon_projections(chosen_score, momentum)
        contributions = self.compute_feature_contributions(features_dict)

        return {
            "station_id": station_data.get("location_id"),
            "station_name": station_data.get("name"),
            "zone": station_data.get("zone"),
            "coordinates": station_data.get("coordinates"),
            "current_class": current_class,
            "risk_score": chosen_score,
            "risk_level": tier,
            "tier_metadata": RISK_TIERS[tier],
            "model_used": model_name,
            "model_breakdown": {
                "random_forest_score": rf_p,
                "xgboost_score": xgb_p,
                "ensemble_score": ens_p
            },
            "features": features_dict,
            "top_contributors": contributions[:4],
            "all_contributors": contributions,
            "horizons": horizons,
            "recommendation": warning,
            "evaluated_at": datetime.datetime.utcnow().isoformat()
        }
