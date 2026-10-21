import sys
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/change"

def test_change_types():
    print("\n--- 1. Testing GET /api/change/types ---")
    r = httpx.get(f"{BASE_URL}/types", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    types = r.json()
    assert len(types) == 5, f"Expected 5 change types, got {len(types)}"
    names = [t["name"] for t in types]
    expected = ["sudden", "gradual", "seasonal", "persistent", "anomalous"]
    assert names == expected, f"Change types mismatch: {names}"
    for t in types:
        assert "criteria" in t and "badge_color" in t and "display_name" in t
    print("PASSED: 5 standardized change types verified (sudden, gradual, seasonal, persistent, anomalous).")

def test_persistence_levels():
    print("\n--- 2. Testing GET /api/change/persistence-levels ---")
    r = httpx.get(f"{BASE_URL}/persistence-levels", timeout=10.0)
    assert r.status_code == 200
    levels = r.json()
    assert len(levels) == 5
    level_names = [l["level"] for l in levels]
    expected = ["stable", "seasonal", "temporary", "uncertain", "persistent"]
    assert level_names == expected
    print("PASSED: 5 persistence levels verified (stable, seasonal, temporary, uncertain, persistent).")

def test_cube_trajectories():
    print("\n--- 3. Testing GET /api/change/trajectories ---")
    r = httpx.get(f"{BASE_URL}/trajectories", timeout=10.0)
    assert r.status_code == 200
    trajs = r.json()
    assert len(trajs) >= 8, f"Expected at least 8 spatial trajectories, got {len(trajs)}"
    for t in trajs:
        assert "location_id" in t
        assert "change_type" in t
        assert "persistence_level" in t
        assert "class_sequence" in t
        assert len(t["steps"]) >= 5
    print(f"PASSED: Retrieved {len(trajs)} spatial unit trajectories across data cube.")

def test_whitefield_trajectory():
    print("\n--- 4. Testing GET /api/change/trajectory/BLR-WHI-002 (Whitefield) ---")
    r = httpx.get(f"{BASE_URL}/trajectory/BLR-WHI-002", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["location_id"] == "BLR-WHI-002"
    assert data["net_change_detected"] is True
    assert data["latest_class"] == "Built-up"
    assert data["persistence_level"] == "persistent"
    assert data["ecological_severity"] > 0.40
    print(f"  Whitefield: Initial={data['initial_class']} -> Latest={data['latest_class']}")
    print(f"  Change Type: {data['change_type']}, Persistence: {data['persistence_level']}, Severity: {data['ecological_severity']}")
    print("PASSED: Whitefield urban expansion trajectory verified.")

def test_hessarghatta_biome():
    print("\n--- 5. Testing GET /api/change/trajectory/BLR-HES-008 (Hessarghatta) ---")
    r = httpx.get(f"{BASE_URL}/trajectory/BLR-HES-008", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["location_id"] == "BLR-HES-008"
    assert data["change_type"] in ["seasonal", "persistent"]
    assert data["persistence_level"] in ["seasonal", "stable"]
    print(f"  Hessarghatta: Change Type={data['change_type']}, Persistence={data['persistence_level']}")
    print("PASSED: Hessarghatta ecological reserve stability/seasonal behavior verified.")

def test_custom_sudden_detection():
    print("\n--- 6. Testing POST /api/change/detect (Sudden Lake Encroachment) ---")
    payload = {
        "location_id": "TEST-WETLAND-01",
        "metadata": {"name": "Encroached Lake Bed", "zone": "Wetland Fringe"},
        "observations": [
            {"date": "2023-04-15", "season": "pre_monsoon", "lulc": "Water", "ndvi": -0.30, "ndbi": -0.25, "ndwi": 0.65, "confidence": 0.95},
            {"date": "2023-11-20", "season": "post_monsoon", "lulc": "Water", "ndvi": -0.28, "ndbi": -0.20, "ndwi": 0.60, "confidence": 0.92},
            {"date": "2024-04-15", "season": "pre_monsoon", "lulc": "Built-up", "ndvi": 0.05, "ndbi": 0.28, "ndwi": -0.35, "confidence": 0.88},
            {"date": "2024-11-20", "season": "post_monsoon", "lulc": "Built-up", "ndvi": 0.06, "ndbi": 0.30, "ndwi": -0.38, "confidence": 0.90},
            {"date": "2025-04-15", "season": "pre_monsoon", "lulc": "Built-up", "ndvi": 0.04, "ndbi": 0.32, "ndwi": -0.40, "confidence": 0.92}
        ]
    }
    r = httpx.post(f"{BASE_URL}/detect", json=payload, timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["net_change_detected"] is True
    assert data["initial_class"] == "Water"
    assert data["latest_class"] == "Built-up"
    assert data["change_type"] in ["sudden", "persistent"]
    assert data["ecological_severity"] >= 0.90, f"Water -> Built-up severity should be >= 0.90, got {data['ecological_severity']}"
    print(f"  Detected: {data['initial_class']} -> {data['latest_class']} (Severity: {data['ecological_severity']}, Change Type: {data['change_type']})")
    print("PASSED: Sudden high-severity aquatic encroachment detected.")

def test_pairwise_change():
    print("\n--- 7. Testing POST /api/change/detect/pairwise ---")
    payload = {
        "obs1": {
            "date": "2023-01-10",
            "lulc": "Cropland",
            "ndvi": 0.62,
            "ndbi": -0.22,
            "ndwi": -0.15
        },
        "obs2": {
            "date": "2024-01-15",
            "lulc": "Built-up",
            "ndvi": 0.12,
            "ndbi": 0.25,
            "ndwi": -0.30
        }
    }
    r = httpx.post(f"{BASE_URL}/detect/pairwise", json=payload, timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["is_changed"] is True
    assert data["from_class"] == "Cropland"
    assert data["to_class"] == "Built-up"
    assert data["spectral_diff"]["delta_ndvi"] < -0.40
    assert data["spectral_diff"]["delta_ndbi"] > 0.40
    assert data["ecological_severity"] >= 0.70
    print(f"  Bi-Temporal Diff: Delta NDVI={data['spectral_diff']['delta_ndvi']}, Delta NDBI={data['spectral_diff']['delta_ndbi']}")
    print(f"  Ecological Severity: {data['ecological_severity']}")
    print("PASSED: Pairwise bi-temporal change metrics validated.")

def test_change_summary():
    print("\n--- 8. Testing GET /api/change/summary ---")
    r = httpx.get(f"{BASE_URL}/summary", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["total_units_analyzed"] >= 8
    assert "change_type_breakdown" in data
    assert "persistence_level_breakdown" in data
    assert "dominant_transitions" in data
    print(f"  Total Units: {data['total_units_analyzed']}, Transformed: {data['total_transformed_units']} ({data['transformation_rate_pct']}%)")
    print(f"  Change Types: {data['change_type_breakdown']}")
    print("PASSED: System-level change summary statistics confirmed.")

if __name__ == "__main__":
    try:
        test_change_types()
        test_persistence_levels()
        test_cube_trajectories()
        test_whitefield_trajectory()
        test_hessarghatta_biome()
        test_custom_sudden_detection()
        test_pairwise_change()
        test_change_summary()
        print("\n=======================================================")
        print("ALL 8 TEMPORAL CHANGE DETECTION TESTS PASSED (PHASE 5)!")
        print("=======================================================")
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        sys.exit(1)
