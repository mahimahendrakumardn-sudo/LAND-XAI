#!/usr/bin/env python3
"""
LAND-XAI Comprehensive Automated Test Suite Runner.
Executes all 17 research and operational test suites sequentially,
measures latency, evaluates exit codes, and provides publication-grade summary reporting.
"""

import os
import sys
import glob
import time
import subprocess
from datetime import datetime, timezone

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ANSI Color Codes
GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
RESET = "\033[0m"

def main():
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    tests_dir = os.path.join(root_dir, "tests")

    test_files = sorted(glob.glob(os.path.join(tests_dir, "test_*.py")))
    if not test_files:
        print(f"{RED}No test files found in {tests_dir}!{RESET}")
        sys.exit(1)

    print(f"\n{BOLD}{CYAN}======================================================================{RESET}")
    print(f"{BOLD}{CYAN} LAND-XAI: Automated System Regression Test Battery{RESET}")
    print(f"{BOLD}{CYAN} Comprehensive Verification Across All 18 Phases & Module 19{RESET}")
    print(f"{BOLD}{CYAN}======================================================================{RESET}")
    print(f"Timestamp: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print(f"Discovered Suites: {len(test_files)} automated test scripts\n")

    results = []
    total_start = time.time()

    for idx, test_path in enumerate(test_files, start=1):
        test_name = os.path.basename(test_path)
        print(f"[{idx:02d}/{len(test_files):02d}] Running {test_name:<36} ... ", end="", flush=True)

        t0 = time.time()
        res = subprocess.run([sys.executable, test_path], cwd=root_dir, capture_output=True, text=True)
        elapsed = time.time() - t0

        if res.returncode == 0:
            print(f"{GREEN}{BOLD}PASS{RESET} ({elapsed:.2f}s)")
            results.append((test_name, "PASS", elapsed, res.stdout, res.stderr))
        else:
            print(f"{RED}{BOLD}FAIL{RESET} ({elapsed:.2f}s)")
            results.append((test_name, "FAIL", elapsed, res.stdout, res.stderr))

    total_time = time.time() - total_start
    total_passed = sum(1 for _, status, _, _, _ in results if status == "PASS")
    pass_rate = (total_passed / len(results)) * 100.0

    print(f"\n{BOLD}{CYAN}======================================================================{RESET}")
    print(f"{BOLD} REGRESSION BATTERY RESULTS SUMMARY{RESET}")
    print(f"{BOLD}{CYAN}======================================================================{RESET}")
    print(f"Total Test Suites:  {len(results)}")
    print(f"Suites Passed:      {GREEN}{BOLD}{total_passed}{RESET}")
    print(f"Suites Failed:      {RED if total_passed < len(results) else GREEN}{BOLD}{len(results) - total_passed}{RESET}")
    print(f"Overall Pass Rate:  {GREEN if pass_rate == 100.0 else YELLOW}{BOLD}{pass_rate:.1f}%{RESET}")
    print(f"Total Execution:    {total_time:.2f} seconds")
    print(f"{BOLD}{CYAN}======================================================================{RESET}\n")

    if total_passed < len(results):
        print(f"{RED}{BOLD}Failed Suites Diagnostics:{RESET}")
        for name, status, el, out, err in results:
            if status == "FAIL":
                print(f"\n--- {name} STDOUT ---")
                print(out[:1500])
                print(f"--- {name} STDERR ---")
                print(err[:1500])
        sys.exit(1)
    else:
        print(f"{GREEN}{BOLD}[OK] ALL {len(results)} TEST SUITES PASSED SYSTEM INTEGRATION VERIFICATION!{RESET}\n")
        sys.exit(0)

if __name__ == "__main__":
    main()
