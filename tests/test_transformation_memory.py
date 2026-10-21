import sys
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/memory"

def test_get_memory_stats():
    print("\n--- 1. Testing GET /api/memory/stats ---")
    r = httpx.get(f"{BASE_URL}/stats", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()
    assert data["total_records"] >= 80, f"Expected >= 80 baseline records, got {data['total_records']}"
    assert data["unique_locations"] >= 8, f"Expected >= 8 unique stations, got {data['unique_locations']}"
    assert "earliest" in data["date_range"] and "latest" in data["date_range"]
    assert "Built-up" in data["class_distribution_overall"]
    assert data["total_transitions_logged"] >= 4
    print(f"  Total Records: {data['total_records']} across {data['unique_locations']} monitoring stations.")
    print(f"  Baseline Span: {data['date_range']['earliest']} to {data['date_range']['latest']}")
    print(f"  Transitions logged across memory ledger: {data['total_transitions_logged']}")
    print("PASSED: Memory system-wide telemetry confirmed.")

def test_get_unit_timeline_whitefield():
    print("\n--- 2. Testing GET /api/memory/unit/BLR-WHI-002 (Whitefield) ---")
    r = httpx.get(f"{BASE_URL}/unit/BLR-WHI-002", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()
    assert data["location_id"] == "BLR-WHI-002"
    assert data["total_observations"] >= 10
    assert data["first_observed_date"] == "2022-04-15"
    assert data["latest_observed_date"] >= "2026-11-20"
    assert data["initial_class"] == "Bare/Sparse land"
    assert data["current_class"] == "Built-up"
    assert data["is_transformed"] is True
    assert len(data["timeline"]) >= 10
    assert data["persistence_days"] > 0
    # Check timeline ordering
    for i in range(1, len(data["timeline"])):
        assert data["timeline"][i]["date"] > data["timeline"][i-1]["date"]
    print(f"  Whitefield: {data['initial_class']} -> {data['current_class']} (Transformed: {data['is_transformed']})")
    print(f"  Class Prevalence: {data['class_prevalence']}")
    print(f"  Persistence Streak: {data['persistence_days']} days")
    print("PASSED: Unit chronological memory sequence and stability metrics verified.")

def test_get_unit_timeline_hessarghatta():
    print("\n--- 3. Testing GET /api/memory/unit/BLR-HES-008 (Hessarghatta Ecological Reserve) ---")
    r = httpx.get(f"{BASE_URL}/unit/BLR-HES-008", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["location_id"] == "BLR-HES-008"
    assert data["initial_class"] in ["Tree/Forest", "Grassland"]
    assert data["current_class"] in ["Tree/Forest", "Grassland"]
    assert data["is_transformed"] is False
    assert data["transitions_count"] == 0
    print(f"  Hessarghatta: Constant {data['current_class']} (Transitions: 0)")
    print("PASSED: Ecological reserve stability verified in memory.")

def test_neighboring_events():
    print("\n--- 4. Testing GET /api/memory/neighbors/BLR-WHI-002 ---")
    r = httpx.get(f"{BASE_URL}/neighbors/BLR-WHI-002?radius_km=30.0", timeout=10.0)
    assert r.status_code == 200
    neighbors = r.json()
    assert len(neighbors) >= 1
    for nb in neighbors:
        assert "event_code" in nb
        assert nb["distance_km"] <= 30.0
        assert nb["direction"] in ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
        assert "transition" in nb
    # Verify sorted by distance
    for i in range(1, len(neighbors)):
        assert neighbors[i]["distance_km"] >= neighbors[i-1]["distance_km"]
    print(f"  Found {len(neighbors)} neighboring transformation event(s) within 30 km.")
    print(f"  Closest Event: {neighbors[0]['event_code']} ({neighbors[0]['distance_km']} km {neighbors[0]['direction']}, {neighbors[0]['transition']})")
    print("PASSED: Great-circle topological neighbor analysis confirmed.")

def test_query_memory_filtering():
    print("\n--- 5. Testing GET /api/memory/query ---")
    # Filter by class Built-up
    r_bu = httpx.get(f"{BASE_URL}/query?lulc_class=Built-up&limit=10", timeout=10.0)
    assert r_bu.status_code == 200
    bu_data = r_bu.json()
    assert bu_data["total_matched"] >= 1
    for rec in bu_data["records"]:
        assert rec["lulc_class"] == "Built-up"
    print(f"  Query by class 'Built-up' matched {bu_data['total_matched']} records.")

    # Filter by date range
    r_date = httpx.get(f"{BASE_URL}/query?start_date=2025-01-01&end_date=2026-12-31&limit=50", timeout=10.0)
    assert r_date.status_code == 200
    date_data = r_date.json()
    for rec in date_data["records"]:
        assert "2025-01-01" <= rec["observation_date"] <= "2026-12-31"
    print(f"  Query 2025-2026 matched {date_data['total_matched']} epoch records.")
    print("PASSED: Multi-attribute query filtering confirmed.")

def test_append_record_provenance():
    print("\n--- 6. Testing POST /api/memory/record (Appending New Observation) ---")
    r_unit_before = httpx.get(f"{BASE_URL}/unit/BLR-DEV-001", timeout=10.0)
    assert r_unit_before.status_code == 200
    u_before = r_unit_before.json()
    init_count = u_before["total_observations"]
    last_date = u_before["latest_observed_date"]

    # Calculate next observation date
    y, m, d = last_date.split("-")
    next_date = f"{int(y) + 1}-04-15"

    payload = {
        "location_id": "BLR-DEV-001",
        "coordinates": [77.7126, 13.2483],
        "observation_date": next_date,
        "lulc_class": "Built-up",
        "quality_score": 0.98,
        "confidence": 0.94,
        "source": "sentinel2",
        "probabilities": {"Built-up": 0.94, "Bare/Sparse land": 0.04, "Cropland": 0.02}
    }
    r = httpx.post(f"{BASE_URL}/record", json=payload, timeout=10.0)
    assert r.status_code == 201, f"Expected 201, got {r.status_code}: {r.text}"
    created = r.json()
    assert created["location_id"] == "BLR-DEV-001"
    assert created["observation_date"] == next_date
    assert created["lulc_class"] == "Built-up"

    # Verify unit timeline expanded by 1
    r_unit = httpx.get(f"{BASE_URL}/unit/BLR-DEV-001", timeout=10.0)
    assert r_unit.status_code == 200
    unit_data = r_unit.json()
    assert unit_data["total_observations"] == init_count + 1
    assert unit_data["latest_observed_date"] == next_date
    print(f"  Successfully appended record #{created['id']} for {next_date}. Total unit observations: {unit_data['total_observations']}")
    print("PASSED: Chronological ledger append-only expansion verified.")

def test_immutable_history_rejection():
    print("\n--- 7. Testing Invariant: Overwrite Rejection (Conflict 409) ---")
    # Attempt to overwrite an existing date
    payload_duplicate = {
        "location_id": "BLR-DEV-001",
        "coordinates": [77.7126, 13.2483],
        "observation_date": "2022-04-15", # Already exists!
        "lulc_class": "Cropland",
        "quality_score": 0.50,
        "confidence": 0.50
    }
    r = httpx.post(f"{BASE_URL}/record", json=payload_duplicate, timeout=10.0)
    assert r.status_code == 409, f"Expected 409 Conflict, got {r.status_code}: {r.text}"
    detail = r.json().get("detail", "")
    assert "already exists" in detail.lower() or "prohibited" in detail.lower()
    print(f"  Rejected overwrite as expected: HTTP 409 - {detail}")
    print("PASSED: Immutable historical preservation invariant strictly upheld.")

def test_cross_module_event_linkage():
    print("\n--- 8. Testing Event Linkage in Memory ---")
    r = httpx.get(f"{BASE_URL}/unit/BLR-WHI-002", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    # Check that neighboring events or matched event are present
    assert len(data["neighboring_events"]) >= 1
    # Check query for records with events
    r_ev_query = httpx.get(f"{BASE_URL}/query?has_event=true", timeout=10.0)
    assert r_ev_query.status_code == 200
    ev_data = r_ev_query.json()
    assert ev_data["total_matched"] >= 1
    print(f"  Records associated with registered change events: {ev_data['total_matched']}")
    print("PASSED: Memory-to-Event cross-module relational linkage validated.")

if __name__ == "__main__":
    try:
        test_get_memory_stats()
        test_get_unit_timeline_whitefield()
        test_get_unit_timeline_hessarghatta()
        test_neighboring_events()
        test_query_memory_filtering()
        test_append_record_provenance()
        test_immutable_history_rejection()
        test_cross_module_event_linkage()
        print("\n================================================================")
        print("ALL 8 LAND TRANSFORMATION MEMORY TESTS PASSED (PHASE 8)!")
        print("================================================================")
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        sys.exit(1)
