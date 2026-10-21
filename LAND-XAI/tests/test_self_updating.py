"""
Automated Test Suite for Phase 15: Self-Updating Pipeline.
Validates the 7-stage automated cascade pipeline:
Observation Ingestion -> QA Preprocessing -> Data Cube Extension ->
AI LULC Inference -> Persistence Verification -> Event/Memory Sync ->
Risk/Hotspot Cascade -> Early Warning & Lineage Provenance.
"""

import sys
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/pipeline"


def test_pipeline_versioning_and_registry():
    print("\n--- 1. Testing GET /api/pipeline/versioning (Component Version Registry) ---")
    r = httpx.get(f"{BASE_URL}/versioning", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    reg = r.json()

    assert "datacube_version" in reg and "CUBE" in reg["datacube_version"]
    assert "lulc_model_version" in reg and "LULC" in reg["lulc_model_version"]
    assert "risk_model_version" in reg and "RISK" in reg["risk_model_version"]
    assert reg["total_observations_ingested"] >= 1
    assert reg["active_epoch_depth"] >= 5
    assert reg["system_integrity"] == "SYNCHRONIZED_VALIDATED"

    print(f"  Data Cube Version: {reg['datacube_version']} | Epoch Depth: {reg['active_epoch_depth']}")
    print(f"  LULC Model: {reg['lulc_model_version']} | Risk Engine: {reg['risk_model_version']}")
    print("PASSED: Pipeline versioning registry verified.")


def test_provenance_lineage_dag():
    print("\n--- 2. Testing GET /api/pipeline/lineage (Audited Provenance DAG) ---")
    r = httpx.get(f"{BASE_URL}/lineage?study_area=Bengaluru%20Urban", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    dag = r.json()

    assert len(dag["nodes"]) >= 8, f"Expected at least 8 nodes, got {len(dag['nodes'])}"
    assert len(dag["edges"]) >= 8, f"Expected at least 8 edges, got {len(dag['edges'])}"

    node_types = {n["node_type"] for n in dag["nodes"]}
    expected_types = {"OBSERVATION", "PREPROCESSING", "DATACUBE", "LULC_MODEL", "MEMORY", "EVENT", "RISK_MODEL", "ALERT"}
    for exp in expected_types:
        assert exp in node_types, f"Missing node type {exp} in lineage DAG"

    print(f"  Lineage DAG: {len(dag['nodes'])} Nodes, {len(dag['edges'])} Directed Provenance Edges.")
    print("PASSED: Data provenance lineage DAG confirmed.")


def test_observation_qa_and_screening():
    print("\n--- 3. Testing Cloud Masking & QA Radiometric Screening ---")
    degraded_payload = {
        "source": "sentinel2",
        "scene_id": "S2A_MSIL2A_20261124_DEGRADED_QA",
        "acquisition_date": "2026-11-24",
        "cloud_cover_pct": 45.0,  # High cloud cover
        "study_area_id": 2,
        "study_area_name": "Bengaluru Urban",
        "trigger_cascade": True
    }
    r = httpx.post(f"{BASE_URL}/ingest", json=degraded_payload, timeout=15.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    res = r.json()

    stage1 = next(s for s in res["stages"] if s["stage_id"] == 1)
    assert stage1["details"]["qa_status"] == "DEGRADED"
    assert stage1["details"]["quality_score"] <= 0.70
    assert "computed_indices" in stage1["details"]

    print(f"  Cloud Cover: 45.0% -> QA Status: {stage1['details']['qa_status']} (Quality: {stage1['details']['quality_score']})")
    print("PASSED: Radiometric quality screening verified.")


def test_full_7_stage_cascade_execution():
    print("\n--- 4. Testing Full 7-Stage Cascade Execution ---")
    clean_payload = {
        "source": "sentinel2",
        "scene_id": "S2B_MSIL2A_20261128_T43PGQ_CLEAN",
        "acquisition_date": "2026-11-28",
        "cloud_cover_pct": 4.5,
        "study_area_id": 2,
        "study_area_name": "Bengaluru Urban",
        "trigger_cascade": True
    }
    r = httpx.post(f"{BASE_URL}/ingest", json=clean_payload, timeout=20.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    res = r.json()

    assert res["status"] == "SUCCESS"
    assert len(res["stages"]) == 7
    assert res["total_duration_ms"] > 0

    expected_stages = [
        "Observation QA & Radiometric Preprocessing",
        "Multi-Temporal Data Cube Auto-Extension",
        "AI LULC & Shannon Uncertainty Classification",
        "Change Trajectory & Persistence Verification",
        "Transformation Event & Memory Synchronization",
        "Risk & Hotspot Cluster Recalculation",
        "Early Warning & Automated SMS Dispatch"
    ]
    for idx, exp_name in enumerate(expected_stages):
        stage = res["stages"][idx]
        assert stage["stage_name"] == exp_name
        assert stage["status"] == "COMPLETED"

    print(f"  Job {res['job_id']}: Completed all 7 stages in {res['total_duration_ms']:.1f}ms.")
    print("PASSED: Full 7-stage automated cascade pipeline verified.")


def test_datacube_auto_extension_persistence():
    print("\n--- 5. Testing Multi-Temporal Data Cube Auto-Extension ---")
    # Verify that the datacube now contains the newly ingested observation date
    r = httpx.get("http://localhost:8000/api/datacube/units", timeout=10.0)
    assert r.status_code == 200
    units = r.json()
    assert len(units) >= 8

    # Check that unit has historical observations intact (non-destructive)
    sample = units[0]
    obs_dates = [o["date"] for o in sample.get("observations", [])]
    assert "2026-11-28" in obs_dates, "Newly ingested date not found in spatial unit observations"
    assert "2022-04-15" in obs_dates, "Historical baseline date lost (destructive overwrite violation)"

    print(f"  Spatial Unit {sample['location_id']} Observations: {len(obs_dates)} epochs (2022 -> 2026).")
    print("PASSED: Non-destructive data cube auto-extension verified.")


def test_transformation_memory_synchronization():
    print("\n--- 6. Testing Transformation Memory Audit Synchronization ---")
    r = httpx.get("http://localhost:8000/api/memory/stats", timeout=10.0)
    assert r.status_code == 200
    stats = r.json()

    assert stats["total_records"] > 0
    assert stats["unique_locations"] >= 8

    print(f"  Transformation Memory: {stats['total_records']} total records across {stats['unique_locations']} locations.")
    print("PASSED: Transformation memory audit synchronization confirmed.")


def test_downstream_risk_and_hotspot_recalculation():
    print("\n--- 7. Testing Downstream Risk & Hotspot Cluster Refresh ---")
    r_risk = httpx.get("http://localhost:8000/api/risk/summary", timeout=10.0)
    assert r_risk.status_code == 200
    risk_summary = r_risk.json()

    r_hot = httpx.get("http://localhost:8000/api/hotspots/summary", timeout=10.0)
    assert r_hot.status_code == 200
    hot_summary = r_hot.json()

    total_st = risk_summary.get("total_stations_evaluated") or risk_summary.get("total_stations")
    assert total_st == 8
    assert hot_summary["total_hotspots"] >= 4

    print(f"  Risk Profile: {total_st} stations synchronized.")
    print(f"  Hotspot Clusters: {hot_summary['total_hotspots']} active clusters ({hot_summary['total_area_hectares']} ha).")
    print("PASSED: Downstream risk and hotspot cluster synchronization confirmed.")


def test_recalculation_endpoint_and_job_history():
    print("\n--- 8. Testing Trigger-Recalculation & Execution Job History ---")
    r_recalc = httpx.post(f"{BASE_URL}/trigger-recalculation?study_area_name=Bengaluru%20Urban", timeout=20.0)
    assert r_recalc.status_code == 200
    recalc_job = r_recalc.json()
    assert recalc_job["status"] == "SUCCESS"

    r_jobs = httpx.get(f"{BASE_URL}/jobs", timeout=10.0)
    assert r_jobs.status_code == 200
    jobs = r_jobs.json()
    assert len(jobs) >= 2, f"Expected at least 2 jobs in history, got {len(jobs)}"

    latest = jobs[0]
    assert "job_id" in latest and "stages" in latest
    assert latest["downstream_impacts"]["risk_recalculated"] is True

    print(f"  Retrieved {len(jobs)} historical cascade jobs. Latest: {latest['job_id']}.")
    print("PASSED: Execution job history and on-demand recalculation verified.")


if __name__ == "__main__":
    test_pipeline_versioning_and_registry()
    test_provenance_lineage_dag()
    test_observation_qa_and_screening()
    test_full_7_stage_cascade_execution()
    test_datacube_auto_extension_persistence()
    test_transformation_memory_synchronization()
    test_downstream_risk_and_hotspot_recalculation()
    test_recalculation_endpoint_and_job_history()
    print("\n" + "=" * 64)
    print("ALL 8 SELF-UPDATING PIPELINE TESTS PASSED (PHASE 15)!")
    print("=" * 64)
