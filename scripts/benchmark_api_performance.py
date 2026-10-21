#!/usr/bin/env python3
"""
LAND-XAI Analytical Engine Performance & Latency Benchmark.
Executes repeated multi-sample requests across critical analytical REST endpoints,
calculates p50, p95, p99 latency percentiles, and evaluates throughput (RPS).
"""

import sys
import time
import httpx
import statistics

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:8000/api"

# ANSI Colors
GREEN = "\033[92m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
RESET = "\033[0m"

BENCHMARK_TARGETS = [
    {
        "name": "System Health Telemetry",
        "method": "GET",
        "endpoint": "/health",
        "payload": None
    },
    {
        "name": "Statewide Study Areas",
        "method": "GET",
        "endpoint": "/study-areas",
        "payload": None
    },
    {
        "name": "Multi-Temporal Data Cube Summary",
        "method": "GET",
        "endpoint": "/datacube/summary",
        "payload": None
    },
    {
        "name": "Spatial Timeseries Extraction",
        "method": "GET",
        "endpoint": "/datacube/timeseries/BLR-WHI-002",
        "payload": None
    },
    {
        "name": "AI LULC Multi-Model Inference",
        "method": "POST",
        "endpoint": "/lulc/classify/point",
        "payload": {
            "model_name": "random_forest",
            "features": [0.08, 0.11, 0.14, 0.18, 0.28, 0.22, 0.12, -0.45, 0.38, 0.10, 0.15, -0.35]
        }
    },
    {
        "name": "5-Stage Persistent Verification",
        "method": "GET",
        "endpoint": "/verification/unit/BLR-WHI-002",
        "payload": None
    },
    {
        "name": "Transformation Memory Stats",
        "method": "GET",
        "endpoint": "/memory/stats",
        "payload": None
    },
    {
        "name": "3-Year Risk Forecast Engine",
        "method": "GET",
        "endpoint": "/risk/summary",
        "payload": None
    },
    {
        "name": "Spatial Hotspot Clustering",
        "method": "GET",
        "endpoint": "/hotspots/summary",
        "payload": None
    },
    {
        "name": "Contingency Confusion Matrix",
        "method": "GET",
        "endpoint": "/validation/confusion-matrix",
        "payload": None
    },
    {
        "name": "Pontius Component Decomposition",
        "method": "GET",
        "endpoint": "/validation/pontius",
        "payload": None
    }
]

def benchmark_endpoint(client: httpx.Client, target: dict, iterations: int = 25):
    latencies = []
    method = target["method"]
    url = f"{BASE_URL}{target['endpoint']}"
    payload = target["payload"]

    for _ in range(iterations):
        t0 = time.perf_counter()
        if method == "GET":
            resp = client.get(url)
        else:
            resp = client.post(url, json=payload)
        t1 = time.perf_counter()

        if resp.status_code == 200:
            latencies.append((t1 - t0) * 1000.0) # ms
        else:
            print(f"Warning: {target['name']} returned status {resp.status_code}")

    if not latencies:
        return None

    latencies.sort()
    p50 = statistics.median(latencies)
    p95 = latencies[int(len(latencies) * 0.95)]
    p99 = latencies[-1]
    mean_lat = statistics.mean(latencies)
    stdev_lat = statistics.stdev(latencies) if len(latencies) > 1 else 0.0

    return {
        "name": target["name"],
        "method": method,
        "endpoint": target["endpoint"],
        "samples": len(latencies),
        "mean_ms": mean_lat,
        "std_ms": stdev_lat,
        "p50_ms": p50,
        "p95_ms": p95,
        "p99_ms": p99,
        "throughput_rps": 1000.0 / mean_lat if mean_lat > 0 else 0.0
    }

def main():
    print(f"\n{BOLD}{CYAN}========================================================================================{RESET}")
    print(f"{BOLD}{CYAN} LAND-XAI: Analytical Engine Latency & Throughput Benchmark{RESET}")
    print(f"{BOLD}{CYAN} Scientific Validation of Real-Time Geospatial Serving Efficiency{RESET}")
    print(f"{BOLD}{CYAN}========================================================================================{RESET}\n")

    client = httpx.Client(timeout=10.0)

    # Health check
    try:
        r = client.get(f"{BASE_URL}/health")
        if r.status_code != 200:
            print("Error: Target ML service is not healthy.")
            sys.exit(1)
    except Exception as e:
        print(f"Error connecting to ML service: {e}")
        sys.exit(1)

    results = []
    print(f"Benchmarking {len(BENCHMARK_TARGETS)} endpoints (25 samples each)...\n")

    for target in BENCHMARK_TARGETS:
        print(f"Testing {target['name']:<36} ... ", end="", flush=True)
        res = benchmark_endpoint(client, target, iterations=25)
        if res:
            print(f"{GREEN}DONE{RESET} (p50: {res['p50_ms']:.2f}ms, p95: {res['p95_ms']:.2f}ms)")
            results.append(res)
        else:
            print(f"{YELLOW}FAILED{RESET}")

    print(f"\n{BOLD}{CYAN}========================================================================================{RESET}")
    print(f"{BOLD}{'Target Analytical Endpoint':<34} | {'Req':<4} | {'Mean ± Std (ms)':<16} | {'p50 (ms)':<9} | {'p95 (ms)':<9} | {'RPS':<8}{RESET}")
    print(f"{BOLD}{CYAN}-----------------------------------+------+------------------+-----------+-----------+--------{RESET}")

    for r in results:
        mean_std = f"{r['mean_ms']:.1f} ± {r['std_ms']:.1f}"
        print(f"{r['name']:<34} | {r['method']:<4} | {mean_std:<16} | {r['p50_ms']:<9.2f} | {r['p95_ms']:<9.2f} | {r['throughput_rps']:<8.1f}")

    print(f"{BOLD}{CYAN}========================================================================================{RESET}")

    avg_p50 = statistics.mean(r["p50_ms"] for r in results)
    avg_p95 = statistics.mean(r["p95_ms"] for r in results)
    avg_rps = statistics.mean(r["throughput_rps"] for r in results)

    print(f"\n{BOLD}Aggregate Serving Efficiency:{RESET}")
    print(f" - Average Median Latency (p50): {GREEN}{BOLD}{avg_p50:.2f} ms{RESET}")
    print(f" - Average Tail Latency (p95):   {GREEN}{BOLD}{avg_p95:.2f} ms{RESET}")
    print(f" - Mean Analytical Throughput:   {CYAN}{BOLD}{avg_rps:.1f} req/sec{RESET}\n")

if __name__ == "__main__":
    main()
