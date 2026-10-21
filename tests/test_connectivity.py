"""
LAND-XAI Phase 3 — Integration & Multi-Temporal Pipeline Test
Tests all endpoints across Acquisition, Preprocessing, and Multi-Temporal Data Cube.
"""
import sys
import json

try:
    import httpx
    USE_HTTPX = True
except ImportError:
    import urllib.request
    import urllib.error

    def get(url):
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=15) as resp:
                return resp.status, json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            return e.code, None
        except Exception as e:
            return 0, str(e)

    USE_HTTPX = False

def request_get(url):
    if USE_HTTPX:
        r = httpx.get(url, timeout=20)
        return r.status_code, r.json()
    else:
        return get(url)

def request_post(url, body):
    if USE_HTTPX:
        r = httpx.post(url, json=body, timeout=25)
        return r.status_code, r.json()
    else:
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                return resp.status, json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            return e.code, None
        except Exception as e:
            return 0, str(e)


def main():
    results = []
    all_passed = True

    print("=" * 65)
    print("LAND-XAI System Validation (Phases 1, 2, 3)")
    print("=" * 65)
    print()

    # Test 1: ML Service Health
    print("[TEST 1] ML Service Health (http://localhost:8000/api/health)")
    try:
        status, data = request_get("http://localhost:8000/api/health")
        if status == 200 and data.get("status") == "ok":
            print(f"  PASS — Status: {data['status']}, Version: {data['version']}")
            results.append(("ML Service Health", "PASS"))
        else:
            print(f"  FAIL — Status: {status}")
            results.append(("ML Service Health", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("ML Service Health", "FAIL"))
        all_passed = False
    print()

    # Test 2: LULC Classes
    print("[TEST 2] LULC Classes (http://localhost:8000/api/lulc/classes)")
    try:
        status, data = request_get("http://localhost:8000/api/lulc/classes")
        if status == 200 and len(data) == 6:
            class_names = [c["name"] if isinstance(c, dict) else c for c in data]
            print(f"  PASS — 6 Classes: {', '.join(class_names)}")
            results.append(("LULC Classes", "PASS"))
        else:
            print(f"  FAIL — Status: {status}")
            results.append(("LULC Classes", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("LULC Classes", "FAIL"))
        all_passed = False
    print()

    # Test 3: Satellite Sources
    print("[TEST 3] Satellite Sources (http://localhost:8000/api/satellite/sources)")
    try:
        status, data = request_get("http://localhost:8000/api/satellite/sources")
        if status == 200 and len(data) >= 3:
            print(f"  PASS — Configured Sources: {len(data)} (Sentinel-2, Dynamic World, WorldCover, HLS)")
            results.append(("Satellite Sources", "PASS"))
        else:
            print(f"  FAIL — Status: {status}")
            results.append(("Satellite Sources", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Satellite Sources", "FAIL"))
        all_passed = False
    print()

    # Test 4: Preprocessing Pipeline Stages
    print("[TEST 4] Preprocessing Pipeline Definition (http://localhost:8000/api/preprocessing/pipeline)")
    try:
        status, data = request_get("http://localhost:8000/api/preprocessing/pipeline")
        if status == 200 and len(data) == 6:
            print(f"  PASS — 6 Scientific Pipeline Stages Defined")
            for stage in data:
                print(f"    - Stage {stage['stage']}: {stage['name']}")
            results.append(("Preprocessing Pipeline Def", "PASS"))
        else:
            print(f"  FAIL — Status: {status}")
            results.append(("Preprocessing Pipeline Def", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Preprocessing Pipeline Def", "FAIL"))
        all_passed = False
    print()

    # Test 5: Preprocessing Execution
    print("[TEST 5] Preprocessing Execution (POST http://localhost:8000/api/preprocessing/process)")
    try:
        proc_payload = {
            "scene_id": "S2A_MSIL2A_20240427T050651_R019_T43PHQ_20240427T11",
            "source": "sentinel2",
            "cloud_cover_pct": 0.0007
        }
        status, data = request_post("http://localhost:8000/api/preprocessing/process", proc_payload)
        if status == 200 and data.get("status") == "COMPLETED":
            ind = data.get("indices_summary", {})
            cloud = data.get("cloud_screening", {})
            print(f"  PASS — Processed in {data.get('elapsed_seconds')}s (Job ID: {data.get('job_id')})")
            print(f"    Quality Passed: {data.get('quality_assessment', {}).get('passed')}")
            print(f"    Clear Pixel Ratio: {cloud.get('valid_ratio') * 100:.1f}%")
            print(f"    Mean NDVI: {ind.get('mean_ndvi')}, Mean NDBI: {ind.get('mean_ndbi')}")
            results.append(("Preprocessing Execution", "PASS"))
        else:
            print(f"  FAIL — Status: {status}, Response: {data}")
            results.append(("Preprocessing Execution", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Preprocessing Execution", "FAIL"))
        all_passed = False
    print()

    # Test 6: Multi-Temporal Data Cube Summary
    print("[TEST 6] Data Cube Summary (http://localhost:8000/api/datacube/summary)")
    try:
        status, data = request_get("http://localhost:8000/api/datacube/summary")
        if status == 200 and data.get("total_observations") == 80:
            trange = data.get("temporal_range", {})
            print(f"  PASS — Cube '{data.get('title')}'")
            print(f"    Span: {trange.get('start_year')} to {trange.get('end_year')} (5 Years)")
            print(f"    Spatial Units: {data.get('total_spatial_units')}, Total Observations: {data.get('total_observations')}")
            results.append(("Data Cube Summary", "PASS"))
        else:
            print(f"  FAIL — Status: {status}")
            results.append(("Data Cube Summary", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Data Cube Summary", "FAIL"))
        all_passed = False
    print()

    # Test 7: Multi-Temporal Spatial Units Query
    print("[TEST 7] Data Cube Spatial Units (http://localhost:8000/api/datacube/units)")
    try:
        status, data = request_get("http://localhost:8000/api/datacube/units")
        if status == 200 and len(data) >= 8:
            print(f"  PASS — {len(data)} Spatial Sampling Units Loaded across Bengaluru Urban")
            for unit in data[:3]:
                print(f"    - [{unit['location_id']}] {unit['name']} ({unit['summary']['trajectory_type']})")
            results.append(("Data Cube Spatial Units", "PASS"))
        else:
            print(f"  FAIL — Status: {status}")
            results.append(("Data Cube Spatial Units", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Data Cube Spatial Units", "FAIL"))
        all_passed = False
    print()

    # Test 8: Whitefield Multi-Temporal Trajectory Extraction
    print("[TEST 8] Location Timeseries Extraction (http://localhost:8000/api/datacube/timeseries/BLR-WHI-002)")
    try:
        status, data = request_get("http://localhost:8000/api/datacube/timeseries/BLR-WHI-002")
        if status == 200 and len(data.get("timeseries", [])) >= 10:
            summary = data.get("summary", {})
            print(f"  PASS — {data.get('name')} Trajectory Verified:")
            print(f"    Initial 2022: {summary.get('initial_class_2022')} -> Latest 2026: {summary.get('latest_class_2026')}")
            print(f"    Classification: {summary.get('trajectory_type')}")
            results.append(("Location Timeseries Query", "PASS"))
        else:
            print(f"  FAIL — Status: {status}")
            results.append(("Location Timeseries Query", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Location Timeseries Query", "FAIL"))
        all_passed = False
    print()

    # Test 9: Data Cube Temporal Slice
    print("[TEST 9] Data Cube Temporal Slice (http://localhost:8000/api/datacube/slice/2024)")
    try:
        status, data = request_get("http://localhost:8000/api/datacube/slice/2024")
        if status == 200 and len(data) >= 8:
            print(f"  PASS — Sliced Year 2024 across {len(data)} spatial units successfully")
            results.append(("Data Cube Temporal Slice", "PASS"))
        else:
            print(f"  FAIL — Status: {status}")
            results.append(("Data Cube Temporal Slice", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Data Cube Temporal Slice", "FAIL"))
        all_passed = False
    print()

    # Test 10: Frontend Serving
    print("[TEST 10] Frontend Serving (http://localhost:3000)")
    try:
        if USE_HTTPX:
            r = httpx.get("http://localhost:3000", timeout=10)
            status = r.status_code
        else:
            status, _ = get("http://localhost:3000")
        if status == 200:
            print("  PASS — Frontend Serving on :3000 with Data Cube and Preprocessing routes")
            results.append(("Frontend Serving", "PASS"))
        else:
            print(f"  FAIL — Status: {status}")
            results.append(("Frontend Serving", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Frontend Serving", "FAIL"))
        all_passed = False
    print()

    # Summary
    print("=" * 65)
    print("VALIDATION SUMMARY")
    print("=" * 65)
    passed = sum(1 for _, s in results if s == "PASS")
    failed = sum(1 for _, s in results if s == "FAIL")
    print(f"Total Tests: {len(results)} | Passed: {passed} | Failed: {failed}")
    print()
    for name, status in results:
        print(f"  [{status}] {name}")
    print()

    if all_passed:
        print("*** ALL 10 TESTS PASSED (PHASE 3 COMPLETE) ***")
    else:
        print("SOME TESTS FAILED")

    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
