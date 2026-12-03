"""Pilot test script for INF12107 Project (Kelompok 5).

Tests measurement harness, RAM safety, sample counts, CPU/RAM variation,
and threadpoolctl settings across small repetitions of the planned workloads.
"""

from __future__ import annotations

import csv
import gc
import os
import statistics
import threading
import time
from pathlib import Path

import numpy as np
import psutil
from threadpoolctl import threadpool_limits

MIB = 1024 ** 2
SAMPLE_INTERVAL_SEC = 0.05
PAUSE_BETWEEN_RUNS_SEC = 1.0
MIN_SAFE_AVAIL_RAM_MIB = 1024.0
LOGICAL_CORES = psutil.cpu_count(logical=True) or 1


def workload_cpu_intensive(iterations: int) -> float:
    """Pure Python arithmetic loop stressing a single CPU thread."""
    acc = 0.0
    for i in range(1, iterations + 1):
        acc += (i % 97) * 0.125 - (i % 31) * 0.0625
    return acc


def workload_memory_intensive(num_elements: int, repeats: int = 5) -> float:
    """Allocate and repeatedly transform a NumPy float64 array to force real RSS usage."""
    arr = np.arange(num_elements, dtype=np.float64)
    total = 0.0
    for _ in range(repeats):
        arr *= 1.00001
        arr += 0.25
        total += float(arr.sum())
    del arr
    return total


def workload_mixed(matrix_dim: int, blas_threads: int = 4, matmul_repeats: int = 20) -> float:
    """Matrix allocation and repeated multiplication under controlled BLAS threads."""
    with threadpool_limits(limits=blas_threads):
        a = np.linspace(0.1, 1.5, matrix_dim * matrix_dim, dtype=np.float64).reshape(
            matrix_dim, matrix_dim
        )
        b = np.linspace(1.5, 0.1, matrix_dim * matrix_dim, dtype=np.float64).reshape(
            matrix_dim, matrix_dim
        )
        acc = 0.0
        for _ in range(matmul_repeats):
            c = a @ b
            c += 0.01
            acc += float(c[0, 0])
            del c
        del a, b
    return acc


def measure_run(
    proc: psutil.Process,
    workload_name: str,
    input_size: int,
    repetition: int,
    fn,
    *args,
    **kwargs,
) -> dict:
    """Execute one workload run while sampling process CPU% and RSS memory."""
    avail_mib = psutil.virtual_memory().available / MIB
    if avail_mib < MIN_SAFE_AVAIL_RAM_MIB:
        raise MemoryError(
            f"Available system RAM too low ({avail_mib:.1f} MiB < {MIN_SAFE_AVAIL_RAM_MIB:.1f} MiB). Aborting safely."
        )

    gc.collect()
    time.sleep(0.2)

    ram_initial_bytes = proc.memory_info().rss
    proc.cpu_percent(interval=None)  # prime baseline

    cpu_samples: list[float] = []
    ram_samples_bytes: list[int] = [ram_initial_bytes]
    stop_event = threading.Event()

    def sampler() -> None:
        while not stop_event.wait(SAMPLE_INTERVAL_SEC):
            cpu_samples.append(proc.cpu_percent(interval=None))
            ram_samples_bytes.append(proc.memory_info().rss)

    monitor = threading.Thread(target=sampler, daemon=True)
    monitor.start()

    t_start = time.perf_counter()
    _ = fn(*args, **kwargs)
    t_end = time.perf_counter()

    stop_event.set()
    monitor.join(timeout=1.0)

    # Capture final sample if execution finished before first tick
    if not cpu_samples:
        cpu_samples.append(proc.cpu_percent(interval=None))
    ram_samples_bytes.append(proc.memory_info().rss)

    gc.collect()

    duration_sec = t_end - t_start
    cpu_raw_mean = statistics.mean(cpu_samples)
    cpu_norm_mean = cpu_raw_mean / LOGICAL_CORES

    ram_initial_mib = ram_initial_bytes / MIB
    ram_mean_mib = statistics.mean(ram_samples_bytes) / MIB
    ram_peak_mib = max(ram_samples_bytes) / MIB
    ram_increase_mib = (max(ram_samples_bytes) - ram_initial_bytes) / MIB

    return {
        "workload_type": workload_name,
        "input_size": input_size,
        "repetition": repetition,
        "cpu_percent_raw": round(cpu_raw_mean, 4),
        "cpu_percent_norm": round(cpu_norm_mean, 4),
        "ram_initial_mib": round(ram_initial_mib, 4),
        "ram_mean_mib": round(ram_mean_mib, 4),
        "ram_peak_mib": round(ram_peak_mib, 4),
        "ram_increase_mib": round(ram_increase_mib, 4),
        "duration_sec": round(duration_sec, 6),
        "sample_count": len(cpu_samples),
        "sys_avail_ram_mib": round(psutil.virtual_memory().available / MIB, 2),
    }


def main() -> None:
    proc = psutil.Process(os.getpid())
    print(f"Logical CPUs: {LOGICAL_CORES}")
    print(f"Initial Available System RAM: {psutil.virtual_memory().available / MIB:.2f} MiB")

    # Warm-up
    _ = workload_cpu_intensive(1_000_000)
    _ = workload_memory_intensive(500_000, repeats=1)
    _ = workload_mixed(200, blas_threads=4, matmul_repeats=2)
    gc.collect()
    time.sleep(1.0)

    plan = [
        ("CPU Intensive", [25_000_000, 50_000_000, 75_000_000, 100_000_000], workload_cpu_intensive, {}),
        ("Memory Intensive", [8_000_000, 16_000_000, 24_000_000, 32_000_000], workload_memory_intensive, {"repeats": 5}),
        ("Mixed Workload (threads=4)", [400, 600, 800, 1000], workload_mixed, {"blas_threads": 4, "matmul_repeats": 20}),
    ]

    results: list[dict] = []
    for workload_name, sizes, fn, extra_kwargs in plan:
        for size in sizes:
            for rep in (1, 2):
                row = measure_run(proc, workload_name, size, rep, fn, size, **extra_kwargs)
                results.append(row)
                print(
                    f"[{row['workload_type']} | size={row['input_size']} | rep={row['repetition']}] "
                    f"dur={row['duration_sec']:.3f}s | samples={row['sample_count']} | "
                    f"cpu_raw={row['cpu_percent_raw']:.1f}% | cpu_norm={row['cpu_percent_norm']:.2f}% | "
                    f"ram_inc={row['ram_increase_mib']:.2f} MiB | ram_peak={row['ram_peak_mib']:.2f} MiB | "
                    f"sys_avail={row['sys_avail_ram_mib']:.0f} MiB"
                )
                time.sleep(PAUSE_BETWEEN_RUNS_SEC)

    out_path = Path(__file__).resolve().parent.parent / "docs" / "pilot_test_results.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)
    print(f"\nPilot test saved to: {out_path}")


if __name__ == "__main__":
    main()
