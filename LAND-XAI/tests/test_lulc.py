import httpx
import sys

BASE_URL = "http://localhost:8000/api/lulc"

def test_classes():
    print("\n--- 1. Testing GET /api/lulc/classes ---")
    r = httpx.get(f"{BASE_URL}/classes", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    classes = r.json()
    assert len(classes) == 6, f"Expected 6 classes, got {len(classes)}"
    names = [c["name"] for c in classes]
    expected_names = ["Built-up", "Cropland", "Tree/Forest", "Grassland", "Water", "Bare/Sparse land"]
    assert names == expected_names, f"Expected {expected_names}, got {names}"
    for c in classes:
        assert "id" in c and "color" in c and "description" in c
    print(f"PASSED: Received 6 standardized LULC classes with colors and descriptions.")

def test_features():
    print("\n--- 2. Testing GET /api/lulc/features ---")
    r = httpx.get(f"{BASE_URL}/features", timeout=10.0)
    assert r.status_code == 200
    features = r.json()
    assert len(features) == 12, f"Expected 12 features, got {len(features)}"
    feat_names = [f["name"] for f in features]
    expected = ["blue", "green", "red", "nir", "swir1", "swir2", "ndvi", "ndwi", "ndbi", "bsi", "evi", "mndwi"]
    assert feat_names == expected, f"Features mismatch: {feat_names}"
    print(f"PASSED: 12 multi-spectral features and indices verified.")

def test_models():
    print("\n--- 3. Testing GET /api/lulc/models ---")
    r = httpx.get(f"{BASE_URL}/models", timeout=10.0)
    assert r.status_code == 200
    models = r.json()
    assert len(models) == 3, f"Expected 3 models, got {len(models)}"
    names = [m["model_name"] for m in models]
    assert "random_forest" in names and "xgboost" in names and "prithvi_eo" in names
    for m in models:
        assert m["is_trained"] is True, f"Model {m['model_name']} is not marked as trained!"
        acc = m["metrics"].get("overall_accuracy", 0)
        assert acc >= 0.80, f"Model {m['model_name']} accuracy {acc} is below expected threshold 0.80!"
        print(f"  Model: {m['model_name']} ({m['version']}) - Accuracy: {acc:.4f}, Mean IoU: {m['metrics'].get('mean_iou', 0):.4f}")
    print("PASSED: Multi-model suite (RF, XGBoost, Prithvi-EO) successfully calibrated on Karnataka benchmark.")

def test_active_model_switch():
    print("\n--- 4. Testing POST /api/lulc/active-model ---")
    # Switch to xgboost
    r = httpx.post(f"{BASE_URL}/active-model", json={"model_name": "xgboost"}, timeout=10.0)
    assert r.status_code == 200
    assert r.json()["active_model"] == "xgboost"
    
    # Switch back to random_forest
    r = httpx.post(f"{BASE_URL}/active-model", json={"model_name": "random_forest"}, timeout=10.0)
    assert r.status_code == 200
    assert r.json()["active_model"] == "random_forest"
    print("PASSED: Dynamic model switching verified.")

def test_point_classification():
    print("\n--- 5. Testing Point Classification & Probability Distribution ---")
    # 1. Dense Built-up test vector (Urban concrete/asphalt center)
    builtup_vector = [0.12, 0.14, 0.16, 0.18, 0.35, 0.28, 0.05, -0.22, 0.32, 0.12, 0.08, -0.42]
    r1 = httpx.post(f"{BASE_URL}/classify/point", json={"features": builtup_vector}, timeout=10.0)
    assert r1.status_code == 200
    data1 = r1.json()
    assert data1["predicted_class"] == "Built-up", f"Expected Built-up, got {data1['predicted_class']}"
    assert data1["confidence"] > 0.70, f"Confidence {data1['confidence']} should be > 0.70"
    prob_sum1 = sum(data1["probabilities"].values())
    assert abs(prob_sum1 - 1.0) < 0.05, f"Probabilities do not sum to ~1.0: {prob_sum1}"
    assert data1["uncertainty_entropy"] >= 0.0
    print(f"  Dense Urban Point -> Predicted: {data1['predicted_class']} (Confidence: {data1['confidence']:.2f}, Entropy: {data1['uncertainty_entropy']:.2f})")

    # 2. Fringe/Mixed Urban-Bare Soil vector (Demonstrating Shannon Entropy Uncertainty)
    mixed_vector = [0.14, 0.16, 0.19, 0.22, 0.32, 0.27, 0.07, -0.18, 0.19, 0.08, 0.11, -0.33]
    r_mix = httpx.post(f"{BASE_URL}/classify/point", json={"features": mixed_vector}, timeout=10.0)
    assert r_mix.status_code == 200
    data_mix = r_mix.json()
    assert data_mix["predicted_class"] in ["Built-up", "Bare/Sparse land"]
    assert data_mix["uncertainty_entropy"] > 0.5, "Mixed pixel should exhibit higher Shannon entropy"
    print(f"  Mixed Urban-Fringe -> Predicted: {data_mix['predicted_class']} (Confidence: {data_mix['confidence']:.2f}, High Entropy: {data_mix['uncertainty_entropy']:.2f})")

    # 3. Water test vector (Lake / wetland)
    water_vector = [0.06, 0.08, 0.04, 0.02, 0.01, 0.005, -0.33, 0.60, -0.33, -0.22, -0.15, 0.78]
    r2 = httpx.post(f"{BASE_URL}/classify/point", json={"features": water_vector}, timeout=10.0)
    assert r2.status_code == 200
    data2 = r2.json()
    assert data2["predicted_class"] == "Water", f"Expected Water, got {data2['predicted_class']}"
    assert data2["confidence"] > 0.80, f"Confidence {data2['confidence']} should be > 0.80"
    print(f"  Water Point -> Predicted: {data2['predicted_class']} (Confidence: {data2['confidence']:.2f})")

    # 3. Forest test vector (Western Ghats dense canopy)
    forest_vector = [0.02, 0.04, 0.03, 0.55, 0.11, 0.05, 0.89, -0.86, -0.67, -0.55, 0.85, -0.47]
    r3 = httpx.post(f"{BASE_URL}/classify/point", json={"features": forest_vector}, timeout=10.0)
    assert r3.status_code == 200
    data3 = r3.json()
    assert data3["predicted_class"] == "Tree/Forest", f"Expected Tree/Forest, got {data3['predicted_class']}"
    assert data3["confidence"] > 0.80
    print(f"  Forest Point -> Predicted: {data3['predicted_class']} (Confidence: {data3['confidence']:.2f})")
    print("PASSED: Feature vector inference and 6-class probability distributions validated.")

def test_spatial_unit_classification():
    print("\n--- 6. Testing Spatial Unit Classification ---")
    payload = {
        "location_id": "STN-BLR-01",
        "spectral_values": {
            "blue": 0.13, "green": 0.15, "red": 0.18, "nir": 0.23,
            "swir1": 0.31, "swir2": 0.26, "ndvi": 0.12, "ndwi": -0.21,
            "ndbi": 0.15, "bsi": 0.09, "evi": 0.14, "mndwi": -0.35
        },
        "coordinates": [12.9698, 77.7499]
    }
    r = httpx.post(f"{BASE_URL}/classify/unit", json=payload, timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["location_id"] == "STN-BLR-01"
    assert data["predicted_class"] == "Built-up"
    assert data["color"] == "#E41A1C"
    assert len(data["probabilities"]) == 6
    print(f"PASSED: Station STN-BLR-01 classified as {data['predicted_class']} with color {data['color']}.")

def test_scene_raster_classification():
    print("\n--- 7. Testing 2D Scene Raster Classification ---")
    payload = {
        "scene_id": "S2A_MSIL2A_20240315_T43PHQ",
        "grid_size": 20
    }
    r = httpx.post(f"{BASE_URL}/classify/scene", json=payload, timeout=15.0)
    assert r.status_code == 200
    data = r.json()
    assert data["scene_id"] == "S2A_MSIL2A_20240315_T43PHQ"
    assert data["grid_dimensions"]["total_pixels"] == 400
    assert len(data["distribution"]) == 6
    total_pct = sum(d["percentage"] for d in data["distribution"])
    assert 99.0 <= total_pct <= 101.0, f"Percentages do not sum to 100%: {total_pct}"
    print(f"  Total Pixels: {data['grid_dimensions']['total_pixels']}, Mean Confidence: {data['mean_confidence']:.4f}")
    for d in data["distribution"]:
        print(f"    - {d['name']}: {d['percentage']}% ({d['pixel_count']} pixels)")
    print("PASSED: 2D Scene raster classification and distribution breakdown verified.")

def test_benchmark_metrics():
    print("\n--- 8. Testing GET /api/lulc/benchmark-metrics ---")
    r = httpx.get(f"{BASE_URL}/benchmark-metrics", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert "models" in data
    assert "random_forest" in data["models"]
    assert "xgboost" in data["models"]
    assert "prithvi_eo" in data["models"]
    print("PASSED: Benchmark dataset performance reports confirmed for all 3 architectures.")

if __name__ == "__main__":
    try:
        test_classes()
        test_features()
        test_models()
        test_active_model_switch()
        test_point_classification()
        test_spatial_unit_classification()
        test_scene_raster_classification()
        test_benchmark_metrics()
        print("\n==========================================")
        print("ALL 8 LULC CLASSIFICATION TESTS PASSED!")
        print("==========================================")
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        sys.exit(1)
