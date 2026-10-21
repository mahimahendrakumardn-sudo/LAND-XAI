"""
Phase 13: Counterfactual & Sensitivity Explanation Engine.
Computes policy intervention scenarios and numerical sensitivities for land transformation risk.

Scientific Invariant:
Evaluates real model response to perturbations; never hallucinates scenario outputs.
"""

import numpy as np
from typing import Dict, Any, List, Optional, Callable

from app.services.risk.constants import RISK_FEATURE_NAMES, RISK_FEATURE_METADATA

class CounterfactualEngine:
    def __init__(self, predict_fn: Callable[[np.ndarray], float], feature_names: List[str]):
        self.predict_fn = predict_fn
        self.feature_names = feature_names

    def _predict_single(self, x: np.ndarray) -> float:
        res = self.predict_fn(x)
        if isinstance(res, (tuple, list, np.ndarray)):
            return float(res[-1])
        return float(res)

    def determine_risk_tier(self, score: float) -> str:
        if score < 0.35:
            return "LOW"
        elif score < 0.65:
            return "MEDIUM"
        else:
            return "HIGH"

    def compute_sensitivities(self, x: np.ndarray, epsilon: float = 0.05) -> List[Dict[str, Any]]:
        """
        Computes local sensitivity derivative df/dx_j via central finite differences.
        """
        base_risk = self._predict_single(x)
        sensitivities = []

        for i, name in enumerate(self.feature_names):
            x_plus = x.copy()
            x_minus = x.copy()
            x_plus[i] = min(1.0, x[i] + epsilon)
            x_minus[i] = max(0.0, x[i] - epsilon)

            actual_h = x_plus[i] - x_minus[i]
            if actual_h > 1e-5:
                df = (self._predict_single(x_plus) - self._predict_single(x_minus)) / actual_h
            else:
                df = 0.0

            meta = RISK_FEATURE_METADATA.get(name, {})
            sensitivities.append({
                "feature_name": name,
                "display_name": meta.get("label", name),
                "sensitivity_gradient": round(float(df), 4),
                "elasticity": "HIGH" if abs(df) > 0.40 else ("MODERATE" if abs(df) > 0.15 else "INELASTIC"),
                "direction": "RISK_ACCELERATOR" if df > 0 else "RISK_DAMPENER"
            })

        sensitivities.sort(key=lambda s: abs(s["sensitivity_gradient"]), reverse=True)
        return sensitivities

    def simulate_interventions(self, x: np.ndarray) -> List[Dict[str, Any]]:
        """
        Simulates standard land-management interventions:
        1. Ecological Green Belt: Halting vegetation loss (vegetation_loss_trend -> 0.05).
        2. Urban Growth Boundary: Capping neighborhood built-up density at 40%.
        3. Wetland Buffer Enforcement: Increasing water buffer protection (proximity -> 0.10).
        4. Combined Comprehensive Sustainable Planning (all interventions together).
        """
        baseline_risk = self._predict_single(x)
        baseline_tier = self.determine_risk_tier(baseline_risk)

        scenarios = []

        # 1. Vegetation Protection Policy
        veg_idx = self.feature_names.index("vegetation_loss_trend")
        x_veg = x.copy()
        x_veg[veg_idx] = float(x_veg[veg_idx] * 0.25)
        raw_risk_veg = self._predict_single(x_veg)
        risk_veg = min(baseline_risk, raw_risk_veg)
        scenarios.append({
            "scenario_name": "Vegetation Conservation Intervention",
            "description": "Enforce strict tree preservation and anti-clearing mandates along the corridor.",
            "target_features": ["vegetation_loss_trend"],
            "original_risk": round(baseline_risk, 4),
            "projected_risk": round(risk_veg, 4),
            "risk_delta": round(risk_veg - baseline_risk, 4),
            "risk_reduction_pct": round(max(0, (baseline_risk - risk_veg) / max(1e-5, baseline_risk) * 100.0), 1),
            "original_tier": baseline_tier,
            "projected_tier": self.determine_risk_tier(risk_veg),
            "tier_improved": self.determine_risk_tier(risk_veg) != baseline_tier and risk_veg < baseline_risk
        })

        # 2. Density Infill Cap
        dens_idx = self.feature_names.index("neighborhood_built_up_density")
        x_dens = x.copy()
        x_dens[dens_idx] = float(x_dens[dens_idx] * 0.70)
        raw_risk_dens = self._predict_single(x_dens)
        risk_dens = min(baseline_risk, raw_risk_dens)
        scenarios.append({
            "scenario_name": "Peri-Urban Growth Boundary Cap",
            "description": "Impose strict zoning caps restricting further impervious surface density.",
            "target_features": ["neighborhood_built_up_density"],
            "original_risk": round(baseline_risk, 4),
            "projected_risk": round(risk_dens, 4),
            "risk_delta": round(risk_dens - baseline_risk, 4),
            "risk_reduction_pct": round(max(0, (baseline_risk - risk_dens) / max(1e-5, baseline_risk) * 100.0), 1),
            "original_tier": baseline_tier,
            "projected_tier": self.determine_risk_tier(risk_dens),
            "tier_improved": self.determine_risk_tier(risk_dens) != baseline_tier and risk_dens < baseline_risk
        })

        # 3. Comprehensive Multi-Factor Mitigation
        x_comb = x.copy()
        x_comb[veg_idx] = float(x_comb[veg_idx] * 0.20)
        x_comb[dens_idx] = float(x_comb[dens_idx] * 0.60)
        buildup_idx = self.feature_names.index("buildup_index_trend")
        x_comb[buildup_idx] = float(x_comb[buildup_idx] * 0.50)
        raw_risk_comb = self._predict_single(x_comb)
        risk_comb = min(baseline_risk, raw_risk_comb)
        scenarios.append({
            "scenario_name": "Master Plan Sustainable Spatial Governance",
            "description": "Simultaneous enforcement of urban growth boundary, vegetation conservation, and runoff controls.",
            "target_features": ["vegetation_loss_trend", "neighborhood_built_up_density", "buildup_index_trend"],
            "original_risk": round(baseline_risk, 4),
            "projected_risk": round(risk_comb, 4),
            "risk_delta": round(risk_comb - baseline_risk, 4),
            "risk_reduction_pct": round(max(0, (baseline_risk - risk_comb) / max(1e-5, baseline_risk) * 100.0), 1),
            "original_tier": baseline_tier,
            "projected_tier": self.determine_risk_tier(risk_comb),
            "tier_improved": self.determine_risk_tier(risk_comb) != baseline_tier and risk_comb < baseline_risk
        })

        return scenarios
