import sys
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/risk"

def test_get_risk_features_metadata():
    print("\n--- 1. Testing GET /api/risk/features (8 Standardized Features) ---")
    r = httpx.get(f"{BASE_URL}/features", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    features = r.json()
    assert len(features) == 8, f"Expected 8 standardized features, got {len(features)}"

    feature_names = [f["name"] for f in features]
    expected_names = [
        "neighborhood_built_up_density",
        "road_corridor_proximity_score",
        "vegetation_loss_trend",
        "buildup_index_trend",
        "transition_frequency",
        "historical_persistence_vulnerability",
        "water_buffer_proximity_score",
        "current_class_vulnerability"
    ]
    for exp in expected_names:
        assert exp in feature_names, f"Missing feature: {exp}"

    for f in features:
        assert "label" in f and "description" in f and "unit" in f and "impact" in f
    print(f"  All 8 predictive features verified with scientific metadata & physical impact definitions.")
    print("PASSED: Risk feature definitions and metadata confirmed.")

def test_get_risk_models_and_validation_metrics():
    print("\n--- 2. Testing GET /api/risk/models (RF and XGBoost Calibration) ---")
    r = httpx.get(f"{BASE_URL}/models", timeout=10.0)
    assert r.status_code == 200
    models = r.json()
    assert len(models) == 2, f"Expected 2 models, got {len(models)}"

    model_names = [m["model_name"] for m in models]
    assert "random_forest" in model_names
    assert "xgboost" in model_names

    for m in models:
        assert m["is_trained"] is True, f"Model {m['model_name']} should be trained"
        metrics = m["metrics"]
        assert metrics["accuracy"] >= 0.75, f"{m['model_name']} accuracy too low: {metrics['accuracy']}"
        assert metrics["f1_score"] >= 0.70, f"{m['model_name']} F1 too low: {metrics['f1_score']}"
        assert metrics["roc_auc"] >= 0.80, f"{m['model_name']} ROC-AUC too low: {metrics['roc_auc']}"
        print(f"  Model [{m['model_name']}] ({m['version']}): Accuracy={metrics['accuracy']}, F1={metrics['f1_score']}, ROC-AUC={metrics['roc_auc']}")
    print("PASSED: Multi-model calibration and benchmark validation metrics confirmed.")

def test_get_stations_risk_spatial_coverage():
    print("\n--- 3. Testing GET /api/risk/stations (8 Bengaluru Stations Coverage) ---")
    r = httpx.get(f"{BASE_URL}/stations", timeout=10.0)
    assert r.status_code == 200
    stations = r.json()
    assert len(stations) == 8, f"Expected 8 stations, got {len(stations)}"

    for s in stations:
        assert "station_id" in s and s["station_id"].startswith("BLR-")
        assert "coordinates" in s and len(s["coordinates"]) == 2
        assert 77.0 <= s["coordinates"][0] <= 78.0  # Longitude in Bengaluru
        assert 12.5 <= s["coordinates"][1] <= 13.5  # Latitude in Bengaluru
        assert "risk_score" in s and 0.0 <= s["risk_score"] <= 1.0
        assert s["risk_level"] in ["LOW", "MEDIUM", "HIGH"]
    print(f"  Evaluated {len(stations)} spatial stations across North, East, South, and West Bengaluru corridors.")
    print("PASSED: Spatial stations risk evaluation and coverage verified.")

def test_continuous_risk_scoring_and_tier_mapping():
    print("\n--- 4. Testing Risk Tier Categorization Logic ---")
    r = httpx.get(f"{BASE_URL}/stations", timeout=10.0)
    stations = r.json()

    for s in stations:
        score = s["risk_score"]
        tier = s["risk_level"]
        if score < 0.35:
            assert tier == "LOW", f"Score {score} should be LOW, got {tier}"
        elif score < 0.65:
            assert tier == "MEDIUM", f"Score {score} should be MEDIUM, got {tier}"
        else:
            assert tier == "HIGH", f"Score {score} should be HIGH, got {tier}"
    print("PASSED: Continuous risk score strictly maps to scientific risk tiers [LOW, MEDIUM, HIGH].")

def test_multi_horizon_projections():
    print("\n--- 5. Testing Multi-Horizon Projections (1-Year, 3-Year, 5-Year Outlook) ---")
    r = httpx.get(f"{BASE_URL}/station/BLR-BEL-007", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    horizons = data["horizons"]
    assert len(horizons) == 3, f"Expected 3 horizon projections, got {len(horizons)}"

    h1 = horizons[0]
    h3 = horizons[1]
    h5 = horizons[2]

    assert h1["horizon_years"] == 1
    assert h3["horizon_years"] == 3
    assert h5["horizon_years"] == 5

    # Risk should monotonically increase over time for high-pressure parcels
    assert h1["risk_score"] <= h3["risk_score"] <= h5["risk_score"]
    print(f"  BLR-BEL-007 Outlook: 1-Year={h1['risk_score']} ({h1['risk_level']}), 3-Year={h3['risk_score']} ({h3['risk_level']}), 5-Year={h5['risk_score']} ({h5['risk_level']})")
    print("PASSED: Multi-horizon compounding risk projections verified.")

def test_feature_attribution_rankings():
    print("\n--- 6. Testing Feature Attribution & Top Contributors ---")
    r = httpx.get(f"{BASE_URL}/station/BLR-YEL-006", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    top = data["top_contributors"]
    assert len(top) > 0

    top_feature = top[0]
    assert "feature_name" in top_feature
    assert "contribution_score" in top_feature
    assert "direction" in top_feature
    assert top_feature["contribution_score"] > 0.0
    print(f"  BLR-YEL-006 Primary Driver: {top_feature['label']} (Contribution: +{top_feature['contribution_score']})")
    print("PASSED: Local feature attribution and risk driver ranking confirmed.")

def test_established_builtup_invariance():
    print("\n--- 7. Testing Established Built-Up Risk Invariance ---")
    r = httpx.get(f"{BASE_URL}/station/BLR-WHI-002", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["current_class"] == "Built-up"
    assert data["risk_score"] <= 0.05
    assert data["risk_level"] == "LOW"
    print(f"  BLR-WHI-002 Established Built-up: Risk Score={data['risk_score']} (LOW)")
    print("PASSED: Built-up parcels correctly identified as zero/low transformation risk targets.")

def test_custom_feature_inference():
    print("\n--- 8. Testing POST /api/risk/predict (Custom High vs Low Pressure Scenarios) ---")
    # High pressure scenario (corridor expansion)
    high_pressure_req = {
        "current_class": "Cropland",
        "horizon_years": 3,
        "model_name": "ensemble",
        "custom_features": {
            "neighborhood_built_up_density": 0.85,
            "road_corridor_proximity_score": 0.90,
            "vegetation_loss_trend": 0.70,
            "buildup_index_trend": 0.65,
            "transition_frequency": 0.67,
            "historical_persistence_vulnerability": 0.75,
            "water_buffer_proximity_score": 0.50,
            "current_class_vulnerability": 0.72
        }
    }
    r_high = httpx.post(f"{BASE_URL}/predict", json=high_pressure_req, timeout=10.0)
    assert r_high.status_code == 200
    res_high = r_high.json()
    assert res_high["risk_level"] == "HIGH", f"Expected HIGH, got {res_high['risk_level']}"
    assert res_high["risk_score"] >= 0.70

    # Low pressure scenario (pristine interior forest reserve)
    low_pressure_req = {
        "current_class": "Tree/Forest",
        "horizon_years": 3,
        "model_name": "ensemble",
        "custom_features": {
            "neighborhood_built_up_density": 0.05,
            "road_corridor_proximity_score": 0.08,
            "vegetation_loss_trend": 0.02,
            "buildup_index_trend": 0.01,
            "transition_frequency": 0.0,
            "historical_persistence_vulnerability": 0.10,
            "water_buffer_proximity_score": 0.10,
            "current_class_vulnerability": 0.35
        }
    }
    r_low = httpx.post(f"{BASE_URL}/predict", json=low_pressure_req, timeout=10.0)
    assert r_low.status_code == 200
    res_low = r_low.json()
    assert res_low["risk_level"] == "LOW", f"Expected LOW, got {res_low['risk_level']}"
    assert res_low["risk_score"] < 0.35

    print(f"  High Pressure Scenario: Score={res_high['risk_score']} ({res_high['risk_level']})")
    print(f"  Low Pressure Scenario:  Score={res_low['risk_score']} ({res_low['risk_level']})")
    print("PASSED: On-demand inference accurately discriminates high vs low risk parcels.")

if __name__ == "__main__":
    try:
        test_get_risk_features_metadata()
        test_get_risk_models_and_validation_metrics()
        test_get_stations_risk_spatial_coverage()
        test_continuous_risk_scoring_and_tier_mapping()
        test_multi_horizon_projections()
        test_feature_attribution_rankings()
        test_established_builtup_invariance()
        test_custom_feature_inference()
        print("\n================================================================")
        print("ALL 8 FUTURE TRANSFORMATION RISK TESTS PASSED (PHASE 11)!")
        print("================================================================")
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        sys.exit(1)
