"""
Phase 13: Explainability Service.
Integrates Shapley Additive Explanations (SHAP), Waterfall attributions,
Force plot mechanics, Counterfactual sensitivity analysis, and Scientific Narratives.
"""

import logging
from typing import Dict, Any, List, Optional
import numpy as np

from app.services.risk.risk_engine import RiskEngine
from app.services.risk.risk_dataset import generate_risk_training_data
from app.services.datacube.datacube_engine import MultiTemporalDataCubeEngine
from app.services.explainability.shap_engine import ShapleyExplainer
from app.services.explainability.counterfactual import CounterfactualEngine
from app.services.explainability.narrative import generate_scientific_narrative
from app.schemas.explainability import (
    LocalExplanationResponse,
    GlobalExplanationResponse,
    ExplainCustomInstanceRequest,
    CounterfactualRequest
)

logger = logging.getLogger(__name__)

class ExplainabilityService:
    def __init__(self):
        self.risk_engine = RiskEngine()
        self.datacube_engine = MultiTemporalDataCubeEngine()

        # Generate reference background data for SHAP expectation baseline
        logger.info("Initializing XAI Explainability Engine with calibrated background distribution...")
        X_train, _, _, _ = generate_risk_training_data(n_samples=300, random_state=42)
        # Select representative background sample (50 instances for rapid combinatorial evaluation)
        indices = np.linspace(0, len(X_train) - 1, 50, dtype=int)
        self.background_data = X_train[indices]

        # Initialize explainers for each model type
        self.explainers = {}
        for m_name in ["ensemble", "random_forest", "xgboost"]:
            predict_fn = self._create_predict_fn(m_name)
            self.explainers[m_name] = {
                "shap": ShapleyExplainer(predict_fn, self.risk_engine.feature_names, self.background_data),
                "counterfactual": CounterfactualEngine(predict_fn, self.risk_engine.feature_names)
            }

    def _create_predict_fn(self, model_name: str):
        """Creates a batch/scalar risk prediction function for the specified model."""
        def predict(X: np.ndarray):
            is_single = (X.ndim == 1)
            X_mat = X.reshape(1, -1) if is_single else X

            rf_model = self.risk_engine.models["random_forest"]
            xgb_model = self.risk_engine.models["xgboost"]

            if model_name == "random_forest":
                probs = rf_model.predict_proba(X_mat)[:, 1]
            elif model_name == "xgboost":
                probs = xgb_model.predict_proba(X_mat)[:, 1]
            else:
                rf_p = rf_model.predict_proba(X_mat)[:, 1]
                xgb_p = xgb_model.predict_proba(X_mat)[:, 1]
                probs = 0.50 * rf_p + 0.50 * xgb_p

            return float(probs[0]) if is_single else probs
        return predict

    def get_supported_methods(self) -> List[Dict[str, Any]]:
        """Returns list of supported explainability methods with theoretical citations."""
        return [
            {
                "method": "shap_kernel_exact",
                "display_name": "Shapley Additive Explanations (Exact Game-Theoretic)",
                "foundation": "Lundberg & Lee (2017) / Shapley (1953)",
                "properties": ["Efficiency (Exact sum to prediction)", "Symmetry", "Dummy", "Additivity"],
                "description": "Calculates exact marginal feature contributions across all 256 feature coalitions."
            },
            {
                "method": "waterfall_attribution",
                "display_name": "Cumulative Waterfall Trajectory",
                "foundation": "Sequential marginal step additivity",
                "description": "Stepwise progression from baseline population expectation E[f(X)] to final parcel prediction."
            },
            {
                "method": "counterfactual_sensitivity",
                "display_name": "Policy Intervention Sensitivity Simulator",
                "foundation": "Wachter et al. (2017) / Numerical partial derivatives",
                "description": "Simulates land planning interventions (zoning caps, tree preservation) and computes risk reduction."
            },
            {
                "method": "global_importance",
                "display_name": "Mean Absolute SHAP Global Ranking",
                "foundation": "Mean absolute attribution across Bengaluru monitoring network",
                "description": "Global ordering of transformation risk drivers across the entire metropolitan region."
            }
        ]

    def explain_station(
        self,
        station_id: str,
        model_name: str = "ensemble",
        evaluation_year: Optional[int] = None
    ) -> Optional[LocalExplanationResponse]:
        """
        Computes full SHAP explanation for a registered monitoring station in Bengaluru Urban.
        """
        cube = self.datacube_engine.get_cube("CUBE-BLR-2022-2026")
        if not cube:
            return None

        station = next((s for s in cube["spatial_units"] if s["location_id"] == station_id), None)
        if not station:
            return None

        # Extract features and current class
        vec, features_dict = self.risk_engine.extract_station_features(station, evaluation_year=evaluation_year)
        observations = station.get("observations", [])
        if evaluation_year:
            observations = [o for o in observations if o.get("year", 9999) <= evaluation_year] or observations
        last_obs = observations[-1] if observations else {}
        current_class = last_obs.get("lulc") or last_obs.get("lulc_class") or "Cropland"

        # Run Shapley calculation
        model_key = model_name if model_name in self.explainers else "ensemble"
        shap_engine = self.explainers[model_key]["shap"]
        cf_engine = self.explainers[model_key]["counterfactual"]

        shap_result = shap_engine.explain_instance(vec)
        predicted_risk = shap_result["predicted_risk"]
        risk_level = self.risk_engine.determine_risk_tier(predicted_risk)

        # Generate scientific narrative
        narrative = generate_scientific_narrative(
            station_name=station.get("name", station_id),
            station_id=station_id,
            predicted_risk=predicted_risk,
            risk_level=risk_level,
            base_value=shap_result["base_value"],
            attributions=shap_result["attributions"]
        )

        # Compute sensitivities and interventions
        sensitivities = cf_engine.compute_sensitivities(vec)
        interventions = cf_engine.simulate_interventions(vec)

        return LocalExplanationResponse(
            station_id=station_id,
            station_name=station.get("name"),
            coordinates=station.get("coordinates"),
            current_class=current_class,
            predicted_risk=predicted_risk,
            risk_level=risk_level,
            model_name=model_name,
            base_value=shap_result["base_value"],
            efficiency_sum=shap_result["efficiency_sum"],
            delta_from_baseline=shap_result["delta_from_baseline"],
            attributions=shap_result["attributions"],
            waterfall=shap_result["waterfall"],
            force_plot=shap_result["force_plot"],
            scientific_narrative=narrative,
            sensitivities=sensitivities,
            counterfactual_scenarios=interventions
        )

    def explain_custom_instance(
        self,
        request: ExplainCustomInstanceRequest
    ) -> LocalExplanationResponse:
        """
        Computes SHAP explanation for an arbitrary feature vector.
        """
        # Convert feature dict to vector in standardized feature order
        vec = np.zeros(len(self.risk_engine.feature_names), dtype=float)
        for i, name in enumerate(self.risk_engine.feature_names):
            vec[i] = float(request.features.get(name, 0.50))

        model_key = request.model_name if request.model_name in self.explainers else "ensemble"
        shap_engine = self.explainers[model_key]["shap"]
        cf_engine = self.explainers[model_key]["counterfactual"]

        rf_p, xgb_p, ens_p = self.risk_engine.predict_features(vec, request.model_name)
        predicted_risk = ens_p if request.model_name == "ensemble" else (rf_p if request.model_name == "random_forest" else xgb_p)
        risk_level = self.risk_engine.determine_risk_tier(predicted_risk)

        shap_result = shap_engine.explain_instance(vec)

        narrative = generate_scientific_narrative(
            station_name="Custom Spatial Scenario",
            station_id="CUSTOM-SIM",
            predicted_risk=predicted_risk,
            risk_level=risk_level,
            base_value=shap_result["base_value"],
            attributions=shap_result["attributions"]
        )

        sensitivities = cf_engine.compute_sensitivities(vec)
        interventions = cf_engine.simulate_interventions(vec)

        return LocalExplanationResponse(
            station_id="CUSTOM-SIM",
            station_name="Custom Spatial Scenario",
            coordinates=[77.5946, 12.9716],
            current_class=request.current_class or "Cropland",
            predicted_risk=predicted_risk,
            risk_level=risk_level,
            model_name=request.model_name,
            base_value=shap_result["base_value"],
            efficiency_sum=shap_result["efficiency_sum"],
            delta_from_baseline=shap_result["delta_from_baseline"],
            attributions=shap_result["attributions"],
            waterfall=shap_result["waterfall"],
            force_plot=shap_result["force_plot"],
            scientific_narrative=narrative,
            sensitivities=sensitivities,
            counterfactual_scenarios=interventions
        )

    def get_global_explanation(self, model_name: str = "ensemble") -> GlobalExplanationResponse:
        """
        Computes global feature importance across all monitoring stations in Bengaluru Urban.
        """
        cube = self.datacube_engine.get_cube("CUBE-BLR-2022-2026")
        if not cube:
            return GlobalExplanationResponse(
                model_name=model_name,
                sample_size=0,
                base_value=0.25,
                features=[],
                top_global_drivers=[]
            )

        # Extract vectors for all stations
        X_stations = []
        for st in cube["spatial_units"]:
            vec, _ = self.risk_engine.extract_station_features(st)
            X_stations.append(vec)

        X = np.array(X_stations)
        model_key = model_name if model_name in self.explainers else "ensemble"
        shap_engine = self.explainers[model_key]["shap"]

        dataset_exp = shap_engine.explain_dataset(X)

        return GlobalExplanationResponse(
            model_name=model_name,
            sample_size=dataset_exp["sample_size"],
            base_value=dataset_exp["base_value"],
            features=dataset_exp["features"],
            top_global_drivers=dataset_exp["top_global_drivers"]
        )

    def simulate_counterfactual(self, request: CounterfactualRequest) -> List[Dict[str, Any]]:
        """
        Runs dedicated what-if counterfactual scenario simulation.
        """
        vec = None
        if request.station_id:
            cube = self.datacube_engine.get_cube("CUBE-BLR-2022-2026")
            if cube:
                station = next((s for s in cube["spatial_units"] if s["location_id"] == request.station_id), None)
                if station:
                    vec, _ = self.risk_engine.extract_station_features(station)

        if vec is None and request.custom_features:
            vec = np.zeros(len(self.risk_engine.feature_names), dtype=float)
            for i, name in enumerate(self.risk_engine.feature_names):
                vec[i] = float(request.custom_features.get(name, 0.50))

        if vec is None:
            vec = np.median(self.background_data, axis=0)

        # Apply custom deltas if provided
        if request.feature_deltas:
            for name, delta in request.feature_deltas.items():
                if name in self.risk_engine.feature_names:
                    idx = self.risk_engine.feature_names.index(name)
                    vec[idx] = min(1.0, max(0.0, vec[idx] + delta))

        model_key = request.model_name if request.model_name in self.explainers else "ensemble"
        cf_engine = self.explainers[model_key]["counterfactual"]
        return cf_engine.simulate_interventions(vec)
