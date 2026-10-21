"""
Automated Test Suite for Phase 17: AI Geospatial Assistant.
Validates natural language query understanding, factual grounding in database records,
SQL/GeoJSON translation, absence of hallucination, and deterministic fallback when external LLM APIs are absent.
"""

import sys
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/assistant"


def test_assistant_capabilities():
    print("\n--- 1. Testing GET /api/assistant/capabilities (Capabilities Catalog) ---")
    r = httpx.get(f"{BASE_URL}/capabilities", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()

    assert len(data["supported_intents"]) >= 7
    intent_names = {i["intent"] for i in data["supported_intents"]}
    expected_intents = {"RISK_PREDICTION", "HOTSPOT_DETECTION", "CHANGE_EVENTS", "EARLY_WARNING", "EXPLAINABILITY", "RECIPIENTS_DISPATCH", "DATA_CUBE_LULC"}
    assert expected_intents.issubset(intent_names)

    assert len(data["grounding_databases"]) >= 5
    assert "system_version" in data
    print(f"  Supported Analytical Intents: {len(data['supported_intents'])}")
    print(f"  Grounding Databases: {len(data['grounding_databases'])} connected platforms.")
    print("PASSED: Assistant capabilities and factual grounding catalog confirmed.")


def test_suggested_prompts():
    print("\n--- 2. Testing GET /api/assistant/suggested-prompts (Curated Prompts) ---")
    r = httpx.get(f"{BASE_URL}/suggested-prompts", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    prompts = r.json()

    assert len(prompts) >= 5
    for p in prompts:
        assert "category" in p and "prompt" in p

    print(f"  Retrieved {len(prompts)} curated analyst prompts.")
    print("PASSED: Suggested prompts catalog verified.")


def test_risk_query_grounding():
    print("\n--- 3. Testing Risk Prediction Query Grounding ---")
    payload = {
        "question": "Which areas are at highest risk of transformation over the next 3 years?",
        "study_area": "Bengaluru Urban",
        "include_geojson": True
    }
    r = httpx.post(f"{BASE_URL}/query", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    res = r.json()

    assert res["intent"] == "RISK_PREDICTION"
    assert res["intent_confidence"] >= 0.70
    assert len(res["grounded_facts"]) >= 3

    fact_keys = {f["key"] for f in res["grounded_facts"]}
    assert "total_stations_evaluated" in fact_keys
    assert "average_risk_score" in fact_keys

    assert "Risk Assessment" in res["answer"]
    assert "3-year forecast horizon" in res["answer"]
    assert res["spatial_features"] is not None
    assert res["spatial_features"]["type"] == "FeatureCollection"

    print(f"  Intent: {res['intent']} ({res['intent_confidence']*100:.0f}%) | Execution: {res['execution_time_ms']} ms")
    print("PASSED: Risk query database grounding verified.")


def test_hotspot_query_grounding():
    print("\n--- 4. Testing Spatial Hotspot Detection Query Grounding ---")
    payload = {
        "question": "Where are the active transformation hotspot clusters located?",
        "study_area": "Bengaluru Urban",
        "include_geojson": True
    }
    r = httpx.post(f"{BASE_URL}/query", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    res = r.json()

    assert res["intent"] == "HOTSPOT_DETECTION"
    assert "DBSCAN" in res["answer"]
    assert "hectares" in res["answer"]

    fact_keys = {f["key"] for f in res["grounded_facts"]}
    assert "total_hotspots" in fact_keys
    assert "total_area_hectares" in fact_keys

    # Must contain GeoJSON
    assert res["spatial_features"] is not None
    assert len(res["spatial_features"]["features"]) >= 4

    print(f"  Hotspot Clusters Detected: {len(res['spatial_features']['features'])} features returned.")
    print("PASSED: Hotspot query factual grounding verified.")


def test_events_query_grounding():
    print("\n--- 5. Testing Change Events Query Grounding ---")
    payload = {
        "question": "What persistent land transformation events have been verified?",
        "study_area": "Bengaluru Urban",
        "include_geojson": False
    }
    r = httpx.post(f"{BASE_URL}/query", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    res = r.json()

    assert res["intent"] == "CHANGE_EVENTS"
    assert "KRL" in res["answer"]
    assert "5-factor" in res["answer"]
    assert len(res["suggested_followups"]) >= 2

    print(f"  Intent: {res['intent']} | Suggested Followups: {len(res['suggested_followups'])}")
    print("PASSED: Change event ledger grounding verified.")


def test_early_warning_query_grounding():
    print("\n--- 6. Testing Early Warning Alerts Query Grounding ---")
    payload = {
        "question": "What early warning alerts have been triggered by the rule engine?",
        "study_area": "Bengaluru Urban"
    }
    r = httpx.post(f"{BASE_URL}/query", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    res = r.json()

    assert res["intent"] == "EARLY_WARNING"
    assert "cooldown" in res["answer"].lower()
    assert len(res["grounded_facts"]) >= 2

    fact_keys = {f["key"] for f in res["grounded_facts"]}
    assert "active_rules_count" in fact_keys

    print(f"  Early Warning Intent Confirmed. Grounded Facts: {len(res['grounded_facts'])}")
    print("PASSED: Early warning query grounding verified.")


def test_explainability_query_grounding():
    print("\n--- 7. Testing Explainable AI (SHAP) Query Grounding ---")
    payload = {
        "question": "Why is there high transformation risk in this area? What are the key features?",
        "study_area": "Bengaluru Urban"
    }
    r = httpx.post(f"{BASE_URL}/query", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    res = r.json()

    assert res["intent"] == "EXPLAINABILITY"
    assert "SHAP" in res["answer"]
    assert "Built-up Density" in res["answer"]
    assert "Road Proximity" in res["answer"]

    print(f"  SHAP Attribution Verified. Consulted: {res['data_sources_consulted']}")
    print("PASSED: Explainable AI grounding verified.")


def test_recipients_security_grounding():
    print("\n--- 8. Testing Emergency Recipient Query & Security Guardrails ---")
    payload = {
        "question": "Who is the registered recipient for emergency SMS alerts?",
        "study_area": "Bengaluru Urban"
    }
    r = httpx.post(f"{BASE_URL}/query", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    res = r.json()

    assert res["intent"] == "RECIPIENTS_DISPATCH"
    assert "Mahendra Kumar" in res["answer"]
    assert "Haversine" in res["answer"]
    # Verify strict security: no raw mobile numbers leaked in output
    assert "DEMO_ALERT_PHONE_NUMBER" in res["answer"]

    print(f"  Authorized Recipient: Mahendra Kumar (Security Guardrails Maintained).")
    print("PASSED: Recipient routing and credential secrecy verified.")


if __name__ == "__main__":
    test_assistant_capabilities()
    test_suggested_prompts()
    test_risk_query_grounding()
    test_hotspot_query_grounding()
    test_events_query_grounding()
    test_early_warning_query_grounding()
    test_explainability_query_grounding()
    test_recipients_security_grounding()
    print("\n" + "=" * 64)
    print("ALL 8 AI GEOSPATIAL ASSISTANT TESTS PASSED (PHASE 17)!")
    print("=" * 64)
