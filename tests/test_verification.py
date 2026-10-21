import sys
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/verification"

def test_criteria():
    print("\n--- 1. Testing GET /api/verification/criteria ---")
    r = httpx.get(f"{BASE_URL}/criteria", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()
    assert "thresholds" in data
    assert data["thresholds"]["min_persistence_score"] == 0.65
    assert data["thresholds"]["min_consecutive_epochs"] == 3
    assert data["thresholds"]["min_posterior_probability"] == 0.70
    assert len(data["rules"]) == 5
    print("PASSED: 5-Stage Scientific Verification Protocol & operational thresholds verified.")

def test_batch_units_verification():
    print("\n--- 2. Testing GET /api/verification/units ---")
    r = httpx.get(f"{BASE_URL}/units", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["total_units_evaluated"] >= 8
    assert "verified_persistent_count" in data
    assert len(data["results"]) >= 8
    for res in data["results"]:
        assert "verdict" in res
        assert "persistence_score" in res
        assert "spectral_corroborated" in res
        assert "spatial_consistency_score" in res
    print(f"PASSED: Evaluated {data['total_units_evaluated']} units; Verified Persistent: {data['verified_persistent_count']}.")

def test_whitefield_persistent_verification():
    print("\n--- 3. Testing GET /api/verification/unit/BLR-WHI-002 (Whitefield) ---")
    r = httpx.get(f"{BASE_URL}/unit/BLR-WHI-002", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["location_id"] == "BLR-WHI-002"
    assert data["verdict"] == "VERIFIED_PERSISTENT", f"Expected VERIFIED_PERSISTENT, got {data['verdict']}"
    assert data["is_verified_persistent"] is True
    assert data["persistence_score"] >= 0.65
    assert data["consecutive_observations"] >= 3
    assert data["mean_posterior_probability"] >= 0.70
    assert data["spectral_corroborated"] is True
    print(f"  Whitefield: Verdict={data['verdict']}")
    print(f"  P_persist: {data['persistence_score']}, Streak: {data['consecutive_observations']} epochs")
    print(f"  Mean Prob: {data['mean_posterior_probability']}, Spectral Corroborated: {data['spectral_corroborated']}")
    print(f"  Evidence: {data['evidence_summary']}")
    print("PASSED: Whitefield urban expansion verified as permanent persistent transformation.")

def test_hessarghatta_seasonal_or_stable():
    print("\n--- 4. Testing GET /api/verification/unit/BLR-HES-008 (Hessarghatta) ---")
    r = httpx.get(f"{BASE_URL}/unit/BLR-HES-008", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["location_id"] == "BLR-HES-008"
    assert data["verdict"] in ["SEASONAL_VARIATION", "STABLE_UNMODIFIED"]
    assert data["is_verified_persistent"] is False
    print(f"  Hessarghatta: Verdict={data['verdict']} (Persistent False confirmed)")
    print("PASSED: Ecological reserve correctly rejected from permanent transformation.")

def test_temporary_disturbance_rejection():
    print("\n--- 5. Testing Temporary Disturbance Rejection ---")
    # Temporary crop clearing that reverts back
    temp_sequence = [
        {"date": "2023-04-15", "lulc": "Cropland", "ndvi": 0.55, "ndbi": -0.15, "confidence": 0.88},
        {"date": "2023-11-20", "lulc": "Cropland", "ndvi": 0.58, "ndbi": -0.18, "confidence": 0.90},
        {"date": "2024-04-15", "lulc": "Bare/Sparse land", "ndvi": 0.18, "ndbi": 0.12, "confidence": 0.82}, # temporary clearing
        {"date": "2024-11-20", "lulc": "Cropland", "ndvi": 0.52, "ndbi": -0.14, "confidence": 0.85}, # reverted!
        {"date": "2025-04-15", "lulc": "Cropland", "ndvi": 0.54, "ndbi": -0.15, "confidence": 0.87}
    ]
    payload = {
        "location_id": "TEST-TEMP-01",
        "observations": temp_sequence,
        "metadata": {"name": "Temporary Fallow Plot"}
    }
    r = httpx.post(f"{BASE_URL}/verify", json=payload, timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["verdict"] in ["TEMPORARY_DISTURBANCE", "SEASONAL_VARIATION"]
    assert data["is_verified_persistent"] is False
    print(f"  Temporary Event -> Verdict: {data['verdict']} (Verified Persistent: {data['is_verified_persistent']})")
    print("PASSED: Temporary reversion accurately detected and rejected.")

def test_uncertain_borderline_rejection():
    print("\n--- 6. Testing Uncertain / Low-Confidence Rejection ---")
    # Borderline confidence predictions near decision boundary
    uncertain_sequence = [
        {"date": "2023-04-15", "lulc": "Cropland", "ndvi": 0.50, "ndbi": -0.12, "confidence": 0.85, "probabilities": {"Cropland": 0.85}},
        {"date": "2023-11-20", "lulc": "Cropland", "ndvi": 0.52, "ndbi": -0.10, "confidence": 0.82, "probabilities": {"Cropland": 0.82}},
        {"date": "2024-04-15", "lulc": "Built-up", "ndvi": 0.25, "ndbi": 0.05, "confidence": 0.52, "probabilities": {"Built-up": 0.52}}, # low confidence
        {"date": "2024-11-20", "lulc": "Built-up", "ndvi": 0.24, "ndbi": 0.06, "confidence": 0.55, "probabilities": {"Built-up": 0.55}}, # low confidence
        {"date": "2025-04-15", "lulc": "Built-up", "ndvi": 0.22, "ndbi": 0.08, "confidence": 0.58, "probabilities": {"Built-up": 0.58}}  # low confidence
    ]
    payload = {
        "location_id": "TEST-UNCERTAIN-01",
        "observations": uncertain_sequence,
        "metadata": {"name": "Borderline Fringe Plot"}
    }
    r = httpx.post(f"{BASE_URL}/verify", json=payload, timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["verdict"] == "UNCERTAIN_BORDERLINE"
    assert data["is_verified_persistent"] is False
    print(f"  Borderline Event -> Verdict: {data['verdict']} (Mean Prob: {data['mean_posterior_probability']:.2f} < 0.70)")
    print("PASSED: Low-confidence classification rejected by probability stability criterion.")

def test_synthetic_persistent_deforestation():
    print("\n--- 7. Testing Synthetic Deforestation Verification ---")
    # Sustained tree clearing with permanent bare / built-up
    forest_loss_sequence = [
        {"date": "2022-04-15", "lulc": "Tree/Forest", "ndvi": 0.75, "ndbi": -0.45, "confidence": 0.95, "probabilities": {"Tree/Forest": 0.95}},
        {"date": "2022-11-20", "lulc": "Tree/Forest", "ndvi": 0.78, "ndbi": -0.48, "confidence": 0.96, "probabilities": {"Tree/Forest": 0.96}},
        {"date": "2023-04-15", "lulc": "Built-up", "ndvi": 0.10, "ndbi": 0.25, "confidence": 0.88, "probabilities": {"Built-up": 0.88}},
        {"date": "2023-11-20", "lulc": "Built-up", "ndvi": 0.08, "ndbi": 0.28, "confidence": 0.90, "probabilities": {"Built-up": 0.90}},
        {"date": "2024-04-15", "lulc": "Built-up", "ndvi": 0.07, "ndbi": 0.30, "confidence": 0.92, "probabilities": {"Built-up": 0.92}},
        {"date": "2024-11-20", "lulc": "Built-up", "ndvi": 0.06, "ndbi": 0.32, "confidence": 0.94, "probabilities": {"Built-up": 0.94}}
    ]
    payload = {
        "location_id": "TEST-DEFOREST-01",
        "observations": forest_loss_sequence,
        "metadata": {"name": "Cleared Forest Tract"}
    }
    r = httpx.post(f"{BASE_URL}/verify", json=payload, timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["verdict"] == "VERIFIED_PERSISTENT"
    assert data["is_verified_persistent"] is True
    assert data["spectral_corroborated"] is True
    print(f"  Deforestation -> Verdict: {data['verdict']} (P_persist: {data['persistence_score']:.3f}, Streak: {data['consecutive_observations']})")
    print("PASSED: Permanent forest clearing successfully verified.")

def test_verification_summary():
    print("\n--- 8. Testing GET /api/verification/summary ---")
    r = httpx.get(f"{BASE_URL}/summary", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["total_units_evaluated"] >= 8
    assert "verified_persistent_count" in data
    assert "verification_rate_pct" in data
    print(f"  Summary: Total={data['total_units_evaluated']}, Verified Persistent={data['verified_persistent_count']} ({data['verification_rate_pct']}%)")
    print("PASSED: Verification aggregated summary verified.")

if __name__ == "__main__":
    try:
        test_criteria()
        test_batch_units_verification()
        test_whitefield_persistent_verification()
        test_hessarghatta_seasonal_or_stable()
        test_temporary_disturbance_rejection()
        test_uncertain_borderline_rejection()
        test_synthetic_persistent_deforestation()
        test_verification_summary()
        print("\n===========================================================")
        print("ALL 8 PERSISTENT CHANGE VERIFICATION TESTS PASSED (PHASE 6)!")
        print("===========================================================")
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        sys.exit(1)
