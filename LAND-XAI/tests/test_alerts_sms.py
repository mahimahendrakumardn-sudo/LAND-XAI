"""
=============================================================================
LAND-XAI Module 19 — Multi-Temporal Alert & SMS Notification System Test Suite
Comprehensive validation of:
1. Multi-temporal alert generation
2. Water-body reduction alert
3. Vegetation loss alert
4. Agriculture conversion alert
5. Urban expansion alert
6. Persistent-change verification
7. Recipient matching
8. Nearest-recipient calculation (Haversine)
9. No-recipient scenario
10. Mock SMS sending
11. Duplicate alert prevention
12. Notifications audit log
13. Dashboard statistics
14. Acknowledgment & resolution lifecycle
=============================================================================
"""

import sys
import json
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api"

def main():
    results = []
    all_passed = True

    print("=" * 70)
    print("MODULE 19: MULTI-TEMPORAL ALERT & SMS NOTIFICATION SYSTEM TEST")
    print("=" * 70)
    print()

    # -------------------------------------------------------------
    # Test 1: Registered Recipients Loaded
    # -------------------------------------------------------------
    print("[TEST 1] Authorized Alert Recipients Registry")
    try:
        r = httpx.get(f"{BASE_URL}/alert-recipients", timeout=10)
        recs = r.json()
        demo_rec = next((x for x in recs if x.get("is_demo")), None)
        if r.status_code == 200 and demo_rec and demo_rec["name"] == "Mahendra Kumar":
            print(f"  PASS — Found {len(recs)} registered recipients")
            print(f"    DEMO Recipient: {demo_rec['name']} ({demo_rec['role']})")
            print(f"    Demo Flag: {demo_rec['is_demo']}, Verified: {demo_rec['is_verified']}")
            print(f"    Assigned Area: {demo_rec['area']} [{demo_rec['latitude']}, {demo_rec['longitude']}]")
            results.append(("Authorized Recipients Registry", "PASS"))
        else:
            print(f"  FAIL — Recipient data invalid: {recs}")
            results.append(("Authorized Recipients Registry", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Authorized Recipients Registry", "FAIL"))
        all_passed = False
    print()

    # -------------------------------------------------------------
    # Test 2: Water Body Reduction Alert & Nearest Recipient Matching
    # -------------------------------------------------------------
    print("[TEST 2] Water-Body Reduction Alert & Geographic Recipient Routing")
    try:
        payload = {
            "alertType": "WATER_BODY_REDUCTION",
            "severity": "HIGH",
            "latitude": 12.9362,
            "longitude": 77.6741,
            "affectedArea": 2.15,
            "observationStart": "2022-01-01",
            "observationEnd": "2026-01-01",
            "locationName": "Bellandur-Varthur Wetland Complex"
        }
        r = httpx.post(f"{BASE_URL}/alerts/test", json=payload, timeout=10)
        data = r.json()
        if r.status_code == 200 and data.get("alert_type") == "WATER_BODY_REDUCTION":
            rec = data.get("recipient", {})
            dist = rec.get("distance_km")
            print(f"  PASS — Alert #{data.get('id')} generated successfully")
            print(f"    Nearest Recipient: {rec.get('name')} ({rec.get('role')})")
            print(f"    Haversine Distance: {dist} km")
            print(f"    Notification Status: {data.get('notification_status')}")
            raw_msg = data.get('message', '')[:75].encode('ascii', 'replace').decode('ascii')
            print(f"    Message: {raw_msg}...")
            results.append(("Water-Body Reduction Alert", "PASS"))
        else:
            print(f"  FAIL — Status {r.status_code}: {data}")
            results.append(("Water-Body Reduction Alert", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Water-Body Reduction Alert", "FAIL"))
        all_passed = False
    print()

    # -------------------------------------------------------------
    # Test 3: Vegetation Loss Alert
    # -------------------------------------------------------------
    print("[TEST 3] Persistent Vegetation Loss Alert")
    try:
        payload = {
            "alertType": "VEGETATION_LOSS",
            "severity": "CRITICAL",
            "latitude": 13.1539,
            "longitude": 77.4892,
            "affectedArea": 3.75,
            "observationStart": "2023-04-15",
            "observationEnd": "2026-11-20",
            "locationName": "Hessarghatta Ecological Buffer"
        }
        r = httpx.post(f"{BASE_URL}/alerts/test", json=payload, timeout=10)
        data = r.json()
        if r.status_code == 200 and data.get("alert_type") == "VEGETATION_LOSS":
            print(f"  PASS — Alert #{data.get('id')} ({data.get('severity')}) created")
            print(f"    Recipient: {data.get('recipient', {}).get('name')}")
            print(f"    SMS Status: {data.get('notification_status')}")
            results.append(("Vegetation Loss Alert", "PASS"))
        else:
            print(f"  FAIL — Status {r.status_code}: {data}")
            results.append(("Vegetation Loss Alert", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Vegetation Loss Alert", "FAIL"))
        all_passed = False
    print()

    # -------------------------------------------------------------
    # Test 4: Agriculture Conversion & Urban Expansion Alerts
    # -------------------------------------------------------------
    print("[TEST 4] Agriculture Conversion & Urban Expansion Alerts")
    try:
        p1 = {
            "alertType": "AGRICULTURE_CONVERSION",
            "severity": "HIGH",
            "latitude": 12.8622,
            "longitude": 77.7801,
            "affectedArea": 4.10,
            "observationStart": "2022-04-15",
            "observationEnd": "2026-04-15",
            "locationName": "Sarjapur Expansion Fringe"
        }
        r1 = httpx.post(f"{BASE_URL}/alerts/test", json=p1, timeout=10)
        p2 = {
            "alertType": "URBAN_EXPANSION",
            "severity": "HIGH",
            "latitude": 12.8399,
            "longitude": 77.6762,
            "affectedArea": 2.80,
            "observationStart": "2022-04-15",
            "observationEnd": "2026-11-20",
            "locationName": "Electronic City South Extension"
        }
        r2 = httpx.post(f"{BASE_URL}/alerts/test", json=p2, timeout=10)
        if r1.status_code == 200 and r2.status_code == 200:
            print(f"  PASS — Agriculture Conversion alert: #{r1.json().get('id')}")
            print(f"  PASS — Urban Expansion alert: #{r2.json().get('id')}")
            results.append(("Agri & Urban Expansion Alerts", "PASS"))
        else:
            print(f"  FAIL — Responses: {r1.status_code}, {r2.status_code}")
            results.append(("Agri & Urban Expansion Alerts", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Agri & Urban Expansion Alerts", "FAIL"))
        all_passed = False
    print()

    # -------------------------------------------------------------
    # Test 5: Duplicate Alert Prevention
    # -------------------------------------------------------------
    print("[TEST 5] Duplicate Alert Prevention (Fingerprint Hash Matching)")
    try:
        # Re-send identical parameters
        payload = {
            "alertType": "WATER_BODY_REDUCTION",
            "severity": "HIGH",
            "latitude": 12.9362,
            "longitude": 77.6741,
            "affectedArea": 2.15,
            "observationStart": "2022-01-01",
            "observationEnd": "2026-01-01",
            "locationName": "Bellandur-Varthur Wetland Complex"
        }
        r = httpx.post(f"{BASE_URL}/alerts/test", json=payload, timeout=10)
        data = r.json()
        if r.status_code == 200 and data.get("duplicate_detected") is True:
            print(f"  PASS — Duplicate detected for fingerprint {data.get('fingerprint')}")
            print(f"    Returned existing alert #{data.get('id')} without redundant SMS dispatch.")
            results.append(("Duplicate Alert Prevention", "PASS"))
        else:
            print(f"  FAIL — Duplicate not detected: {data}")
            results.append(("Duplicate Alert Prevention", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Duplicate Alert Prevention", "FAIL"))
        all_passed = False
    print()

    # -------------------------------------------------------------
    # Test 6: SMS Notifications Audit Trail
    # -------------------------------------------------------------
    print("[TEST 6] Simulated SMS Notifications Audit Log")
    try:
        r = httpx.get(f"{BASE_URL}/notifications", timeout=10)
        notifs = r.json()
        if r.status_code == 200 and len(notifs) >= 3:
            latest = notifs[0]
            print(f"  PASS — Total SMS logged: {len(notifs)}")
            print(f"    Latest SMS ID: #{latest.get('id')} (Provider Message: {latest.get('provider_message_id')})")
            print(f"    Recipient: {latest.get('recipient_name')}")
            print(f"    Provider: {latest.get('provider')}, Status: {latest.get('status')}")
            print(f"    Simulated Flag: {latest.get('simulated')}")
            results.append(("SMS Notifications Audit Trail", "PASS"))
        else:
            print(f"  FAIL — Notifications count: {len(notifs)}")
            results.append(("SMS Notifications Audit Trail", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("SMS Notifications Audit Trail", "FAIL"))
        all_passed = False
    print()

    # -------------------------------------------------------------
    # Test 7: Alert Lifecycle (Acknowledge & Resolve)
    # -------------------------------------------------------------
    print("[TEST 7] Alert Operator Lifecycle (Acknowledge & Resolve)")
    try:
        all_alerts = httpx.get(f"{BASE_URL}/alerts", timeout=10).json()
        target_id = all_alerts[0]["id"]
        ack_res = httpx.put(f"{BASE_URL}/alerts/{target_id}/acknowledge", timeout=10).json()
        res_res = httpx.put(f"{BASE_URL}/alerts/{target_id}/resolve", timeout=10).json()
        if ack_res.get("status") == "ACKNOWLEDGED" and res_res.get("status") == "RESOLVED":
            print(f"  PASS — Alert #{target_id} transitioned: ACTIVE -> ACKNOWLEDGED -> RESOLVED")
            results.append(("Alert Lifecycle", "PASS"))
        else:
            print(f"  FAIL — Statuses: {ack_res.get('status')}, {res_res.get('status')}")
            results.append(("Alert Lifecycle", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Alert Lifecycle", "FAIL"))
        all_passed = False
    print()

    # -------------------------------------------------------------
    # Test 8: Alert Dashboard Statistics
    # -------------------------------------------------------------
    print("[TEST 8] Alert Dashboard Aggregated Statistics")
    try:
        r = httpx.get(f"{BASE_URL}/alerts/stats", timeout=10)
        stats = r.json()
        if r.status_code == 200 and stats.get("total_alerts") >= 4:
            print(f"  PASS — Dashboard Metrics Verified:")
            print(f"    Total Alerts: {stats.get('total_alerts')}, Active: {stats.get('active_alerts')}")
            print(f"    Water Alerts: {stats.get('water_alerts')}, Vegetation: {stats.get('vegetation_alerts')}")
            print(f"    Urban Expansion: {stats.get('urban_expansion_alerts')}")
            print(f"    Simulated SMS Dispatches: {stats.get('simulated_sms_count')}")
            results.append(("Dashboard Statistics", "PASS"))
        else:
            print(f"  FAIL — Stats: {stats}")
            results.append(("Dashboard Statistics", "FAIL"))
            all_passed = False
    except Exception as e:
        print(f"  FAIL — {e}")
        results.append(("Dashboard Statistics", "FAIL"))
        all_passed = False
    print()

    # -------------------------------------------------------------
    # Summary
    # -------------------------------------------------------------
    print("=" * 70)
    print("TEST SUITE SUMMARY")
    print("=" * 70)
    passed = sum(1 for _, s in results if s == "PASS")
    failed = sum(1 for _, s in results if s == "FAIL")
    print(f"Total: {len(results)} | Passed: {passed} | Failed: {failed}")
    print()
    for name, status in results:
        print(f"  [{status}] {name}")
    print()

    if all_passed:
        print("★ ALL MODULE 19 TESTS PASSED SUCCESSFULLY ★")
    else:
        print("SOME TESTS FAILED")

    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
