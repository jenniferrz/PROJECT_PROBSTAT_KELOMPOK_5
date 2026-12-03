"""Main data collection script for INF12107 Project (Kelompok 5).

Executes 120 isolated subprocess trials:
- 3 workloads (CPU Intensive, Memory Intensive, Mixed Workload)
- 4 input sizes per workload
- 10 repetitions per combination

Saves raw empirical measurements to 01_DATASET/dataset_original.csv.
"""

from __future__ import annotations

import csv
import statistics
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import psutil

MIB = 1024 ** 2
SAMPLE_INTERVAL_SEC = 0.05
PAUSE_BETWEEN_RUNS_SEC = 1.0
MIN_SAFE_AVAIL_RAM_MIB = 1024.0
MAX_RETRIES_PER_TRIAL = 2
TRIAL_TIMEOUT_SEC = 120.0
LOGICAL_CORES = psutil.cpu_count(logical=True) or 1

ROOT_DIR = Path(__file__).resolve().parent.parent
WORKER_PATH = Path(__file__).resolve().parent / "workload_worker.py"
OUTPUT_CSV = ROOT_DIR / "01_DATASET" / "dataset_original.csv"

FIELDNAMES = [
    "workload_type",
    "input_size",
    "input_unit",
    "repetition",
    "cpu_percent_raw",
    "cpu_percent_norm",
    "ram_initial_mib",
    "ram_mean_mib",
    "ram_peak_mib",
    "ram_increase_mib",
    "duration_sec",
    "sample_count",
    "sys_avail_before_mib",
    "sys_avail_min_mib",
    "status",
    "error_message",
    "timestamp",
]


def run_trial(
    workload_key: str,
    workload_label: str,
    input_size: int,
    input_unit: str,
    repetition: int,
    repeats: int = 20,
    matmul_repeats: int = 200,
    blas_threads: int = 4,
) -> dict:
    """Run one isolated subprocess trial and return its measurement dictionary."""
    timestamp = datetime.now().isoformat(timespec="seconds")
    avail_before_mib = psutil.virtual_memory().available / MIB

    base_row = {
        "workload_type": workload_label,
        "input_size": input_size,
        "input_unit": input_unit,
        "repetition": repetition,
        "cpu_percent_raw": "",
        "cpu_percent_norm": "",
        "ram_initial_mib": "",
        "ram_mean_mib": "",
        "ram_peak_mib": "",
        "ram_increase_mib": "",
        "duration_sec": "",
        "sample_count": "",
        "sys_avail_before_mib": round(avail_before_mib, 2),
        "sys_avail_min_mib": "",
        "status": "failed",
        "error_message": "",
        "timestamp": timestamp,
    }

    if avail_before_mib < MIN_SAFE_AVAIL_RAM_MIB:
        base_row["error_message"] = (
            f"Available RAM too low before run: {avail_before_mib:.1f} MiB < {MIN_SAFE_AVAIL_RAM_MIB:.1f} MiB"
        )
        return base_row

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
            stderr_out = proc.stderr.read().strip()
            base_row["error_message"] = f"Worker did not signal READY (got {ready_line!r}): {stderr_out}"
            return base_row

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
        monitor.join(timeout=2.0)

        if not done_line.startswith("DONE "):
            stderr_out = proc.stderr.read().strip()
            base_row["sys_avail_min_mib"] = round(sys_avail_min_mib, 2)
            base_row["error_message"] = f"Worker did not signal DONE (got {done_line!r}): {stderr_out}"
            return base_row

        duration_sec = float(done_line.split()[1])

        if not cpu_samples:
            cpu_samples.append(child_ps.cpu_percent(interval=None))
        ram_samples_bytes.append(child_ps.memory_info().rss)

        if proc.stdin:
            proc.stdin.write("EXIT\n")
            proc.stdin.flush()
        proc.wait(timeout=5)

        if sys_avail_min_mib < MIN_SAFE_AVAIL_RAM_MIB:
            base_row["sys_avail_min_mib"] = round(sys_avail_min_mib, 2)
            base_row["error_message"] = (
                f"Available RAM dropped below threshold during run: {sys_avail_min_mib:.1f} MiB"
            )
            return base_row

        cpu_raw_mean = statistics.mean(cpu_samples)
        cpu_norm_mean = cpu_raw_mean / LOGICAL_CORES
        ram_initial_mib = ram_initial_bytes / MIB
        ram_mean_mib = statistics.mean(ram_samples_bytes) / MIB
        ram_peak_mib = max(ram_samples_bytes) / MIB
        ram_increase_mib = (max(ram_samples_bytes) - ram_initial_bytes) / MIB

        return {
            "workload_type": workload_label,
            "input_size": input_size,
            "input_unit": input_unit,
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
            "status": "success",
            "error_message": "",
            "timestamp": timestamp,
        }
    except Exception as exc:
        base_row["error_message"] = f"{type(exc).__name__}: {exc}"
        return base_row
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()


def main() -> None:
    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    print(f"Logical CPUs: {LOGICAL_CORES}")
    print(f"Initial Available System RAM: {psutil.virtual_memory().available / MIB:.2f} MiB")
    print(f"Output CSV: {OUTPUT_CSV}")

    # Warm-up subprocess (not recorded)
    _ = run_trial("mixed", "Warmup", 200, "matrix_dim", 0, repeats=1, matmul_repeats=2, blas_threads=4)
    time.sleep(1.0)

    plan = [
        ("cpu", "CPU Intensive", "iterations", [25_000_000, 50_000_000, 75_000_000, 100_000_000]),
        ("memory", "Memory Intensive", "elements", [8_000_000, 16_000_000, 24_000_000, 32_000_000]),
        ("mixed", "Mixed Workload", "matrix_dim", [400, 600, 800, 1000]),
    ]

    total_success = 0
    total_failed = 0

    with OUTPUT_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        f.flush()

        for key, label, unit, sizes in plan:
            for size in sizes:
                for rep in range(1, 11):
                    for attempt in range(1, MAX_RETRIES_PER_TRIAL + 2):
                        row = run_trial(
                            key,
                            label,
                            size,
                            unit,
                            rep,
                            repeats=20,
                            matmul_repeats=200,
                            blas_threads=4,
                        )
                        writer.writerow(row)
                        f.flush()

                        if row["status"] == "success":
                            total_success += 1
                            print(
                                f"[{total_success:03d}/120] {label} | size={size} | rep={rep} | "
                                f"dur={row['duration_sec']:.3f}s | samples={row['sample_count']} | "
                                f"cpu_raw={row['cpu_percent_raw']:.1f}% | ram_inc={row['ram_increase_mib']:.2f} MiB | "
                                f"sys_min={row['sys_avail_min_mib']:.0f} MiB"
                            )
                            time.sleep(PAUSE_BETWEEN_RUNS_SEC)
                            break
                        else:
                            total_failed += 1
                            print(
                                f"[FAILED attempt {attempt}] {label} | size={size} | rep={rep} | "
                                f"reason={row['error_message']}"
                            )
                            time.sleep(PAUSE_BETWEEN_RUNS_SEC * 2)

    print(f"\nCollection finished: {total_success} success, {total_failed} failed.")
    print(f"Saved raw dataset to: {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
