"""Final parameter validation pilot test for INF12107 Project (Kelompok 5).

Uses subprocess isolation via pilot_test_isolated.run_isolated_trial with
final candidate parameters:
- CPU Intensive: 25M, 50M, 75M, 100M
- Memory Intensive: 8M, 16M, 24M, 32M (repeats=20)
- Mixed Workload: 400, 600, 800, 1000 (matmul_repeats=200, blas_threads=4)
"""

from __future__ import annotations

import csv
import time
from pathlib import Path

import psutil

from pilot_test_isolated import (
    LOGICAL_CORES,
    MIB,
    PAUSE_BETWEEN_RUNS_SEC,
    run_isolated_trial,
)


def main() -> None:
    print(f"Logical CPUs: {LOGICAL_CORES}")
    print(f"Initial Available System RAM: {psutil.virtual_memory().available / MIB:.2f} MiB")

    # Warm-up subprocess (not recorded)
    _ = run_isolated_trial("mixed", "Warmup", 200, 0, repeats=1, matmul_repeats=2, blas_threads=4)
    time.sleep(1.0)

    plan = [
        ("cpu", "CPU Intensive", [25_000_000, 50_000_000, 75_000_000, 100_000_000]),
        ("memory", "Memory Intensive", [8_000_000, 16_000_000, 24_000_000, 32_000_000]),
        ("mixed", "Mixed Workload (threads=4)", [400, 600, 800, 1000]),
    ]

    results: list[dict] = []
    for key, label, sizes in plan:
        for size in sizes:
            for rep in (1, 2):
                row = run_isolated_trial(
                    key,
                    label,
                    size,
                    rep,
                    repeats=20,
                    matmul_repeats=200,
                    blas_threads=4,
                )
                results.append(row)
                print(
                    f"[{row['workload_type']} | size={row['input_size']} | rep={row['repetition']}] "
                    f"dur={row['duration_sec']:.3f}s | samples={row['sample_count']} | "
                    f"cpu_raw={row['cpu_percent_raw']:.1f}% | cpu_norm={row['cpu_percent_norm']:.2f}% | "
                    f"ram_init={row['ram_initial_mib']:.2f} | ram_inc={row['ram_increase_mib']:.2f} | "
                    f"ram_peak={row['ram_peak_mib']:.2f} MiB | sys_min={row['sys_avail_min_mib']:.0f} MiB"
                )
                time.sleep(PAUSE_BETWEEN_RUNS_SEC)

    out_path = (
        Path(__file__).resolve().parent.parent
        / "docs"
        / "pilot_test_final_validation_results.csv"
    )
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)
    print(f"\nFinal validation pilot test saved to: {out_path}")


if __name__ == "__main__":
    main()
