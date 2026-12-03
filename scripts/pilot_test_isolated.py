"""Subprocess-isolated pilot test script for INF12107 Project (Kelompok 5).

Each trial runs in a fresh Python child process. The parent monitors the child's
CPU% and RSS memory via psutil strictly between READY and DONE signals so
subprocess creation and import overhead are excluded from all measurements.
"""

from __future__ import annotations

import csv
import os
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

import psutil

MIB = 1024 ** 2
SAMPLE_INTERVAL_SEC = 0.05
PAUSE_BETWEEN_RUNS_SEC = 1.0
MIN_SAFE_AVAIL_RAM_MIB = 1024.0
LOGICAL_CORES = psutil.cpu_count(logical=True) or 1
WORKER_PATH = Path(__file__).resolve().parent / "workload_worker.py"


def run_isolated_trial(
    workload_key: str,
    workload_label: str,
    input_size: int,
    repetition: int,
    repeats: int = 12,
    matmul_repeats: int = 80,
    blas_threads: int = 4,
) -> dict:
    """Spawn a child process for one trial and monitor its CPU% and RSS."""
    avail_before_mib = psutil.virtual_memory().available / MIB
    if avail_before_mib < MIN_SAFE_AVAIL_RAM_MIB:
        raise MemoryError(
            f"Available system RAM too low before run ({avail_before_mib:.1f} MiB < {MIN_SAFE_AVAIL_RAM_MIB:.1f} MiB)."
        )

    cmd = [
        sys.executable,
        str(WORKER_PATH),
        "--workload",
        workload_key,
        "--size",
        str(input_size),
        "--repeats",
        str(repeats),
        "--matmul-repeats",
        str(matmul_repeats),
        "--blas-threads",
        str(blas_threads),
    ]

    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    try:
        ready_line = proc.stdout.readline().strip()
        if ready_line != "READY":
            stderr_out = proc.stderr.read()
            raise RuntimeError(f"Worker did not signal READY (got {ready_line!r}): {stderr_out}")

        child_ps = psutil.Process(proc.pid)
        ram_initial_bytes = child_ps.memory_info().rss
        child_ps.cpu_percent(interval=None)  # prime baseline

        cpu_samples: list[float] = []
        ram_samples_bytes: list[int] = [ram_initial_bytes]
        sys_avail_min_mib = psutil.virtual_memory().available / MIB
        stop_event = threading.Event()

        def sampler() -> None:
            nonlocal sys_avail_min_mib
            while not stop_event.wait(SAMPLE_INTERVAL_SEC):
                try:
                    cpu_samples.append(child_ps.cpu_percent(interval=None))
                    ram_samples_bytes.append(child_ps.memory_info().rss)
                    cur_avail = psutil.virtual_memory().available / MIB
                    if cur_avail < sys_avail_min_mib:
                        sys_avail_min_mib = cur_avail
                except psutil.NoSuchProcess:
                    break

        monitor = threading.Thread(target=sampler, daemon=True)
        monitor.start()

        done_line = proc.stdout.readline().strip()
        stop_event.set()
        monitor.join(timeout=1.0)

        if not done_line.startswith("DONE "):
            stderr_out = proc.stderr.read()
            raise RuntimeError(f"Worker did not signal DONE (got {done_line!r}): {stderr_out}")

        duration_sec = float(done_line.split()[1])

        if not cpu_samples:
            cpu_samples.append(child_ps.cpu_percent(interval=None))
        ram_samples_bytes.append(child_ps.memory_info().rss)

        # Allow child to exit cleanly
        if proc.stdin:
            proc.stdin.write("EXIT\n")
            proc.stdin.flush()
        proc.wait(timeout=5)
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()

    if sys_avail_min_mib < MIN_SAFE_AVAIL_RAM_MIB:
        raise MemoryError(
            f"Available system RAM dropped below safety threshold during run ({sys_avail_min_mib:.1f} MiB)."
        )

    cpu_raw_mean = statistics.mean(cpu_samples)
    cpu_norm_mean = cpu_raw_mean / LOGICAL_CORES

    ram_initial_mib = ram_initial_bytes / MIB
    ram_mean_mib = statistics.mean(ram_samples_bytes) / MIB
    ram_peak_mib = max(ram_samples_bytes) / MIB
    ram_increase_mib = (max(ram_samples_bytes) - ram_initial_bytes) / MIB

    return {
        "workload_type": workload_label,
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
        "sys_avail_before_mib": round(avail_before_mib, 2),
        "sys_avail_min_mib": round(sys_avail_min_mib, 2),
    }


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
                    key, label, size, rep, repeats=12, matmul_repeats=80, blas_threads=4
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

    out_path = Path(__file__).resolve().parent.parent / "docs" / "pilot_test_isolated_results.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)
    print(f"\nIsolated pilot test saved to: {out_path}")


if __name__ == "__main__":
    main()
