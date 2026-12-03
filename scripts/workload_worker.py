"""Isolated worker process that executes a single workload trial.

Handshake via stdin/stdout ensures subprocess startup and module import time
are completely excluded from both workload timing and parent psutil monitoring.
"""

from __future__ import annotations

import argparse
import gc
import sys
import time

import numpy as np
from threadpoolctl import threadpool_limits


def workload_cpu_intensive(iterations: int) -> float:
    """Pure Python arithmetic loop stressing a single CPU thread."""
    acc = 0.0
    for i in range(1, iterations + 1):
        acc += (i % 97) * 0.125 - (i % 31) * 0.0625
    return acc


def workload_memory_intensive(num_elements: int, repeats: int = 12) -> float:
    """Allocate and repeatedly transform a NumPy float64 array to force real RSS usage."""
    arr = np.arange(num_elements, dtype=np.float64)
    total = 0.0
    for _ in range(repeats):
        arr *= 1.00001
        arr += 0.25
        total += float(arr.sum())
    del arr
    return total


def workload_mixed(matrix_dim: int, blas_threads: int = 4, matmul_repeats: int = 80) -> float:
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workload", required=True, choices=["cpu", "memory", "mixed"])
    parser.add_argument("--size", required=True, type=int)
    parser.add_argument("--repeats", type=int, default=12)
    parser.add_argument("--matmul-repeats", type=int, default=80)
    parser.add_argument("--blas-threads", type=int, default=4)
    args = parser.parse_args()

    gc.collect()
    # Signal parent that imports & setup are done and workload is about to start
    print("READY", flush=True)

    t_start = time.perf_counter()
    if args.workload == "cpu":
        _ = workload_cpu_intensive(args.size)
    elif args.workload == "memory":
        _ = workload_memory_intensive(args.size, repeats=args.repeats)
    elif args.workload == "mixed":
        _ = workload_mixed(
            args.size, blas_threads=args.blas_threads, matmul_repeats=args.matmul_repeats
        )
    t_end = time.perf_counter()

    duration_sec = t_end - t_start
    print(f"DONE {duration_sec:.6f}", flush=True)

    # Wait for parent to finish final psutil read before exiting
    _ = sys.stdin.readline()


if __name__ == "__main__":
    main()
