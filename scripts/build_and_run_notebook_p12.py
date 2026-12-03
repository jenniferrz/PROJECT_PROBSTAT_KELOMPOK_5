"""Build and execute Stage 1 (Pertemuan 12) Jupyter Notebook for INF12107 Kelompok 5.

Generates 02_NOTEBOOK/analisis_probstat.ipynb, runs every code cell in order
from 02_NOTEBOOK/ working directory, captures real stdout outputs into the
notebook JSON, and produces 01_DATASET/dataset_cleaned.csv and
docs/statistik_deskriptif_pertemuan12.csv.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
NOTEBOOK_DIR = ROOT_DIR / "02_NOTEBOOK"
NOTEBOOK_PATH = NOTEBOOK_DIR / "analisis_probstat.ipynb"


def md_cell(source: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in source.splitlines()],
    }


def code_cell(source: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in source.splitlines()],
    }


CELLS = [
    md_cell(
        """# Project Probabilitas dan Statistika (INF12107) — Kelompok 5
## Tahap 1 (Pertemuan 12): Pengumpulan Data, Pembersihan Data, dan Statistik Deskriptif

**Judul Penelitian:**  
Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python

**Subtema:** Computer System Performance

### Latar Belakang Singkat
Perbedaan jenis beban komputasi (*CPU Intensive*, *Memory Intensive*, dan *Mixed Workload*) dapat menghasilkan karakteristik penggunaan sumber daya CPU dan RAM serta waktu pemrosesan yang berbeda. Penelitian ini mengumpulkan data empiris secara langsung menggunakan Python pada perangkat lokal dengan isolasi *subprocess* untuk selanjutnya dianalisis menggunakan pendekatan probabilitas dan statistika.

### Rumusan Masalah
1. Bagaimana karakteristik penggunaan CPU pada berbagai jenis beban komputasi?
2. Bagaimana karakteristik penggunaan RAM pada berbagai jenis beban komputasi?
3. Bagaimana karakteristik waktu pemrosesan pada berbagai jenis beban komputasi?
4. Bagaimana hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan pada berbagai jenis beban komputasi?

### Tujuan Penelitian
1. Mengetahui karakteristik penggunaan CPU pada berbagai jenis beban komputasi.
2. Mengetahui karakteristik penggunaan RAM pada berbagai jenis beban komputasi.
3. Mengetahui karakteristik waktu pemrosesan pada berbagai jenis beban komputasi.
4. Menganalisis hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan pada berbagai jenis beban komputasi."""
    ),
    code_cell(
        """from pathlib import Path
import numpy as np
import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 140)
pd.set_option("display.float_format", lambda x: f"{x:.4f}")

DATA_DIR = Path("..") / "01_DATASET"
DOCS_DIR = Path("..") / "docs"
RAW_PATH = DATA_DIR / "dataset_original.csv"
CLEAN_PATH = DATA_DIR / "dataset_cleaned.csv"
STATS_PATH = DOCS_DIR / "statistik_deskriptif_pertemuan12.csv"

print("NumPy :", np.__version__)
print("Pandas:", pd.__version__)
print("Raw dataset path:", RAW_PATH.resolve())"""
    ),
    md_cell(
        """## 1. Pembacaan dan Pemeriksaan Dataset Asli (`dataset_original.csv`)
Dataset mentah dibaca langsung dari `01_DATASET/dataset_original.csv` tanpa mengubah file aslinya."""
    ),
    code_cell(
        """df_raw = pd.read_csv(RAW_PATH)
print(f"Dimensi dataset asli: {df_raw.shape[0]} baris x {df_raw.shape[1]} kolom")
print("\\nTipe data kolom:")
print(df_raw.dtypes)
print("\\n5 baris pertama:")
print(df_raw.head())"""
    ),
    md_cell(
        """## 2. Pemeriksaan Kualitas Data dan *Data Cleaning*
Pemeriksaan meliputi:
1. Status keberhasilan percobaan (`status`).
2. Nilai kosong (*missing values*) pada kolom pengukuran.
3. Duplikasi baris penuh maupun duplikasi kombinasi `(workload_type, input_size, repetition)`.
4. Konsistensi logika pengukuran (`duration_sec > 0`, `sample_count > 0`, `cpu_percent_raw > 0`, `ram_peak_mib >= ram_initial_mib`).
5. Kelengkapan 10 ulangan valid pada setiap kombinasi `(workload_type, input_size)`."""
    ),
    code_cell(
        """print("Distribusi status percobaan:")
print(df_raw["status"].value_counts(dropna=False))

metric_cols = [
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
]

print("\\nJumlah missing values per kolom (kecuali error_message):")
print(df_raw.drop(columns=["error_message"]).isna().sum())

dup_full = df_raw.duplicated().sum()
dup_key = df_raw.duplicated(subset=["workload_type", "input_size", "repetition"]).sum()
print(f"\\nDuplikasi baris penuh: {dup_full}")
print(f"Duplikasi kunci (workload_type, input_size, repetition): {dup_key}")"""
    ),
    code_cell(
        """# Filter percobaan valid dan dokumentasikan baris yang dikeluarkan (jika ada)
invalid_mask = (
    (df_raw["status"] != "success")
    | df_raw[metric_cols].isna().any(axis=1)
    | (df_raw["duration_sec"] <= 0)
    | (df_raw["sample_count"] <= 0)
    | (df_raw["cpu_percent_raw"] <= 0)
    | (df_raw["ram_peak_mib"] < df_raw["ram_initial_mib"])
)

