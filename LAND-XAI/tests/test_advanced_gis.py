"""
Automated Test Suite for Phase 16: Advanced GIS Dashboard.
Validates multi-temporal timeline exploration, RFC 7946 GeoJSON vector overlays
(Events, Hotspots, Risk Stations, Early Warning Alerts, Administrative Bounds),
point coordinate inspection (NDVI/NDWI/NDBI time-series), and bi-temporal comparison engine.
"""

import sys
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/gis"


def test_gis_timeline_and_catalog():
    print("\n--- 1. Testing GET /api/gis/timeline (Temporal Epochs & Layer Catalog) ---")
    r = httpx.get(f"{BASE_URL}/timeline", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()

    assert data["available_years"] == [2022, 2023, 2024, 2025, 2026]
    assert data["default_baseline_year"] == 2022
    assert data["default_current_year"] == 2026
    assert data["study_area"] == "Bengaluru Urban"
    assert len(data["supported_layers"]) >= 5

    layer_ids = {l["id"] for l in data["supported_layers"]}
    assert {"events", "hotspots", "risk_stations", "alerts", "boundary"}.issubset(layer_ids)

    print(f"  Available Epochs: {data['available_years']} | Default: {data['default_baseline_year']} -> {data['default_current_year']}")
    print(f"  Cataloged Layers: {len(data['supported_layers'])} active GIS layers.")
    print("PASSED: GIS timeline and layer catalog verified.")


def test_vector_layers_rfc7946():
    print("\n--- 2. Testing GET /api/gis/layers (RFC 7946 GeoJSON Vector Overlays) ---")
    r = httpx.get(f"{BASE_URL}/layers?epoch_year=2026", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    res = r.json()

    assert "layers" in res and "feature_counts" in res
    layers = res["layers"]

    # Validate Boundary FeatureCollection
    assert "boundary" in layers
    assert layers["boundary"]["type"] == "FeatureCollection"
    assert len(layers["boundary"]["features"]) >= 1
    assert layers["boundary"]["features"][0]["geometry"]["type"] == "Polygon"

    # Validate Events FeatureCollection
    assert "events" in layers
    assert layers["events"]["type"] == "FeatureCollection"
    assert len(layers["events"]["features"]) >= 1

    # Validate Risk Stations FeatureCollection
    assert "risk_stations" in layers
    assert layers["risk_stations"]["type"] == "FeatureCollection"
    assert len(layers["risk_stations"]["features"]) == 8

    print(f"  Feature Counts: {res['feature_counts']}")
    print("PASSED: RFC 7946 GeoJSON vector layer collections verified.")


def test_hotspot_cluster_polygons():
    print("\n--- 3. Testing Hotspot Cluster GeoJSON Polygon Geometries ---")
    r = httpx.get(f"{BASE_URL}/layers?include_hotspots=true", timeout=10.0)
    assert r.status_code == 200
    layers = r.json()["layers"]

    assert "hotspots" in layers
    hotspots_fc = layers["hotspots"]
    assert hotspots_fc["type"] == "FeatureCollection"
    assert len(hotspots_fc["features"]) >= 4

    for feat in hotspots_fc["features"]:
        geom = feat["geometry"]
        props = feat["properties"]
        assert geom["type"] in ["Polygon", "MultiPolygon"]
        level = props.get("hotspot_level") or props.get("level")
        assert level in ["HIGH", "MEDIUM", "LOW"]
        risk_score = props.get("risk_score") or props.get("avg_risk_score")
        assert risk_score is not None and risk_score > 0
        assert "dominant_transition" in props

        # Verify coordinates within Karnataka / Bengaluru bounds
        poly_coords = geom["coordinates"][0]
        for pt in poly_coords:
            assert 77.0 <= pt[0] <= 78.5, f"Longitude {pt[0]} out of bounds"
            assert 12.0 <= pt[1] <= 13.8, f"Latitude {pt[1]} out of bounds"

    print(f"  Verified {len(hotspots_fc['features'])} valid spatial polygon hotspot clusters.")
    print("PASSED: Hotspot polygon geometries verified.")


def test_spatial_point_inspection():
    print("\n--- 4. Testing POST /api/gis/inspect (Interactive Spatial Point Inspection) ---")
    # Coordinates near Whitefield, Bengaluru
    payload = {
        "latitude": 12.9698,
        "longitude": 77.7499,
        "max_distance_km": 25.0
    }
    r = httpx.post(f"{BASE_URL}/inspect", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    insp = r.json()

    assert "BLR-WHI-002" in insp["nearest_station_id"]
    assert "Whitefield" in insp["nearest_station_name"]
    assert insp["distance_km"] < 2.0  # Should be very close
    assert insp["risk_level"] in ["HIGH", "MEDIUM", "LOW"]
    assert len(insp["spectral_profile"]) >= 5
    assert len(insp["trajectory"]) >= 1

    # Verify spectral indices exist for all epochs
    for pt in insp["spectral_profile"]:
        assert "ndvi" in pt and "ndbi" in pt and "ndwi" in pt
        assert -1.0 <= pt["ndvi"] <= 1.0
        assert -1.0 <= pt["ndbi"] <= 1.0

    print(f"  Nearest Station: {insp['nearest_station_name']} ({insp['distance_km']} km away).")
    print(f"  Multi-Epoch Trajectory: {' -> '.join(insp['trajectory'])} | Risk: {insp['risk_level']} ({insp['risk_score_3yr']})")
    print("PASSED: Coordinate inspection and multi-epoch profile verified.")


def test_bitemporal_comparison_baseline_current():
    print("\n--- 5. Testing POST /api/gis/bitemporal (2022 Baseline vs 2026 Current) ---")
    payload = {
        "year_a": 2022,
        "year_b": 2026,
        "study_area": "Bengaluru Urban"
    }
    r = httpx.post(f"{BASE_URL}/bitemporal", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    comp = r.json()

    assert comp["year_a"] == 2022 and comp["year_b"] == 2026
    assert comp["total_units_analyzed"] >= 8
    assert len(comp["top_transitions"]) > 0
    assert comp["net_builtup_gain_pct"] >= 0.0
    assert len(comp["corridor_insights"]) >= 3

    print(f"  Bi-Temporal Horizon: {comp['year_a']} vs {comp['year_b']}")
    print(f"  Net Built-up Expansion: {comp['net_builtup_gain_pct']}% | Veg Loss: {comp['vegetation_loss_pct']}%")
    print(f"  Top Transition: {comp['top_transitions'][0]['transition']} ({comp['top_transitions'][0]['count']} units)")
    print("PASSED: Bi-temporal comparative analysis verified.")


def test_bitemporal_intermediate_epochs():
    print("\n--- 6. Testing POST /api/gis/bitemporal (Intermediate Epochs 2023 vs 2025) ---")
    payload = {
        "year_a": 2023,
        "year_b": 2025,
        "study_area": "Bengaluru Urban"
    }
    r = httpx.post(f"{BASE_URL}/bitemporal", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    comp = r.json()

    assert comp["year_a"] == 2023 and comp["year_b"] == 2025
    assert comp["total_units_analyzed"] >= 8
    assert "transition_summary" in comp
    print("PASSED: Intermediate epoch bi-temporal comparison confirmed.")


def test_epoch_filtered_layer_consistency():
    print("\n--- 7. Testing Temporal Epoch Layer Filtering (Historical 2023) ---")
    r_hist = httpx.get(f"{BASE_URL}/layers?epoch_year=2023", timeout=10.0)
    r_curr = httpx.get(f"{BASE_URL}/layers?epoch_year=2026", timeout=10.0)

    assert r_hist.status_code == 200 and r_curr.status_code == 200
    hist_counts = r_hist.json()["feature_counts"]
    curr_counts = r_curr.json()["feature_counts"]

    # Historical epoch should not contain events detected strictly in the future
    assert hist_counts["events"] <= curr_counts["events"]
    print(f"  Events in 2023: {hist_counts['events']} <= Events in 2026: {curr_counts['events']}")
    print("PASSED: Temporal epoch filtering consistency confirmed.")


def test_point_inspection_perimeter():
    print("\n--- 8. Testing Spatial Point Inspection at Bellandur Wetland Buffer ---")
    # Coordinates at Bellandur-Varthur Lake wetland buffer
    payload = {
        "latitude": 12.9362,
        "longitude": 77.6741,
        "max_distance_km": 15.0
    }
    r = httpx.post(f"{BASE_URL}/inspect", json=payload, timeout=10.0)
    assert r.status_code == 200
    insp = r.json()

    assert "BLR-BEL-007" in insp["nearest_station_id"]
    assert "Bellandur" in insp["nearest_station_name"]
    assert insp["zone"] == "Wetland Ecology"
    assert insp["distance_km"] < 1.0

    print(f"  Inspected Wetland Station: {insp['nearest_station_name']} | Zone: {insp['zone']}")
    print("PASSED: Perimeter ecological station inspection verified.")


if __name__ == "__main__":
    test_gis_timeline_and_catalog()
    test_vector_layers_rfc7946()
    test_hotspot_cluster_polygons()
    test_spatial_point_inspection()
    test_bitemporal_comparison_baseline_current()
    test_bitemporal_intermediate_epochs()
    test_epoch_filtered_layer_consistency()
    test_point_inspection_perimeter()
    print("\n" + "=" * 64)
    print("ALL 8 ADVANCED GIS DASHBOARD TESTS PASSED (PHASE 16)!")
    print("=" * 64)
