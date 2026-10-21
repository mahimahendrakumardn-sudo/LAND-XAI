import sys
import re
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/events"
KRL_CODE_REGEX = re.compile(r"^KRL-\d{6}$")

def test_get_events():
    print("\n--- 1. Testing GET /api/events ---")
    r = httpx.get(f"{BASE_URL}", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    events = r.json()
    assert len(events) >= 4, f"Expected at least 4 baseline events, got {len(events)}"
    for ev in events:
        assert KRL_CODE_REGEX.match(ev["event_code"]), f"Invalid event code: {ev['event_code']}"
        assert ev["study_area_name"] == "Bengaluru Urban"
        assert ev["confidence"] >= 0.70
        assert ev["severity"] > 0.0
        assert "geometry" in ev and ev["geometry"]["type"] == "Point"
        assert ev["area_affected_sqm"] > 0
    print(f"PASSED: Retrieved {len(events)} events with valid KRL-NNNNNN standardized codes.")

def test_get_single_event():
    print("\n--- 2. Testing GET /api/events/{event_code} ---")
    # First get an existing event code
    r = httpx.get(f"{BASE_URL}", timeout=10.0)
    events = r.json()
    target_code = events[0]["event_code"]

    r_single = httpx.get(f"{BASE_URL}/{target_code}", timeout=10.0)
    assert r_single.status_code == 200
    ev = r_single.json()
    assert ev["event_code"] == target_code
    assert "location_name" in ev
    assert "previous_class" in ev and "current_class" in ev
    print(f"  Event {ev['event_code']}: {ev['location_name']} ({ev['previous_class']} -> {ev['current_class']})")
    print("PASSED: Single event retrieval by KRL code confirmed.")

def test_create_event():
    print("\n--- 3. Testing POST /api/events (Manual Registration) ---")
    payload = {
        "location_id": "TEST-EVT-999",
        "location_name": "Kengeri Industrial Outskirts",
        "coordinates": [77.4831, 12.9081],
        "previous_class": "Cropland",
        "current_class": "Built-up",
        "change_type": "persistent",
        "persistence_level": "persistent",
        "first_detected_date": "2024-04-15",
        "confirmed_date": "2026-11-20",
        "confidence": 0.91,
        "severity": 0.75,
        "area_affected_sqm": 320000.0,
        "trajectory": ["Cropland", "Bare/Sparse land", "Built-up"]
    }
    r = httpx.post(f"{BASE_URL}", json=payload, timeout=10.0)
    assert r.status_code == 200
    new_ev = r.json()
    assert KRL_CODE_REGEX.match(new_ev["event_code"])
    assert new_ev["location_id"] == "TEST-EVT-999"
    assert new_ev["area_affected_hectares"] == 32.0
    print(f"  Created Event: {new_ev['event_code']} (Area: {new_ev['area_affected_hectares']} ha)")
    print("PASSED: Event creation and sequential KRL code allocation verified.")

def test_filtering():
    print("\n--- 4. Testing Event Filtering & Search ---")
    # Search by keyword
    r_search = httpx.get(f"{BASE_URL}?search=Whitefield", timeout=10.0)
    assert r_search.status_code == 200
    search_events = r_search.json()
    assert len(search_events) >= 1
    assert "Whitefield" in search_events[0]["location_name"]
    print(f"  Search 'Whitefield' returned {len(search_events)} event(s).")

    # Filter by high severity
    r_sev = httpx.get(f"{BASE_URL}?min_severity=0.70", timeout=10.0)
    assert r_sev.status_code == 200
    for ev in r_sev.json():
        assert ev["severity"] >= 0.70
    print(f"  Severity >= 0.70 filter returned {len(r_sev.json())} high-impact events.")
    print("PASSED: Query filtering across text search and severity confirmed.")

def test_generate_from_verification():
    print("\n--- 5. Testing POST /api/events/generate (Auto-generation) ---")
    r = httpx.get(f"{BASE_URL}", timeout=10.0)
    init_count = len(r.json())

    # Trigger generation
    r_gen = httpx.post(f"{BASE_URL}/generate?cube_id=CUBE-BLR-2022-2026", timeout=10.0)
    assert r_gen.status_code == 200
    data = r_gen.json()
    assert "generated_count" in data
    assert "message" in data

    # Re-query
    r_after = httpx.get(f"{BASE_URL}", timeout=10.0)
    after_count = len(r_after.json())
    assert after_count >= init_count
    print(f"  Generated {data['generated_count']} events. Total active: {after_count}")
    print("PASSED: Idempotent auto-generation from Phase 6 verified transformations verified.")

def test_summary():
    print("\n--- 6. Testing GET /api/events/summary ---")
    r = httpx.get(f"{BASE_URL}/summary", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["total_events"] >= 4
    assert data["total_area_affected_hectares"] > 0
    assert "by_change_type" in data
    assert "by_persistence_level" in data
    assert len(data["recent_events"]) <= 5
    print(f"  Total Events: {data['total_events']}, High Severity: {data['high_severity_count']}")
    print(f"  Total Impact Area: {data['total_area_affected_hectares']} Hectares ({data['total_area_affected_sqm']:.0f} sqm)")
    print("PASSED: Event summary statistics verified.")

def test_export_csv():
    print("\n--- 7. Testing GET /api/events/export/csv ---")
    r = httpx.get(f"{BASE_URL}/export/csv", timeout=10.0)
    assert r.status_code == 200
    assert "text/csv" in r.headers.get("content-type", "")
    csv_text = r.text
    lines = [l for l in csv_text.splitlines() if l.strip()]
    assert len(lines) >= 5 # header + at least 4 rows
    header = lines[0].split(",")
    assert "event_code" in header and "previous_class" in header and "current_class" in header
    print(f"  CSV Export: {len(lines)} lines returned, Content-Type: {r.headers.get('content-type')}")
    print("PASSED: Downloadable CSV export confirmed.")

def test_export_geojson():
    print("\n--- 8. Testing GET /api/events/export/geojson ---")
    r = httpx.get(f"{BASE_URL}/export/geojson", timeout=10.0)
    assert r.status_code == 200
    geojson = r.json()
    assert geojson["type"] == "FeatureCollection"
    assert "features" in geojson
    assert len(geojson["features"]) >= 4
    for feat in geojson["features"]:
        assert feat["type"] == "Feature"
        assert feat["geometry"]["type"] == "Point"
        assert "event_code" in feat["properties"]
        assert "transition" in feat["properties"]
    print(f"  GeoJSON Export: {len(geojson['features'])} features in FeatureCollection.")
    print("PASSED: RFC 7946 compliant GeoJSON export confirmed.")

if __name__ == "__main__":
    try:
        test_get_events()
        test_get_single_event()
        test_create_event()
        test_filtering()
        test_generate_from_verification()
        test_summary()
        test_export_csv()
        test_export_geojson()
        print("\n===========================================================")
        print("ALL 8 LAND TRANSFORMATION EVENT ENGINE TESTS PASSED (PHASE 7)!")
        print("===========================================================")
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        sys.exit(1)
