import sys
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/uncertainty"

def test_get_weights():
    print("\n--- 1. Testing GET /api/uncertainty/weights ---")
    r = httpx.get(f"{BASE_URL}/weights", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    w = r.json()
    total_w = w["w_model"] + w["w_agreement"] + w["w_temporal"] + w["w_spatial"] + w["w_quality"]
    assert abs(total_w - 1.0) < 1e-4, f"Weights must sum to 1.0, got {total_w}"
    print(f"  Calibrated Weights: Model={w['w_model']}, Agreement={w['w_agreement']}, Temporal={w['w_temporal']}, Spatial={w['w_spatial']}, Quality={w['w_quality']}")
    print("PASSED: 5-Factor scientific weighting configuration verified.")

def test_shannon_entropy_and_model_factor():
    print("\n--- 2. Testing Shannon Entropy & Model Confidence Factor ---")
    # Highly certain distribution
    p_certain = {
        "features": {
            "b2": 0.05, "b3": 0.07, "b4": 0.15, "b8": 0.18, "b8a": 0.20, "b11": 0.28, "b12": 0.24,
            "ndvi": 0.12, "ndbi": 0.35, "ndwi": -0.30, "bsi": 0.15, "evi": 0.10
        },
        "target_class": "Built-up",
        "temporal_streak": 4,
        "prob_variance": 0.01,
        "spatial_neighbors_agreement": 0.90
    }
    r = httpx.post(f"{BASE_URL}/evaluate", json=p_certain, timeout=10.0)
    assert r.status_code == 200
    res = r.json()
    assert res["factors"]["shannon_entropy"] < 0.85
    assert res["factors"]["model_confidence"] > 0.50
    print(f"  Urban Point -> Predicted: {res['predicted_class']}, Entropy: {res['factors']['shannon_entropy']}, Model Conf: {res['factors']['model_confidence']}")
    print("PASSED: Shannon entropy penalization accurately reflects probability certainty.")

def test_multi_model_agreement():
    print("\n--- 3. Testing Multi-Model Ensemble Agreement ---")
    payload = {
        "features": {
            "b2": 0.06, "b3": 0.08, "b4": 0.18, "b8": 0.22, "b8a": 0.25, "b11": 0.32, "b12": 0.26,
            "ndvi": 0.10, "ndbi": 0.38, "ndwi": -0.35, "bsi": 0.18, "evi": 0.08
        }
    }
    r = httpx.post(f"{BASE_URL}/evaluate", json=payload, timeout=10.0)
    assert r.status_code == 200
    res = r.json()
    consensus = res["factors"]["models_consensus"]
    agree_score = res["factors"]["multi_model_agreement"]
    assert "random_forest" in consensus and "xgboost" in consensus and "prithvi_eo" in consensus
    assert agree_score in [0.33, 0.67, 1.0]
    print(f"  Model Consensus: RF={consensus['random_forest']}, XGB={consensus['xgboost']}, Prithvi={consensus['prithvi_eo']} (Agreement Score: {agree_score})")
    print("PASSED: Tri-model consensus calculation verified.")

def test_unit_uncertainty_whitefield():
    print("\n--- 4. Testing GET /api/uncertainty/unit/BLR-WHI-002 (Whitefield) ---")
    r = httpx.get(f"{BASE_URL}/unit/BLR-WHI-002", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["location_id"] == "BLR-WHI-002"
    assert data["composite_confidence"] >= 0.70
    assert data["composite_uncertainty"] <= 0.30
    assert data["uncertainty_tier"] in ["LOW_UNCERTAINTY", "MODERATE_UNCERTAINTY"]
    assert data["is_decision_reliable"] is True
    print(f"  Whitefield: Confidence={data['composite_confidence']}, Uncertainty={data['composite_uncertainty']} [{data['uncertainty_tier']}]")
    print(f"  Streak: {data['factors']['temporal_streak']} epochs, Spatial Consistency: {data['factors']['spatial_consistency']}")
    print("PASSED: Station spatial uncertainty profile verified.")

def test_unit_uncertainty_hessarghatta():
    print("\n--- 5. Testing GET /api/uncertainty/unit/BLR-HES-008 (Hessarghatta Reserve) ---")
    r = httpx.get(f"{BASE_URL}/unit/BLR-HES-008", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["location_id"] == "BLR-HES-008"
    assert data["composite_confidence"] >= 0.75
    assert data["factors"]["spatial_consistency"] >= 0.90
    assert data["factors"]["temporal_consistency"] >= 0.80
    print(f"  Hessarghatta Reserve: Confidence={data['composite_confidence']} [{data['uncertainty_tier']}]")
    print("PASSED: Stable ecological reserve demonstrates robust certainty.")

def test_evaluate_custom_high_uncertainty():
    print("\n--- 6. Testing High Uncertainty Detection (Ambiguous Scenario) ---")
    high_uncert_req = {
        "target_class": "Grassland",
        "temporal_streak": 1,
        "prob_variance": 0.12,
        "spatial_neighbors_agreement": 0.35,
        "quality_score": 0.65,
        "cloud_cover_pct": 55.0
    }
    r = httpx.post(f"{BASE_URL}/evaluate", json=high_uncert_req, timeout=10.0)
    assert r.status_code == 200
    res = r.json()
    assert res["composite_confidence"] < 0.70
    assert res["composite_uncertainty"] > 0.30
    assert res["uncertainty_tier"] in ["MODERATE_UNCERTAINTY", "HIGH_UNCERTAINTY"]
    print(f"  Degraded Input -> Confidence: {res['composite_confidence']}, Tier: {res['uncertainty_tier']}, Reliable: {res['is_decision_reliable']}")
    print("PASSED: Ambiguous, cloud-degraded observations correctly trigger elevated uncertainty.")

def test_evaluate_custom_low_uncertainty():
    print("\n--- 7. Testing Low Uncertainty Detection (Ideal Scenario) ---")
    low_uncert_req = {
        "features": {
            "b2": 0.05, "b3": 0.08, "b4": 0.16, "b8": 0.20, "b8a": 0.22, "b11": 0.28, "b12": 0.22,
            "ndvi": 0.15, "ndbi": 0.30, "ndwi": -0.28, "bsi": 0.12, "evi": 0.12
        },
        "temporal_streak": 6,
        "prob_variance": 0.005,
        "spatial_neighbors_agreement": 0.95,
        "quality_score": 0.98,
        "cloud_cover_pct": 1.0
    }
    r = httpx.post(f"{BASE_URL}/evaluate", json=low_uncert_req, timeout=10.0)
    assert r.status_code == 200
    res = r.json()
    assert res["composite_confidence"] >= 0.80
    assert res["uncertainty_tier"] == "LOW_UNCERTAINTY"
    assert res["is_decision_reliable"] is True
    print(f"  Pristine Input -> Confidence: {res['composite_confidence']}, Tier: {res['uncertainty_tier']}, Reliable: {res['is_decision_reliable']}")
    print("PASSED: Low uncertainty qualification verified.")

def test_uncertainty_summary_stats():
    print("\n--- 8. Testing GET /api/uncertainty/summary ---")
    r = httpx.get(f"{BASE_URL}/summary", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["total_evaluated_stations"] == 8
    assert data["mean_composite_confidence"] >= 0.70
    # Complementarity check: confidence + uncertainty = 1.0
    assert abs((data["mean_composite_confidence"] + data["mean_composite_uncertainty"]) - 1.0) < 1e-4
    assert data["reliable_stations_count"] >= 6
    print(f"  Summary across {data['total_evaluated_stations']} stations: Mean Conf={data['mean_composite_confidence']}, Mean Uncert={data['mean_composite_uncertainty']}")
    print(f"  Tier Distribution: {data['tier_distribution']}")
    print(f"  Reliable Decision Stations: {data['reliable_stations_count']}/{data['total_evaluated_stations']}")
    print("PASSED: System-wide uncertainty telemetry confirmed.")

if __name__ == "__main__":
    try:
        test_get_weights()
        test_shannon_entropy_and_model_factor()
        test_multi_model_agreement()
        test_unit_uncertainty_whitefield()
        test_unit_uncertainty_hessarghatta()
        test_evaluate_custom_high_uncertainty()
        test_evaluate_custom_low_uncertainty()
        test_uncertainty_summary_stats()
        print("\n================================================================")
        print("ALL 8 UNCERTAINTY ENGINE TESTS PASSED (PHASE 9)!")
        print("================================================================")
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        sys.exit(1)
