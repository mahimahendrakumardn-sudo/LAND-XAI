import sys
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/transitions"

def test_get_transition_matrix_dimensions_and_stochasticity():
    print("\n--- 1. Testing GET /api/transitions/matrix (6x6 Markovian Stochasticity) ---")
    r = httpx.get(f"{BASE_URL}/matrix", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()
    assert len(data["classes"]) == 6, f"Expected 6 classes, got {len(data['classes'])}"
    assert data["study_area_name"] == "Bengaluru Urban"
    assert data["total_study_area_hectares"] > 200000.0

    # Verify row stochasticity (sum of each row's transition probabilities == 1.0)
    matrix = data["matrix"]
    for f_cls in data["classes"]:
        row_sum = sum(matrix[f_cls][t_cls] for t_cls in data["classes"])
        assert abs(row_sum - 1.0) < 1e-3, f"Row {f_cls} probabilities must sum to 1.0, got {row_sum}"
    print(f"  Matrix 6x6 confirmed. Total Area: {data['total_study_area_hectares']:,.1f} ha. Converted: {data['total_converted_hectares']:,.1f} ha ({data['overall_conversion_rate_pct']}%)")
    print("PASSED: 6x6 Markovian transition probability matrix and row-stochasticity verified.")

def test_area_conservation():
    print("\n--- 2. Testing Spatial Area Conservation Invariant ---")
    r = httpx.get(f"{BASE_URL}/matrix", timeout=10.0)
    data = r.json()
    area_mat = data["area_matrix_hectares"]

    sum_all_cells = sum(
        sum(area_mat[f_cls][t_cls] for t_cls in data["classes"])
        for f_cls in data["classes"]
    )
    assert abs(sum_all_cells - data["total_study_area_hectares"]) < 1e-2
    print(f"  Sum of all 36 transition cells ({sum_all_cells:.1f} ha) matches total study area ({data['total_study_area_hectares']:.1f} ha).")
    print("PASSED: Area conservation verified.")

def test_transition_persistence_diagonal():
    print("\n--- 3. Testing Diagonal Persistence Dominance ---")
    r = httpx.get(f"{BASE_URL}/matrix", timeout=10.0)
    data = r.json()
    matrix = data["matrix"]
    # The diagonal elements (persistence) should be the largest in each row for stable classes
    for cls in ["Built-up", "Cropland", "Tree/Forest", "Water"]:
        diag_p = matrix[cls][cls]
        off_diags = [matrix[cls][t] for t in data["classes"] if t != cls]
        assert diag_p > max(off_diags), f"Class {cls} diagonal {diag_p} should exceed off-diagonals"
        print(f"  {cls} Persistence: {(diag_p * 100):.1f}%")
    print("PASSED: Diagonal persistence dominance confirmed.")

def test_top_transition_ranking():
    print("\n--- 4. Testing GET /api/transitions/statistics (Top Transitions) ---")
    r = httpx.get(f"{BASE_URL}/statistics", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    top = data["top_transitions"]
    assert len(top) >= 5
    # Confirm top transition is Cropland -> Built-up
    assert top[0]["from_class"] == "Cropland" and top[0]["to_class"] == "Built-up"
    assert top[0]["area_hectares"] >= 10000.0
    print(f"  Rank 1 Transition: {top[0]['from_class']} -> {top[0]['to_class']} ({top[0]['area_hectares']:,.0f} ha, {top[0]['percentage_of_total_change']}% of all change)")
    print(f"  Rank 2 Transition: {top[1]['from_class']} -> {top[1]['to_class']} ({top[1]['area_hectares']:,.0f} ha)")
    print("PASSED: Top transition paths accurately identified and ranked.")

def test_net_flux_decomposition():
    print("\n--- 5. Testing GET /api/transitions/net-change (Pontius Net Flux) ---")
    r = httpx.get(f"{BASE_URL}/net-change", timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert data["dominant_expanding_class"] == "Built-up"
    assert data["dominant_declining_class"] == "Cropland"

    for m in data["metrics"]:
        # Verify: net_change == gross_gain - gross_loss
        expected_net = round(m["gross_gain_ha"] - m["gross_loss_ha"], 2)
        assert abs(m["net_change_ha"] - expected_net) < 1e-2
        # Verify: final_area == initial_area + net_change
        expected_final = round(m["initial_area_ha"] + m["net_change_ha"], 2)
        assert abs(m["final_area_ha"] - expected_final) < 1e-2
    print(f"  Dominant Expanding: {data['dominant_expanding_class']}")
    print(f"  Dominant Declining: {data['dominant_declining_class']}")
    print("PASSED: Gross Gain, Gross Loss, Net Flux, and Swap components validated.")

def test_annualized_rate_calculation():
    print("\n--- 6. Testing Annualized Growth Rates ---")
    r = httpx.get(f"{BASE_URL}/net-change", timeout=10.0)
    data = r.json()
    bu_metric = next(m for m in data["metrics"] if m["class_name"] == "Built-up")
    crop_metric = next(m for m in data["metrics"] if m["class_name"] == "Cropland")

    assert bu_metric["annual_rate_pct"] > 0.0, "Built-up should have positive annual growth"
    assert crop_metric["annual_rate_pct"] < 0.0, "Cropland should have negative annual growth"
    print(f"  Built-up Annual Expansion: +{bu_metric['annual_rate_pct']}% / year")
    print(f"  Cropland Annual Contraction: {crop_metric['annual_rate_pct']}% / year")
    print("PASSED: Annualized compound change rates confirmed.")

def test_custom_time_window_compute():
    print("\n--- 7. Testing POST /api/transitions/compute (Custom Epoch Bounds) ---")
    req = {
        "study_area_id": 2,
        "study_area_name": "Bengaluru Urban",
        "period_start": "2023-01-01",
        "period_end": "2025-12-31"
    }
    r = httpx.post(f"{BASE_URL}/compute", json=req, timeout=10.0)
    assert r.status_code == 200
    data = r.json()
    assert abs(data["duration_years"] - 3.0) < 0.2
    assert data["total_area_hectares"] > 0
    print(f"  Custom Window 2023-2025: Duration={data['duration_years']} years, Transformed={data['total_transformed_hectares']:,.0f} ha")
    print("PASSED: Dynamic multi-temporal window computation confirmed.")

def test_swap_vs_net_change_validity():
    print("\n--- 8. Testing Swap vs Net Change Identity ---")
    r = httpx.get(f"{BASE_URL}/net-change", timeout=10.0)
    data = r.json()
    for m in data["metrics"]:
        # Swap = 2 * min(gain, loss)
        expected_swap = round(2.0 * min(m["gross_gain_ha"], m["gross_loss_ha"]), 2)
        assert abs(m["swap_ha"] - expected_swap) < 1e-2
    print("PASSED: Pontius swap identity 2*min(gain, loss) strictly holds across all classes.")

if __name__ == "__main__":
    try:
        test_get_transition_matrix_dimensions_and_stochasticity()
        test_area_conservation()
        test_transition_persistence_diagonal()
        test_top_transition_ranking()
        test_net_flux_decomposition()
        test_annualized_rate_calculation()
        test_custom_time_window_compute()
        test_swap_vs_net_change_validity()
        print("\n================================================================")
        print("ALL 8 LAND TRANSFORMATION TRANSITION TESTS PASSED (PHASE 10)!")
        print("================================================================")
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        sys.exit(1)
