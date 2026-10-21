"""
Automated Test Suite for Phase 14: Early Warning System.
Validates multi-temporal threshold rule definitions, network evaluation,
wetland buffer encroachment, hotspot frontier detection, cooldown deduplication,
recipient Haversine routing, and on-demand trigger simulation.
"""

import sys
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/early-warning"


def test_early_warning_rules_registry():
    print("\n--- 1. Testing GET /api/early-warning/rules (Configurable Rule Registry) ---")
    r = httpx.get(f"{BASE_URL}/rules", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    rules = r.json()
    assert len(rules) == 5, f"Expected 5 rules, got {len(rules)}"

    rule_ids = [r["rule_id"] for r in rules]
    expected = [
        "RULE-01-WETLAND",
        "RULE-02-HOTSPOT-FRONTIER",
        "RULE-03-VEGETATION-LOSS",
        "RULE-04-AGRICULTURE-CONVERSION",
        "RULE-05-HIGH-RISK-SURGE"
    ]
    for exp in expected:
        assert exp in rule_ids, f"Missing rule {exp}"

    for r_entry in rules:
        assert "name" in r_entry and len(r_entry["name"]) > 5
        assert "alert_type" in r_entry
        assert "severity" in r_entry and r_entry["severity"] in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
        assert "escalation_tier" in r_entry
        assert "thresholds" in r_entry and isinstance(r_entry["thresholds"], dict)
        assert "cooldown_days" in r_entry and r_entry["cooldown_days"] >= 1
        assert "min_risk_score" in r_entry["thresholds"]

    print(f"  Verified {len(rules)} early warning rules with multi-temporal thresholds.")
    print("PASSED: Rule registry verified.")


def test_rule_configuration_update():
    print("\n--- 2. Testing PUT /api/early-warning/rules/{rule_id} (Threshold Modification) ---")
    update_payload = {
        "is_active": True,
        "cooldown_days": 10,
        "thresholds": {
            "min_risk_score": 0.72,
            "min_affected_area_ha": 9.5
        }
    }
    r = httpx.put(f"{BASE_URL}/rules/RULE-01-WETLAND", json=update_payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    updated = r.json()

    assert updated["cooldown_days"] == 10
    assert updated["thresholds"]["min_risk_score"] == 0.72
    assert updated["thresholds"]["min_affected_area_ha"] == 9.5

    # Reset back to default
    r_reset = httpx.post(f"{BASE_URL}/rules/reset", timeout=10.0)
    assert r_reset.status_code == 200
    reset_rule = next(r for r in r_reset.json() if r["rule_id"] == "RULE-01-WETLAND")
    assert reset_rule["thresholds"]["min_risk_score"] == 0.70
    assert reset_rule["cooldown_days"] == 7

    print("  Successfully verified dynamic threshold update and factory reset.")
    print("PASSED: Rule parameter updating verified.")


def test_network_evaluation_scan():
    print("\n--- 3. Testing POST /api/early-warning/evaluate (Network Multi-Temporal Scan) ---")
    payload = {
        "study_area": "Bengaluru Urban",
        "horizon_years": 3,
        "model_name": "ensemble",
        "force_reevaluate": True,
        "send_sms": True
    }
    r = httpx.post(f"{BASE_URL}/evaluate", json=payload, timeout=15.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    summary = r.json()

    assert summary["evaluated_stations"] == 8
    assert summary["evaluated_hotspots"] >= 4
    assert summary["total_active_rules"] == 5
    assert summary["new_triggers_count"] > 0
    assert len(summary["triggers"]) == summary["new_triggers_count"]

    print(f"  Network Scan Evaluated: {summary['evaluated_stations']} stations, {summary['evaluated_hotspots']} hotspots.")
    print(f"  Triggers Identified: {summary['new_triggers_count']}, Alerts Generated: {summary['alerts_generated']}.")
    print("PASSED: Multi-temporal network evaluation scan confirmed.")


def test_wetland_encroachment_rule_trigger():
    print("\n--- 4. Testing RULE-01-WETLAND Trigger (Bellandur-Varthur Basin) ---")
    r = httpx.get(f"{BASE_URL}/triggers?rule_id=RULE-01-WETLAND", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    triggers = r.json()

    assert len(triggers) > 0, "Expected at least one wetland buffer trigger"
    bel_trg = next((t for t in triggers if t["target_id"] == "BLR-BEL-007"), None)
    assert bel_trg is not None, "Station BLR-BEL-007 did not trigger wetland rule"

    assert bel_trg["severity"] == "CRITICAL"
    assert bel_trg["risk_score"] >= 0.70
    assert bel_trg["target_type"] == "STATION"
    assert "wetland" in bel_trg["evidence_summary"].lower()

    print(f"  Station: {bel_trg['target_name']} (ID: {bel_trg['target_id']})")
    print(f"  Risk: {bel_trg['risk_score']:.4f} | Severity: {bel_trg['severity']} | Area: {bel_trg['affected_area_ha']} ha")
    print("PASSED: Wetland encroachment early warning trigger confirmed.")


def test_hotspot_frontier_rule_trigger():
    print("\n--- 5. Testing RULE-02-HOTSPOT-FRONTIER Trigger (Active Spatial Hotspot) ---")
    r = httpx.get(f"{BASE_URL}/triggers?rule_id=RULE-02-HOTSPOT-FRONTIER", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    triggers = r.json()

    assert len(triggers) > 0, "Expected at least one hotspot cluster trigger"
    hot_trg = triggers[0]
    assert hot_trg["target_type"] == "HOTSPOT"
    assert hot_trg["risk_score"] >= 0.65
    assert hot_trg["affected_area_ha"] >= 20.0

    print(f"  Hotspot Cluster: {hot_trg['target_name']} (ID: {hot_trg['target_id']})")
    print(f"  Cluster Risk: {hot_trg['risk_score']:.4f} | Severity: {hot_trg['severity']} | Area: {hot_trg['affected_area_ha']} ha")
    print("PASSED: Active hotspot frontier early warning trigger confirmed.")


def test_deduplication_and_cooldown_invariant():
    print("\n--- 6. Testing Deduplication & Cooldown Suppression Invariant ---")
    payload = {
        "study_area": "Bengaluru Urban",
        "horizon_years": 3,
        "model_name": "ensemble",
        "force_reevaluate": False,  # Strict cooldown enforcement
        "send_sms": True
    }
    r = httpx.post(f"{BASE_URL}/evaluate", json=payload, timeout=15.0)
    assert r.status_code == 200
    summary = r.json()

    # In a non-forced evaluation directly following a scan, existing targets must be suppressed
    assert summary["deduplicated_count"] > 0, "Expected deduplicated items under cooldown"
    assert summary["new_triggers_count"] == 0, f"Expected 0 new triggers under active cooldown, got {summary['new_triggers_count']}"

    print(f"  Suppressed {summary['deduplicated_count']} duplicate triggers within 7-day cooldown window.")
    print("PASSED: Cooldown suppression prevents notification flood.")


def test_recipient_haversine_dispatch_and_sms():
    print("\n--- 7. Testing Recipient Selection via Haversine & SMS Dispatch ---")
    r = httpx.get(f"{BASE_URL}/triggers?status=ACTIVE", timeout=10.0)
    assert r.status_code == 200
    triggers = r.json()
    assert len(triggers) > 0

    dispatched_trg = next((t for t in triggers if t.get("recipient_name") is not None), None)
    assert dispatched_trg is not None, "No trigger with matched recipient found"

    assert dispatched_trg["recipient_name"] == "Mahendra Kumar"
    assert dispatched_trg["sms_status"] in ["SIMULATED", "SENT"]
    assert dispatched_trg["alert_id"] is not None

    print(f"  Matched Authorized Recipient: {dispatched_trg['recipient_name']} (ID: {dispatched_trg['recipient_id']})")
    print(f"  Dispatched Alert #{dispatched_trg['alert_id']} | SMS Status: {dispatched_trg['sms_status']}")
    print("PASSED: Module 19 Haversine recipient matching and SMS dispatch confirmed.")


def test_custom_simulation_endpoint():
    print("\n--- 8. Testing POST /api/early-warning/simulate (Interactive What-If Scenario) ---")
    sim_payload = {
        "custom_location_name": "Sarjapur Growth Corridor",
        "latitude": 12.8590,
        "longitude": 77.7860,
        "current_class": "Cropland",
        "target_class": "Built-up",
        "risk_score": 0.8850,
        "rule_id": "RULE-04-AGRICULTURE-CONVERSION",
        "send_sms": True
    }
    r = httpx.post(f"{BASE_URL}/simulate", json=sim_payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    sim_res = r.json()

    assert sim_res["simulation_status"] == "SUCCESS"
    assert sim_res["rule_applied"] == "RULE-04-AGRICULTURE-CONVERSION"
    assert sim_res["trigger"]["risk_score"] == 0.8850
    assert sim_res["alert_created"] is True
    assert sim_res["sms_sent"] is True
    assert sim_res["trigger"]["recipient_name"] == "Mahendra Kumar"

    print(f"  Simulation Target: {sim_res['trigger']['target_name']}")
    print(f"  Applied Rule: {sim_res['rule_name']} (Risk: {sim_res['trigger']['risk_score']})")
    print(f"  Alert Created: {sim_res['alert_created']} | SMS Delivered to: {sim_res['trigger']['recipient_name']}")
    print("PASSED: On-demand simulation with live recipient routing confirmed.")


if __name__ == "__main__":
    test_early_warning_rules_registry()
    test_rule_configuration_update()
    test_network_evaluation_scan()
    test_wetland_encroachment_rule_trigger()
    test_hotspot_frontier_rule_trigger()
    test_deduplication_and_cooldown_invariant()
    test_recipient_haversine_dispatch_and_sms()
    test_custom_simulation_endpoint()
    print("\n" + "=" * 64)
    print("ALL 8 EARLY WARNING SYSTEM TESTS PASSED (PHASE 14)!")
    print("=" * 64)
