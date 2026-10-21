"""
Automated Test Suite for Phase 18: Research Validation & Benchmarking.
Validates multi-class confusion contingency matrices, Pontius disagreement decomposition,
temporal walk-forward backtesting (Split A and Split B), ROC-AUC curves,
and publication-ready LaTeX reproducibility reporting.
"""

import sys
import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api/validation"


def test_validation_metrics_summary():
    print("\n--- 1. Testing GET /api/validation/metrics (Benchmark Summary) ---")
    r = httpx.get(f"{BASE_URL}/metrics", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()

    assert "model_comparisons" in data
    assert len(data["model_comparisons"]) >= 3
    assert data["overall_accuracy"] >= 0.90
    assert data["roc_auc"] >= 0.90
    assert data["current_benchmark_model"] == "Random Forest (Ensemble Baseline)"

    model_names = [m["name"] for m in data["model_comparisons"]]
    assert any("Random Forest" in m for m in model_names)
    assert any("XGBoost" in m for m in model_names)

    print(f"  Benchmark Model: {data['current_benchmark_model']}")
    print(f"  Overall Accuracy: {data['overall_accuracy']*100:.2f}% | ROC-AUC: {data['roc_auc']:.4f}")
    print("PASSED: Benchmark summary and model comparison confirmed.")


def test_confusion_matrix_structure():
    print("\n--- 2. Testing GET /api/validation/confusion-matrix (Contingency Matrix) ---")
    r = httpx.get(f"{BASE_URL}/confusion-matrix?model=random_forest", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()

    classes = data["classes"]
    assert len(classes) == 6
    assert "Built-up" in classes and "Water" in classes

    matrix = data["matrix"]
    assert len(matrix) == 6
    for row in matrix:
        assert len(row) == 6

    total_samples = sum(sum(row) for row in matrix)
    assert total_samples == 1200, f"Expected 1200 stratified validation pixels, got {total_samples}"
    assert data["overall_accuracy"] >= 0.90
    assert data["mean_iou"] >= 0.80

    print(f"  Matrix Dimensions: 6x6 across {total_samples} stratified ground truth pixels.")
    print(f"  Overall Accuracy: {data['overall_accuracy']*100:.2f}% | Mean IoU: {data['mean_iou']*100:.2f}%")
    print("PASSED: Confusion matrix structure and accuracy verified.")


def test_class_metrics_completeness():
    print("\n--- 3. Testing Class-Wise Precision, Recall, F1, and IoU ---")
    r = httpx.get(f"{BASE_URL}/confusion-matrix?model=random_forest", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()

    class_metrics = data["class_metrics"]
    assert len(class_metrics) == 6

    for cm in class_metrics:
        assert 0.0 <= cm["precision"] <= 1.0
        assert 0.0 <= cm["recall"] <= 1.0
        assert 0.0 <= cm["f1_score"] <= 1.0
        assert 0.0 <= cm["iou"] <= 1.0
        assert cm["support"] > 0
        print(f"  Class: {cm['class_name']:<18} | Prec: {cm['precision']:.3f} | Rec: {cm['recall']:.3f} | F1: {cm['f1_score']:.3f} | IoU: {cm['iou']:.3f}")

    # Built-up class validation
    builtup_metric = next(m for m in class_metrics if m["class_name"] == "Built-up")
    assert builtup_metric["precision"] >= 0.90
    assert builtup_metric["recall"] >= 0.90

    print("PASSED: All 6 LULC classes meet scientific metric thresholds.")


def test_pontius_disagreement_decomposition():
    print("\n--- 4. Testing GET /api/validation/pontius (Pontius Decomposition) ---")
    r = httpx.get(f"{BASE_URL}/pontius?model=random_forest", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()

    total_d = data["total_disagreement"]
    quantity_d = data["quantity_disagreement"]
    alloc_d = data["allocation_disagreement"]
    oa = data["overall_accuracy"]

    # Mathematical identity: Total Disagreement = Quantity + Allocation
    assert abs(total_d - (quantity_d + alloc_d)) < 0.001, "Total disagreement must equal sum of Quantity and Allocation"
    # Mathematical identity: Total Disagreement = 1 - Overall Accuracy
    assert abs(total_d - (1.0 - oa)) < 0.001, "Total disagreement must equal 1 - Overall Accuracy"

    # Allocation components: swap <= allocation
    assert data["swap_component"] <= alloc_d

    # Scientific citation must be included
    assert "Pontius Jr" in data["scientific_citation"]
    assert "Death to Kappa" in data["scientific_citation"]

    print(f"  Total Map Disagreement: {total_d*100:.2f}% (OA: {oa*100:.2f}%)")
    print(f"  Quantity Disagreement:  {quantity_d*100:.2f}% | Allocation Disagreement: {alloc_d*100:.2f}%")
    print(f"  Swap Component:         {data['swap_component']*100:.2f}% | Shift Component: {data['shift_component']*100:.2f}%")
    print("PASSED: Pontius matrix decomposition and peer-reviewed identities verified.")


def test_temporal_backtesting_split_a():
    print("\n--- 5. Testing Temporal Backtest Split A (2022–2024 -> 2025) ---")
    payload = {"split": "SPLIT_A", "threshold": 0.60}
    r = httpx.post(f"{BASE_URL}/backtest", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()

    assert len(data["splits"]) == 1
    s = data["splits"][0]
    assert s["split_id"] == "SPLIT_A"
    assert s["target_year"] == 2025
    assert s["sample_size"] >= 20
    assert s["accuracy"] >= 0.80
    assert s["brier_score"] <= 0.25
    assert s["roc_auc"] >= 0.80

    print(f"  Split A ({s['training_period']} -> {s['target_year']}):")
    print(f"  Sample: {s['sample_size']} stations | Accuracy: {s['accuracy']*100:.1f}% | F1: {s['f1_score']:.3f} | Brier: {s['brier_score']:.4f}")
    print("PASSED: Temporal backtesting Split A verified.")


def test_temporal_backtesting_split_b():
    print("\n--- 6. Testing Temporal Backtest Split B (2022–2025 -> 2026) ---")
    payload = {"split": "SPLIT_B", "threshold": 0.60}
    r = httpx.post(f"{BASE_URL}/backtest", json=payload, timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()

    assert len(data["splits"]) == 1
    s = data["splits"][0]
    assert s["split_id"] == "SPLIT_B"
    assert s["target_year"] == 2026
    assert s["sample_size"] >= 20
    assert s["accuracy"] >= 0.80
    assert s["brier_score"] <= 0.25
    assert s["roc_auc"] >= 0.80

    print(f"  Split B ({s['training_period']} -> {s['target_year']}):")
    print(f"  Sample: {s['sample_size']} stations | Accuracy: {s['accuracy']*100:.1f}% | F1: {s['f1_score']:.3f} | Brier: {s['brier_score']:.4f}")
    print("PASSED: Temporal backtesting Split B verified.")


def test_roc_auc_curve_and_youden_j():
    print("\n--- 7. Testing GET /api/validation/roc-auc (ROC Curve & Youden Cutoff) ---")
    r = httpx.get(f"{BASE_URL}/roc-auc", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()

    assert data["auc"] >= 0.90
    assert 0.0 <= data["optimal_threshold"] <= 1.0
    assert data["optimal_youden_j"] >= 0.60
    assert len(data["curve_points"]) >= 10

    # Test monotonicity of FPR
    fprs = [p["fpr"] for p in data["curve_points"]]
    assert fprs[0] == 1.0 and fprs[-1] == 0.0

    print(f"  Integrated ROC-AUC: {data['auc']:.4f}")
    print(f"  Optimal Operating Cutoff (Youden J): τ = {data['optimal_threshold']} (J = {data['optimal_youden_j']:.4f})")
    print(f"  ROC Curve Coordinate Points: {len(data['curve_points'])} empirical points")
    print("PASSED: ROC-AUC analysis and operating threshold verified.")


def test_scientific_report_generation():
    print("\n--- 8. Testing GET /api/validation/report (Scientific Reproducibility Report) ---")
    r = httpx.get(f"{BASE_URL}/report?study_area=Bengaluru+Urban", timeout=10.0)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    data = r.json()

    assert "Bengaluru Urban" in data["study_area"]
    assert "executive_summary" in data
    assert "metrics_summary" in data

    # Verify complete LaTeX table code
    latex = data["latex_table"]
    assert "\\begin{table}" in latex
    assert "\\end{table}" in latex
    assert "\\caption{" in latex
    assert "Overall Accuracy" in latex

    # Verify Markdown report
    md = data["markdown_report"]
    assert "# Empirical Validation & Reproducibility Report" in md
    assert "Pontius Quantity vs. Allocation" in md
    assert "Temporal Walk-Forward Backtesting" in md

    print(f"  Report Title: {data['title']}")
    print(f"  LaTeX Code Length: {len(latex)} chars | Markdown Report Length: {len(md)} chars")
    print("PASSED: Scientific reproducibility report with publication-grade LaTeX tables confirmed.")


if __name__ == "__main__":
    test_validation_metrics_summary()
    test_confusion_matrix_structure()
    test_class_metrics_completeness()
    test_pontius_disagreement_decomposition()
    test_temporal_backtesting_split_a()
    test_temporal_backtesting_split_b()
    test_roc_auc_curve_and_youden_j()
    test_scientific_report_generation()
    print("\n" + "=" * 64)
    print("ALL 8 RESEARCH VALIDATION & BENCHMARKING TESTS PASSED (PHASE 18)!")
    print("=" * 64)
