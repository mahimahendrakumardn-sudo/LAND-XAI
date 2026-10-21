import sys
import httpx
import math

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/explain"

def test_get_methods():
    print("\n--- 1. Testing GET /api/explain/methods (XAI Algorithms & Theoretical Foundations) ---")
    r = httpx.get(f"{BASE_URL}/methods", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    methods = r.json()
    assert len(methods) >= 4, f"Expected at least 4 methods, got {len(methods)}"

    method_ids = [m["method"] for m in methods]
    assert "shap_kernel_exact" in method_ids
    assert "waterfall_attribution" in method_ids
    assert "counterfactual_sensitivity" in method_ids
    assert "global_importance" in method_ids

    for m in methods:
        assert "display_name" in m and "foundation" in m and "description" in m
    print(f"  Verified {len(methods)} formal XAI methods with game-theoretic citations.")
    print("PASSED: XAI methods registry verified.")

def test_station_explanation_local():
    print("\n--- 2. Testing GET /api/explain/station/BLR-DEV-001 (Local SHAP Attribution) ---")
    r = httpx.get(f"{BASE_URL}/station/BLR-DEV-001?model_name=ensemble", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()

    assert data["station_id"] == "BLR-DEV-001"
    assert "predicted_risk" in data and 0.0 <= data["predicted_risk"] <= 1.0
    assert "base_value" in data and 0.0 <= data["base_value"] <= 1.0
    assert "attributions" in data and len(data["attributions"]) == 8
    assert "waterfall" in data and len(data["waterfall"]) == 9  # 1 base + 8 features
    assert "force_plot" in data
    assert "scientific_narrative" in data

    print(f"  Station BLR-DEV-001 Predicted Risk: {data['predicted_risk']:.4f} (Base Rate: {data['base_value']:.4f})")
    print(f"  Top SHAP Driver: {data['attributions'][0]['display_name']} (SHAP = {data['attributions'][0]['shap_value']:+.4f})")
    print("PASSED: Local SHAP structure and attributes confirmed.")

def test_exact_efficiency_additivity():
    print("\n--- 3. Testing Game-Theoretic Efficiency Additivity (phi_0 + sum(phi_i) == f(x)) ---")
    stations = ["BLR-DEV-001", "BLR-WHI-002", "BLR-BEL-007"]
    for sid in stations:
        r = httpx.get(f"{BASE_URL}/station/{sid}", timeout=10.0)
        assert r.status_code == 200
        d = r.json()
        base_val = d["base_value"]
        pred_risk = d["predicted_risk"]
        shap_sum = sum(a["shap_value"] for a in d["attributions"])

        reconstructed = base_val + shap_sum
        diff = abs(reconstructed - pred_risk)
        assert diff < 5e-4, f"Efficiency violation at {sid}: {reconstructed} != {pred_risk} (diff={diff})"
        print(f"  [{sid}] Base={base_val:.4f} + Sum(SHAP)={shap_sum:+.4f} = {reconstructed:.4f} (Model fx={pred_risk:.4f}, diff={diff:.6f})")

    print("PASSED: Exact game-theoretic efficiency invariant verified.")

def test_waterfall_sequence_coherence():
    print("\n--- 4. Testing Waterfall Step Sequence & Running Totals ---")
    r = httpx.get(f"{BASE_URL}/station/BLR-DEV-001", timeout=10.0)
    assert r.status_code == 200
    wf = r.json()["waterfall"]

    assert wf[0]["direction"] == "BASELINE"
    running = wf[0]["delta"]

    for step in wf[1:]:
        running += step["delta"]
        assert abs(running - step["running_total"]) < 1e-4, f"Waterfall running total mismatch at step {step['step']}"

    final_val = wf[-1]["running_total"]
    pred = r.json()["predicted_risk"]
    assert abs(final_val - pred) < 1e-4, f"Final waterfall value {final_val} != predicted risk {pred}"
    print(f"  Verified {len(wf)} waterfall steps sequentially reconstructing prediction {pred:.4f}.")
    print("PASSED: Waterfall trajectory mathematical consistency verified.")

def test_global_feature_importance():
    print("\n--- 5. Testing GET /api/explain/global (Global Mean Absolute SHAP Ranking) ---")
    r = httpx.get(f"{BASE_URL}/global?model_name=ensemble", timeout=10.0)
    assert r.status_code == 200, f"Expected 200: {r.text}"
    data = r.json()

    assert data["sample_size"] >= 8
    assert len(data["features"]) == 8
    assert len(data["top_global_drivers"]) >= 3

    # Check that features are sorted by mean_absolute_shap descending
    for i in range(len(data["features"]) - 1):
        f_curr = data["features"][i]
        f_next = data["features"][i + 1]
        assert f_curr["mean_absolute_shap"] >= f_next["mean_absolute_shap"], "Features not sorted by mean_absolute_shap"

    top = data["features"][0]
    print(f"  Global #1 Driver: {top['display_name']} (Mean |SHAP| = {top['mean_absolute_shap']:.4f})")
    print(f"  Top Drivers across Bengaluru: {data['top_global_drivers']}")
    print("PASSED: Global SHAP importance rankings verified.")

def test_custom_instance_explanation():
    print("\n--- 6. Testing POST /api/explain/instance (Custom Scenario Inference & Attribution) ---")
    payload = {
        "features": {
            "neighborhood_built_up_density": 0.85,
            "road_corridor_proximity_score": 0.90,
            "vegetation_loss_trend": 0.70,
            "buildup_index_trend": 0.65,
            "transition_frequency": 0.40,
            "historical_persistence_vulnerability": 0.60,
            "water_buffer_proximity_score": 0.30,
            "current_class_vulnerability": 0.75
        },
        "current_class": "Cropland",
        "model_name": "ensemble"
    }

    r = httpx.post(f"{BASE_URL}/instance", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200: {r.text}"
    data = r.json()

    assert data["predicted_risk"] >= 0.65
    assert data["risk_level"] == "HIGH"
    assert len(data["attributions"]) == 8
    assert len(data["waterfall"]) == 9
    assert abs(data["base_value"] + sum(a["shap_value"] for a in data["attributions"]) - data["predicted_risk"]) < 1e-4

    print(f"  Simulated High-Stress Vector -> Predicted Risk: {data['predicted_risk']:.4f} (Tier: {data['risk_level']})")
    print("PASSED: Custom instance on-demand SHAP inference confirmed.")

def test_counterfactual_sensitivities():
    print("\n--- 7. Testing POST /api/explain/counterfactual (Policy Intervention Scenarios) ---")
    payload = {
        "station_id": "BLR-DEV-001",
        "model_name": "ensemble"
    }

    r = httpx.post(f"{BASE_URL}/counterfactual", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200: {r.text}"
    scenarios = r.json()

    assert len(scenarios) >= 3
    for sc in scenarios:
        assert "scenario_name" in sc
        assert "original_risk" in sc and "projected_risk" in sc
        assert "risk_reduction_pct" in sc
        # Every conservation policy must either reduce risk or hold it flat
        assert sc["projected_risk"] <= sc["original_risk"] + 1e-4

    veg_policy = next(s for s in scenarios if "Vegetation" in s["scenario_name"])
    print(f"  Vegetation Policy: Baseline {veg_policy['original_risk']:.4f} -> Projected {veg_policy['projected_risk']:.4f} (Reduction: {veg_policy['risk_reduction_pct']}%)")
    print("PASSED: Counterfactual planning intervention scenarios confirmed.")

def test_scientific_narrative_integrity():
    print("\n--- 8. Testing Scientific Explanation Narrative & Factual Consistency ---")
    r = httpx.get(f"{BASE_URL}/station/BLR-BEL-007", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    narr = data["scientific_narrative"]

    assert "executive_summary" in narr and len(narr["executive_summary"]) > 50
    assert "primary_accelerator" in narr and narr["primary_accelerator"] != "None"
    assert "scientific_conclusion" in narr
    assert len(narr["accelerating_drivers"]) > 0

    top_pos_feature = next(a["display_name"] for a in data["attributions"] if a["shap_value"] > 0)
    assert narr["primary_accelerator"] == top_pos_feature, f"Narrative accelerator mismatch: {narr['primary_accelerator']} != {top_pos_feature}"

    print(f"  Executive Summary: {narr['executive_summary'][:140]}...")
    print(f"  Primary Risk Accelerator: {narr['primary_accelerator']}")
    print("PASSED: Scientific narrative factual consistency confirmed.")

if __name__ == "__main__":
    test_get_methods()
    test_station_explanation_local()
    test_exact_efficiency_additivity()
    test_waterfall_sequence_coherence()
    test_global_feature_importance()
    test_custom_instance_explanation()
    test_counterfactual_sensitivities()
    test_scientific_narrative_integrity()
    print("\n" + "=" * 64)
    print("ALL 8 EXPLAINABLE AI (XAI) TESTS PASSED (PHASE 13)!")
    print("=" * 64)