df_removed = df_raw.loc[invalid_mask].copy()
df_clean = df_raw.loc[~invalid_mask].copy()

# Jika ada duplikasi kunci valid, pertahankan pengamatan valid pertama
df_clean = df_clean.drop_duplicates(subset=["workload_type", "input_size", "repetition"], keep="first").reset_index(drop=True)

print(f"Jumlah baris dikeluarkan : {len(df_removed)}")
print(f"Jumlah baris dataset bersih: {len(df_clean)}")
if len(df_removed) > 0:
    print("Rincian baris dikeluarkan:")
    print(df_removed[["workload_type", "input_size", "repetition", "status", "error_message"]])

print("\\nJumlah ulangan valid per kombinasi (workload_type, input_size):")
combo_counts = df_clean.groupby(["workload_type", "input_size"], sort=False)["repetition"].count()
print(combo_counts)
assert (combo_counts == 10).all(), "Setiap kombinasi harus memiliki tepat 10 ulangan valid!"
assert len(df_clean) == 120, "Total dataset bersih harus 120 observasi!"

df_clean.to_csv(CLEAN_PATH, index=False)
print(f"\\nDataset bersih berhasil disimpan ke: {CLEAN_PATH}")"""
    ),
    md_cell(
        """## 3. Statistik Deskriptif (Ruang Lingkup Pertemuan 12)
Statistik deskriptif dihitung menggunakan NumPy dan Pandas (`ddof=1` untuk varians dan standar deviasi sampel), baik secara keseluruhan maupun dikelompokkan berdasarkan `workload_type` dan `input_size`."""
    ),
    code_cell(
        """def summarize_series(s: pd.Series) -> pd.Series:
    arr = s.to_numpy(dtype=float)
    q1, q2, q3 = np.percentile(arr, [25, 50, 75])
    return pd.Series({
        "n": int(arr.size),
        "mean": float(np.mean(arr)),
        "median": float(q2),
        "var": float(np.var(arr, ddof=1)),
        "std": float(np.std(arr, ddof=1)),
        "min": float(np.min(arr)),
        "q1": float(q1),
        "q3": float(q3),
        "max": float(np.max(arr)),
        "range": float(np.max(arr) - np.min(arr)),
    })

target_vars = ["cpu_percent_raw", "cpu_percent_norm", "ram_increase_mib", "ram_peak_mib", "duration_sec", "sample_count"]
overall_stats = pd.DataFrame({col: summarize_series(df_clean[col]) for col in target_vars}).T
print("=== STATISTIK DESKRIPTIF KESELURUHAN (N = 120) ===")
print(overall_stats)"""
    ),
    code_cell(
        """# Statistik deskriptif per jenis workload
workload_stats_list = []
for w_name, grp in df_clean.groupby("workload_type", sort=False):
    for var in ["cpu_percent_raw", "cpu_percent_norm", "ram_increase_mib", "duration_sec"]:
        st = summarize_series(grp[var])
        st["workload_type"] = w_name
        st["variable"] = var
        workload_stats_list.append(st)

df_workload_stats = pd.DataFrame(workload_stats_list)[
    ["workload_type", "variable", "n", "mean", "median", "std", "var", "min", "q1", "q3", "max", "range"]
]
print("=== STATISTIK DESKRIPTIF PER JENIS WORKLOAD ===")
print(df_workload_stats.to_string(index=False))"""
    ),
    code_cell(
        """# Statistik deskriptif terperinci per kombinasi (workload_type, input_size)
combo_stats_list = []
for (w_name, inp_size), grp in df_clean.groupby(["workload_type", "input_size"], sort=False):
    for var in ["cpu_percent_raw", "cpu_percent_norm", "ram_increase_mib", "duration_sec"]:
        st = summarize_series(grp[var])
        st["workload_type"] = w_name
        st["input_size"] = inp_size
        st["variable"] = var
        combo_stats_list.append(st)

df_combo_stats = pd.DataFrame(combo_stats_list)[
    ["workload_type", "input_size", "variable", "n", "mean", "median", "std", "var", "min", "q1", "q3", "max", "range"]
]
df_combo_stats.to_csv(STATS_PATH, index=False)
print("=== STATISTIK DESKRIPTIF PER KOMBINASI WORKLOAD & UKURAN INPUT ===")
print(df_combo_stats.to_string(index=False))
print(f"\\nTabel statistik deskriptif disimpan ke: {STATS_PATH}")"""
    ),
]


def main() -> None:
    NOTEBOOK_DIR.mkdir(parents=True, exist_ok=True)
    orig_cwd = os.getcwd()
    os.chdir(NOTEBOOK_DIR)

    ns: dict = {}
    exec_count = 1
    try:
        for cell in CELLS:
            if cell["cell_type"] != "code":
                continue
            src = "".join(cell["source"])
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                exec(compile(src, "<notebook_cell>", "exec"), ns)
            out_text = buf.getvalue()
            cell["execution_count"] = exec_count
            exec_count += 1
            if out_text:
                cell["outputs"] = [
                    {
                        "name": "stdout",
                        "output_type": "stream",
                        "text": [line + "\n" for line in out_text.splitlines()],
                    }
                ]
    finally:
        os.chdir(orig_cwd)

    nb = {
        "cells": CELLS,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": "3.12.10",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }

    with NOTEBOOK_PATH.open("w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)

    print(f"Notebook executed and saved to: {NOTEBOOK_PATH}")


if __name__ == "__main__":
    main()
