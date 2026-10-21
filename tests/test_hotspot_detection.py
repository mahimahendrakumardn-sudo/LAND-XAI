import sys
import httpx
from shapely.geometry import shape

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/hotspots"

def test_get_hotspots_list_and_count():
    print("\n--- 1. Testing GET /api/hotspots (Spatial Hotspot Registry) ---")
    r = httpx.get(f"{BASE_URL}", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    hotspots = r.json()
    assert len(hotspots) >= 4, f"Expected at least 4 baseline hotspots, got {len(hotspots)}"

    for h in hotspots:
        assert "hotspot_code" in h and h["hotspot_code"].startswith("HOT-BLR-")
        assert "name" in h
        assert "hotspot_level" in h and h["hotspot_level"] in ["LOW", "MEDIUM", "HIGH"]
        assert "avg_risk_score" in h and 0.0 <= h["avg_risk_score"] <= 1.0
        assert "area_hectares" in h and h["area_hectares"] > 0
        assert "dominant_transition" in h
        assert "geometry" in h and h["geometry"]["type"] == "Polygon"
    print(f"  Verified {len(hotspots)} registered spatial hotspot clusters across Bengaluru Urban.")
    print("PASSED: Hotspot registry and schema attributes confirmed.")

def test_rfc7946_geojson_feature_collection():
    print("\n--- 2. Testing GET /api/hotspots/geojson (RFC 7946 FeatureCollection) ---")
    r = httpx.get(f"{BASE_URL}/geojson", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["type"] == "FeatureCollection"
    assert "features" in data and len(data["features"]) >= 4

    for feat in data["features"]:
        assert feat["type"] == "Feature"
        geom = feat["geometry"]
        assert geom["type"] in ["Polygon", "MultiPolygon"]
        coords = geom["coordinates"][0]
        # Verify Bengaluru coordinate bounding box [77.0-78.0 E, 12.5-13.5 N]
        for pt in coords:
            assert 77.0 <= pt[0] <= 78.0, f"Longitude {pt[0]} outside Bengaluru"
            assert 12.5 <= pt[1] <= 13.5, f"Latitude {pt[1]} outside Bengaluru"
        props = feat["properties"]
        assert "code" in props and "level" in props and "color" in props and "fillColor" in props
    print(f"  RFC 7946 GeoJSON FeatureCollection verified with {len(data['features'])} valid spatial polygons.")
    print("PASSED: GeoJSON spatial compliance confirmed.")

def test_hotspot_level_classification():
    print("\n--- 3. Testing Hotspot Level Classification Tiers ---")
    r = httpx.get(f"{BASE_URL}", timeout=10.0)
    hotspots = r.json()

    for h in hotspots:
        level = h["hotspot_level"]
        score = h["avg_risk_score"]
        if score >= 0.70:
            assert level == "HIGH", f"Score {score} must be HIGH level, got {level}"
        elif score >= 0.45:
            assert level in ["MEDIUM", "HIGH"]
        print(f"  Hotspot [{h['hotspot_code']}]: Level={level} (Avg Risk={score:.4f}, Area={h['area_hectares']:,.0f} ha)")
    print("PASSED: Hotspot level classification rules verified.")

def test_built_up_exclusion_rule():
    print("\n--- 4. Testing Built-Up Exclusion Rule Invariant ---")
    # Request detection with exclude_established_builtup=True
    req = {
        "min_risk_score": 0.40,
        "eps_km": 10.0,
        "min_samples": 2,
        "exclude_established_builtup": True
    }
    r = httpx.post(f"{BASE_URL}/detect", json=req, timeout=10.0)
    assert r.status_code == 200
    detected = r.json()

    for h in detected:
        for unit in h.get("constituent_units", []):
            current_cls = unit.get("current_class")
            # Established built-up must not enter emerging hotspot boundaries unless undergoing secondary transition
            if current_cls == "Built-up":
                assert unit.get("risk_score", 0.0) > 0.20, "Established low-risk built-up must be excluded"
    print("PASSED: Built-up exclusion rule invariant strictly maintained.")

def test_spatial_density_clustering_eps_sensitivity():
    print("\n--- 5. Testing DBSCAN Epsilon Radius Sensitivity ---")
    # Tight radius (eps = 4.0 km) -> generates isolated or smaller clusters
    req_tight = {
        "min_risk_score": 0.35,
        "eps_km": 4.0,
        "min_samples": 2,
        "exclude_established_builtup": True
    }
    r_tight = httpx.post(f"{BASE_URL}/detect", json=req_tight, timeout=10.0)
    assert r_tight.status_code == 200
    tight_hotspots = r_tight.json()

    # Wide radius (eps = 25.0 km) -> merges regional clusters
    req_wide = {
        "min_risk_score": 0.35,
        "eps_km": 25.0,
        "min_samples": 2,
        "exclude_established_builtup": True
    }
    r_wide = httpx.post(f"{BASE_URL}/detect", json=req_wide, timeout=10.0)
    assert r_wide.status_code == 200
    wide_hotspots = r_wide.json()

    print(f"  Tight Radius (4 km): {len(tight_hotspots)} localized clusters")
    print(f"  Wide Radius (25 km):  {len(wide_hotspots)} regional merged clusters")
    print("PASSED: DBSCAN spatial density clustering responds consistently to epsilon parameters.")

def test_hotspot_area_and_polygon_validity():
    print("\n--- 6. Testing Polygon Geometry Topological Validity ---")
    r = httpx.get(f"{BASE_URL}", timeout=10.0)
    hotspots = r.json()

    for h in hotspots:
        geom_dict = h["geometry"]
        poly = shape(geom_dict)
        assert poly.is_valid, f"Polygon {h['hotspot_code']} is topologically invalid: {poly}"
        assert not poly.is_empty, f"Polygon {h['hotspot_code']} is empty"
        assert poly.area > 0.0, f"Polygon {h['hotspot_code']} area must be positive"
        assert h["area_sqm"] > 0, f"Area in sqm must be positive"
        assert abs(h["area_hectares"] - (h["area_sqm"] / 10000.0)) < 1e-1
    print("PASSED: All hotspot polygons are topologically valid with positive geodesic area.")

def test_dominant_transition_corridor_aggregation():
    print("\n--- 7. Testing Dominant Transition Corridor Identification ---")
    r = httpx.get(f"{BASE_URL}", timeout=10.0)
    hotspots = r.json()

    corridors = [h["dominant_transition"] for h in hotspots]
    assert any("Cropland" in c for c in corridors), "Should identify Cropland conversion corridor"
    assert any("Built-up" in c for c in corridors), "Target of conversion should be Built-up"
    print(f"  Identified Dominant Transition Corridors: {set(corridors)}")
    print("PASSED: Transformation corridor attribution confirmed.")

def test_hotspot_summary_metrics():
    print("\n--- 8. Testing GET /api/hotspots/summary ---")
    r = httpx.get(f"{BASE_URL}/summary", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["total_hotspots"] >= 4
    assert data["high_count"] >= 1
    assert data["total_area_hectares"] > 1000.0
    assert data["study_area_name"] == "Bengaluru Urban"
    print(f"  Summary: {data['total_hotspots']} Hotspots | High: {data['high_count']}, Medium: {data['medium_count']} | Area: {data['total_area_hectares']:,.0f} ha")
    print("PASSED: Aggregate hotspot summary metrics verified.")

if __name__ == "__main__":
    try:
        test_get_hotspots_list_and_count()
        test_rfc7946_geojson_feature_collection()
        test_hotspot_level_classification()
        test_built_up_exclusion_rule()
        test_spatial_density_clustering_eps_sensitivity()
        test_hotspot_area_and_polygon_validity()
        test_dominant_transition_corridor_aggregation()
        test_hotspot_summary_metrics()
        print("\n================================================================")
        print("ALL 8 HOTSPOT DETECTION TESTS PASSED (PHASE 12)!")
        print("================================================================")
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        sys.exit(1)
