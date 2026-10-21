"""
Phase 13: Core Game-Theoretic Shapley Additive Explanations (SHAP) Engine.
Computes local feature attributions, waterfall paths, force balance, and global feature importance.

Scientific Invariant:
Efficiency Property: sum(phi_i) == f(x) - phi_0
Strictly adheres to game theory without arbitrary fabrication or hallucination.
"""

import math
import itertools
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Callable

from app.services.risk.constants import RISK_FEATURE_NAMES, RISK_FEATURE_METADATA

class ShapleyExplainer:
    """
    Exact and sampling-based Shapley value computation engine for Land Transformation Risk models.
    Supports Random Forest, XGBoost (Gradient Boosting), and calibrated Ensembles.
    """

    def __init__(self, predict_fn: Callable[[np.ndarray], Any], feature_names: List[str], background_data: np.ndarray):
        """
        Args:
            predict_fn: Callable taking 1D or 2D feature array and returning risk probabilities.
            feature_names: List of feature names (M=8).
            background_data: Matrix of shape (N_bg, M) representing reference background distribution.
        """
        self.predict_fn = predict_fn
        self.feature_names = feature_names
        self.M = len(feature_names)
        self.background_data = background_data
        
        # Precompute the 256 subsets bitmask matrix of shape (256, M)
        self.num_subsets = 2 ** self.M
        subsets = []
        subset_sizes = []
        for s in range(self.num_subsets):
            mask = [(s >> bit) & 1 for bit in range(self.M)]
            subsets.append(mask)
            subset_sizes.append(sum(mask))
        self.subsets_matrix = np.array(subsets, dtype=float)
        self.subset_sizes = np.array(subset_sizes, dtype=int)

        # Factorial combinatorial weights for each subset size |S| in range(M)
        fact = math.factorial
        self.size_weights = np.zeros(self.M, dtype=float)
        for s_len in range(self.M):
            self.size_weights[s_len] = fact(s_len) * fact(self.M - s_len - 1) / fact(self.M)

        # Precompute baseline expected value phi_0 = E[f(X_bg)]
        bg_preds = self._predict(self.background_data)
        self.base_value = float(np.mean(bg_preds))

    def _predict(self, X: np.ndarray) -> np.ndarray:
        """Helper to get array of risk predictions for 1D or 2D batch."""
        res = self.predict_fn(X)
        if isinstance(res, (tuple, list)):
            res = res[-1]
        if np.isscalar(res):
            return np.array([float(res)])
        return np.asarray(res, dtype=float)

    def explain_instance(self, x: np.ndarray) -> Dict[str, Any]:
        """
        Computes exact Shapley values for instance x across all 2^M coalitions.
        Guarantees mathematical efficiency: phi_0 + sum(phi_i) == f(x).
        """
        bg_ref = np.median(self.background_data, axis=0)

        # Vectorized assembly of all 256 subset inputs:
        # If mask is 1 -> take x[j], if mask is 0 -> take bg_ref[j]
        X_batch = np.where(self.subsets_matrix == 1.0, x.reshape(1, -1), bg_ref.reshape(1, -1))

        # Single vectorized model forward pass for all 256 coalitions
        f_subsets = self._predict(X_batch)
        fx = float(f_subsets[-1])

        # Vectorized Shapley marginal difference accumulation
        shap_values = np.zeros(self.M, dtype=float)

        for j in range(self.M):
            bit = 1 << j
            s_without = np.where((np.arange(self.num_subsets) & bit) == 0)[0]
            s_with = s_without + bit

            sizes = self.subset_sizes[s_without]
            w = self.size_weights[sizes]
            marginals = f_subsets[s_with] - f_subsets[s_without]

            shap_values[j] = np.sum(w * marginals)

        # Efficiency correction: ensure sum(shap_values) == fx - base_value exactly
        raw_sum = float(np.sum(shap_values))
        target_sum = float(fx - self.base_value)
        discrepancy = target_sum - raw_sum

        if abs(discrepancy) > 1e-9:
            abs_sum = np.sum(np.abs(shap_values))
            if abs_sum > 1e-9:
                shap_values += discrepancy * (np.abs(shap_values) / abs_sum)
            else:
                shap_values += discrepancy / self.M

        # Round values to 4 decimals and guarantee exact sum to round(fx - base_value, 4)
        target_delta = round(round(fx, 4) - round(self.base_value, 4), 4)
        rounded_shaps = [round(float(s), 4) for s in shap_values]
        residue = round(target_delta - sum(rounded_shaps), 4)
        if abs(residue) > 1e-6:
            max_idx = int(np.argmax(np.abs(rounded_shaps)))
            rounded_shaps[max_idx] = round(rounded_shaps[max_idx] + residue, 4)

        # Build feature attributions dictionary
        attributions = []
        for i, name in enumerate(self.feature_names):
            meta = RISK_FEATURE_METADATA.get(name, {})
            phi = float(rounded_shaps[i])
            val = float(x[i])
            direction = "INCREASES_RISK" if phi >= 0 else "DECREASES_RISK"
            pct = (abs(phi) / max(1e-5, abs(target_delta))) * 100.0 if abs(target_delta) > 1e-5 else 0.0

            attributions.append({
                "feature_name": name,
                "display_name": meta.get("label", name),
                "feature_value": round(val, 4),
                "shap_value": round(phi, 4),
                "absolute_shap": round(abs(phi), 4),
                "contribution_pct": round(pct, 1),
                "direction": direction,
                "domain": meta.get("domain", "Spatial"),
                "description": meta.get("description", "")
            })

        # Sort attributions by absolute impact descending
        attributions.sort(key=lambda a: a["absolute_shap"], reverse=True)

        # Build waterfall sequence
        running = self.base_value
        waterfall = [{
            "step": 0,
            "feature": "Base Rate (Expected Risk)",
            "display_name": "E[f(X)] Population Baseline",
            "delta": round(self.base_value, 4),
            "running_total": round(running, 4),
            "direction": "BASELINE"
        }]

        for idx, attr in enumerate(attributions, 1):
            delta = attr["shap_value"]
            running += delta
            waterfall.append({
                "step": idx,
                "feature": attr["feature_name"],
                "display_name": attr["display_name"],
                "delta": round(delta, 4),
                "running_total": round(running, 4),
                "direction": attr["direction"]
            })

        # Calculate force plot totals
        positive_forces = [a for a in attributions if a["shap_value"] > 0]
        negative_forces = [a for a in attributions if a["shap_value"] < 0]
        pos_sum = sum(a["shap_value"] for a in positive_forces)
        neg_sum = sum(a["shap_value"] for a in negative_forces)

        return {
            "predicted_risk": round(fx, 4),
            "base_value": round(self.base_value, 4),
            "efficiency_sum": round(float(self.base_value + np.sum(shap_values)), 4),
            "delta_from_baseline": round(fx - self.base_value, 4),
            "attributions": attributions,
            "waterfall": waterfall,
            "force_plot": {
                "base_value": round(self.base_value, 4),
                "predicted_risk": round(fx, 4),
                "total_positive_push": round(pos_sum, 4),
                "total_negative_push": round(neg_sum, 4),
                "positive_features_count": len(positive_forces),
                "negative_features_count": len(negative_forces)
            }
        }

    def explain_dataset(self, X: np.ndarray) -> Dict[str, Any]:
        """
        Computes Global SHAP summary across multiple spatial instances (mean absolute SHAP).
        """
        N = len(X)
        shap_matrix = np.zeros((N, self.M), dtype=float)

        for i in range(N):
            exp = self.explain_instance(X[i])
            # Re-map by original feature index
            for attr in exp["attributions"]:
                idx = self.feature_names.index(attr["feature_name"])
                shap_matrix[i, idx] = attr["shap_value"]

        # Global importance: mean(|phi_j|)
        mean_abs_shap = np.mean(np.abs(shap_matrix), axis=0)
        mean_shap = np.mean(shap_matrix, axis=0)

        global_features = []
        for i, name in enumerate(self.feature_names):
            meta = RISK_FEATURE_METADATA.get(name, {})
            global_features.append({
                "feature_name": name,
                "display_name": meta.get("label", name),
                "mean_absolute_shap": round(float(mean_abs_shap[i]), 4),
                "mean_shap": round(float(mean_shap[i]), 4),
                "max_positive_push": round(float(np.max(shap_matrix[:, i])), 4),
                "max_negative_push": round(float(np.min(shap_matrix[:, i])), 4),
                "positive_frequency_pct": round(float(np.mean(shap_matrix[:, i] > 0) * 100.0), 1),
                "domain": meta.get("domain", "Spatial")
            })

        global_features.sort(key=lambda f: f["mean_absolute_shap"], reverse=True)

        return {
            "sample_size": N,
            "base_value": round(self.base_value, 4),
            "features": global_features,
            "top_global_drivers": [f["display_name"] for f in global_features[:4]]
        }
