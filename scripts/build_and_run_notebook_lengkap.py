"""Build and execute the unified complete Jupyter Notebook (Pertemuan 12-15)
for INF12107 Kelompok 5: 02_NOTEBOOK/analisis_probstat.ipynb.

Runs every code cell sequentially from the 02_NOTEBOOK/ working directory,
captures stdout and matplotlib PNG figures into the notebook JSON, and
verifies consistency across all stages (P12 -> P13 -> P14 -> P15).
"""

from __future__ import annotations

import base64
import contextlib
import io
import json
import os
import platform
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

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
    # =========================================================================
    # HEADER & PENDAHULUAN
    # =========================================================================
    md_cell(
        r"""# Project Probabilitas dan Statistika (INF12107) — Kelompok 5
## Notebook Analisis Lengkap (Pertemuan 12–15)

**Judul Penelitian:**  
Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python

**Subtema:** Computer System Performance  
**Sumber Dataset:** `../01_DATASET/dataset_original.csv` dan `../01_DATASET/dataset_cleaned.csv` ($N = 120$ observasi empiris hasil pengukuran langsung dengan isolasi *subprocess*).

### Latar Belakang Singkat
Perbedaan jenis beban komputasi (*CPU Intensive*, *Memory Intensive*, dan *Mixed Workload*) dapat menghasilkan pola konsumsi sumber daya CPU dan RAM serta waktu pemrosesan yang berbeda-beda. Menggabungkan seluruh tipe beban dalam satu analisis tanpa memperhatikan kelompok beban kerja berisiko mengaburkan pola hubungan aktual (*Simpson's paradox*). Penelitian ini mengumpulkan data empiris secara langsung menggunakan Python pada perangkat lokal dengan isolasi *subprocess* dan pengendalian *thread* BLAS (`threadpoolctl`), lalu menganalisisnya secara bertahap sesuai kurikulum INF12107 (Pertemuan 12–15).

### Rumusan Masalah
1. Bagaimana karakteristik penggunaan CPU pada berbagai jenis beban komputasi?
2. Bagaimana karakteristik penggunaan RAM pada berbagai jenis beban komputasi?
3. Bagaimana karakteristik waktu pemrosesan pada berbagai jenis beban komputasi?
4. Bagaimana hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan pada berbagai jenis beban komputasi?

### Tujuan Penelitian
1. Mengetahui karakteristik penggunaan CPU pada berbagai jenis beban komputasi.
2. Mengetahui karakteristik penggunaan RAM pada berbagai jenis beban komputasi.
3. Mengetahui karakteristik waktu pemrosesan pada berbagai jenis beban komputasi.
4. Menganalisis hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan pada berbagai jenis beban komputasi melalui korelasi Pearson dan regresi linear sederhana."""
    ),
    code_cell(
        """from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 160)
pd.set_option("display.float_format", lambda x: f"{x:.4f}")

plt.rcParams.update({
    "figure.dpi": 130,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

DATA_DIR = Path("..") / "01_DATASET"
DOCS_DIR = Path("..") / "docs"
FIG_DIR_P13 = DOCS_DIR / "figures_p13"
FIG_DIR_P14 = DOCS_DIR / "figures_p14"
FIG_DIR_P15 = DOCS_DIR / "figures_p15"
for d in (DOCS_DIR, FIG_DIR_P13, FIG_DIR_P14, FIG_DIR_P15):
    d.mkdir(parents=True, exist_ok=True)

RAW_PATH = DATA_DIR / "dataset_original.csv"
CLEAN_PATH = DATA_DIR / "dataset_cleaned.csv"
STATS_PATH = DOCS_DIR / "statistik_deskriptif_pertemuan12.csv"

WORKLOAD_ORDER = ["CPU Intensive", "Memory Intensive", "Mixed Workload"]
WORKLOAD_COLORS = {
    "CPU Intensive": "#1f77b4",
    "Memory Intensive": "#ff7f0e",
    "Mixed Workload": "#2ca02c",
}
INPUT_UNITS = {
    "CPU Intensive": "Iterasi",
    "Memory Intensive": "Elemen (float64)",
    "Mixed Workload": "Dimensi Matriks (N x N)",
}

print("NumPy     :", np.__version__)
print("Pandas    :", pd.__version__)
print("Matplotlib:", plt.matplotlib.__version__)
print("Raw dataset path:", RAW_PATH.as_posix())"""
    ),

    # =========================================================================
    # BAGIAN I (PERTEMUAN 12)
    # =========================================================================
    md_cell(
        r"""---
# Bagian I (Pertemuan 12): Pembacaan Data, *Data Cleaning*, dan Statistika Deskriptif

## 1.1 Pembacaan dan Pemeriksaan Dataset Asli (`dataset_original.csv`)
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
        r"""## 1.2 Pemeriksaan Kualitas Data dan *Data Cleaning*
Pemeriksaan meliputi:
1. Status keberhasilan percobaan (`status`).
2. Nilai kosong (*missing values*) pada kolom pengukuran.
3. Duplikasi baris penuh maupun duplikasi kunci `(workload_type, input_size, repetition)`.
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
print(f"Duplikasi kunci (workload_type, input_size, repetition): {dup_key}")

# Filter percobaan valid dan dokumentasikan baris yang dikeluarkan (jika ada)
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
df_clean = df_clean.drop_duplicates(subset=["workload_type", "input_size", "repetition"], keep="first").reset_index(drop=True)

print(f"\\nJumlah baris dikeluarkan : {len(df_removed)}")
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
print(f"\\nDataset bersih berhasil diverifikasi dan disimpan ke: {CLEAN_PATH}")"""
    ),
    md_cell(
        r"""## 1.3 Statistika Deskriptif
Statistika deskriptif dihitung menggunakan NumPy dan Pandas (`ddof=1` untuk varians dan standar deviasi sampel), baik secara keseluruhan ($N = 120$), per jenis *workload* ($n = 40$), maupun per kombinasi `(workload_type, input_size)` ($n = 10$).

**Catatan tentang Modus:** Karena seluruh metrik kinerja utama (`cpu_percent_raw`, `cpu_percent_norm`, `ram_increase_mib`, `duration_sec`) bersifat kontinu dan hampir seluruh nilainya unik per pengukuran, modus pada umumnya tidak informatif untuk data kontinu—**kecuali** pada `ram_increase_mib` kelompok *CPU Intensive* yang bernilai konstan (`modus = 0,0078 MiB`, muncul 40/40 kali), serta variabel kategorik `workload_type` (seimbang 40 observasi per kelompok)."""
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
print(overall_stats)

# Pemeriksaan modus untuk kasus khusus konstan/kategorik
print("\\nModus variabel kategorik workload_type:", df_clean["workload_type"].mode().tolist())
cpu_ram_mode = df_clean.loc[df_clean["workload_type"] == "CPU Intensive", "ram_increase_mib"].mode().tolist()
print("Modus ram_increase_mib pada CPU Intensive:", cpu_ram_mode, "(konstan 40/40 observasi)")"""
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
print(df_workload_stats.to_string(index=False))

# Statistik deskriptif terperinci per kombinasi (workload_type, input_size)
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
print("\\n=== STATISTIK DESKRIPTIF PER KOMBINASI WORKLOAD & UKURAN INPUT ===")
print(df_combo_stats.to_string(index=False))
print(f"\\nTabel statistik deskriptif disimpan ke: {STATS_PATH}")"""
    ),

    # =========================================================================
    # BAGIAN II (PERTEMUAN 13)
    # =========================================================================
    md_cell(
        r"""---
# Bagian II (Pertemuan 13): Eksplorasi dan Visualisasi Data (EDA)

## 2.1 Eksplorasi Distribusi per Jenis Workload
Distribusi `cpu_percent_norm`, `ram_increase_mib`, dan `duration_sec` divisualisasikan menggunakan histogram terpisah untuk setiap workload agar karakteristik tiap kelompok tidak tercampur."""
    ),
    code_cell(
        """df = df_clean.copy()

# 1. Histogram cpu_percent_norm per workload
fig, axes = plt.subplots(1, 3, figsize=(14, 4.2), sharey=True)
for ax, w in zip(axes, WORKLOAD_ORDER):
    vals = df.loc[df["workload_type"] == w, "cpu_percent_norm"]
    ax.hist(vals, bins=10, color=WORKLOAD_COLORS[w], edgecolor="black", alpha=0.82)
    ax.axvline(vals.mean(), color="red", linestyle="--", linewidth=1.4, label=f"Mean: {vals.mean():.2f}%")
    ax.axvline(vals.median(), color="black", linestyle=":", linewidth=1.4, label=f"Median: {vals.median():.2f}%")
    ax.set_title(f"{w}\\n(n = {len(vals)})", fontsize=11, fontweight="bold")
    ax.set_xlabel("Penggunaan CPU Ternormalisasi (%)")
    ax.legend(fontsize=8.5)
axes[0].set_ylabel("Frekuensi (Jumlah Percobaan)")
fig.suptitle("Distribusi Penggunaan CPU Ternormalisasi (cpu_percent_norm) per Jenis Workload", fontsize=12.5, fontweight="bold", y=1.03)
fig.tight_layout()
fig.savefig(FIG_DIR_P13 / "fig1_distribusi_cpu_norm.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        r"""**Interpretasi Histogram `cpu_percent_norm`:**
- **CPU Intensive** dan **Memory Intensive** terkonsentrasi sempit di sekitar `4,62%–5,23%` kapasitas CPU total (setara ~1 *logical core* penuh pada sistem 20 *logical processors*).
- **Mixed Workload** berada pada rentang yang jauh lebih tinggi dan lebih menyebar (`13,51%–18,44%`), mencerminkan pemanfaatan 4 *thread* BLAS melalui `threadpoolctl(limits=4)` dengan variasi beban antar ukuran matriks."""
    ),
    code_cell(
        """# 2. Histogram ram_increase_mib per workload
fig, axes = plt.subplots(1, 3, figsize=(14, 4.2), sharey=True)
for ax, w in zip(axes, WORKLOAD_ORDER):
    vals = df.loc[df["workload_type"] == w, "ram_increase_mib"]
    if vals.nunique() == 1:
        v0 = float(vals.iloc[0])
        ax.hist(vals, bins=[v0 - 0.05, v0 + 0.05], color=WORKLOAD_COLORS[w], edgecolor="black", alpha=0.82)
        ax.set_xlim(v0 - 0.5, v0 + 0.5)
        ax.axvline(v0, color="red", linestyle="--", linewidth=1.4, label=f"Konstan: {v0:.4f} MiB")
    else:
        ax.hist(vals, bins=10, color=WORKLOAD_COLORS[w], edgecolor="black", alpha=0.82)
        ax.axvline(vals.mean(), color="red", linestyle="--", linewidth=1.4, label=f"Mean: {vals.mean():.2f} MiB")
        ax.axvline(vals.median(), color="black", linestyle=":", linewidth=1.4, label=f"Median: {vals.median():.2f} MiB")
    ax.set_title(f"{w}\\n(n = {len(vals)})", fontsize=11, fontweight="bold")
    ax.set_xlabel("Peningkatan Penggunaan RAM (MiB)")
    ax.legend(fontsize=8.5)
axes[0].set_ylabel("Frekuensi (Jumlah Percobaan)")
fig.suptitle("Distribusi Peningkatan Penggunaan RAM (ram_increase_mib) per Jenis Workload", fontsize=12.5, fontweight="bold", y=1.03)
fig.tight_layout()
fig.savefig(FIG_DIR_P13 / "fig2_distribusi_ram_increase.png", dpi=180, bbox_inches="tight")
plt.show()

# 3. Histogram duration_sec per workload
fig, axes = plt.subplots(1, 3, figsize=(14, 4.2), sharey=True)
for ax, w in zip(axes, WORKLOAD_ORDER):
    vals = df.loc[df["workload_type"] == w, "duration_sec"]
    ax.hist(vals, bins=10, color=WORKLOAD_COLORS[w], edgecolor="black", alpha=0.82)
    ax.axvline(vals.mean(), color="red", linestyle="--", linewidth=1.4, label=f"Mean: {vals.mean():.2f} s")
    ax.axvline(vals.median(), color="black", linestyle=":", linewidth=1.4, label=f"Median: {vals.median():.2f} s")
    ax.set_title(f"{w}\\n(n = {len(vals)})", fontsize=11, fontweight="bold")
    ax.set_xlabel("Waktu Pemrosesan (detik)")
    ax.legend(fontsize=8.5)
axes[0].set_ylabel("Frekuensi (Jumlah Percobaan)")
fig.suptitle("Distribusi Waktu Pemrosesan (duration_sec) per Jenis Workload", fontsize=12.5, fontweight="bold", y=1.03)
fig.tight_layout()
fig.savefig(FIG_DIR_P13 / "fig3_distribusi_duration.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        r"""**Interpretasi Histogram `ram_increase_mib` & `duration_sec`:**
- **CPU Intensive:** `ram_increase_mib` **konstan** di `0,0078 MiB` (`std = 0`), sedangkan `duration_sec` memiliki rentang terpanjang (`2,81–17,01` detik) dengan ekor kanan (*right-skewed*) akibat ulangan `100 juta` iterasi yang berdurasi lebih lama.
- **Memory Intensive:** `ram_increase_mib` terbagi menjadi 4 klaster (`~60,8`, `~121,8`, `~182,9`, dan `~244,0 MiB`), dan `duration_sec` paling singkat (`0,53–2,47` detik).
- **Mixed Workload:** `ram_increase_mib` terkelompok pada 4 ukuran matriks (`~11,3`, `~17,9`, `~28,7`, dan `~38,3 MiB`), sementara `duration_sec` terkonsentrasi di bawah `2,5` detik untuk matriks `400–800` dan melompat ke `3,91–5,87` detik pada matriks `1000×1000`."""
    ),
    md_cell(
        r"""## 2.2 Identifikasi Outlier (*Boxplot* & Metode IQR per Workload)
Pemeriksaan kemungkinan *outlier* dilakukan pada `cpu_percent_norm`, `ram_increase_mib`, dan `duration_sec` secara terpisah per jenis workload menggunakan batas $Q_1 - 1{,}5 \cdot \text{IQR}$ dan $Q_3 + 1{,}5 \cdot \text{IQR}$."""
    ),
    code_cell(
        """# Boxplot per workload untuk 3 variabel utama
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
box_vars = [
    ("cpu_percent_norm", "Penggunaan CPU Ternormalisasi (%)"),
    ("ram_increase_mib", "Peningkatan Penggunaan RAM (MiB)"),
    ("duration_sec", "Waktu Pemrosesan (detik)"),
]

for ax, (col, ylabel) in zip(axes, box_vars):
    data_groups = [df.loc[df["workload_type"] == w, col].values for w in WORKLOAD_ORDER]
    bp = ax.boxplot(
        data_groups,
        tick_labels=["CPU\\nIntensive", "Memory\\nIntensive", "Mixed\\nWorkload"],
        patch_artist=True,
        medianprops={"color": "black", "linewidth": 1.6},
    )
    for patch, w in zip(bp["boxes"], WORKLOAD_ORDER):
        patch.set_facecolor(WORKLOAD_COLORS[w])
        patch.set_alpha(0.75)
    ax.set_title(ylabel, fontsize=11, fontweight="bold")
    ax.set_ylabel(ylabel)

fig.suptitle("Boxplot Penyebaran dan Kemungkinan Outlier per Jenis Workload", fontsize=12.5, fontweight="bold", y=1.03)
fig.tight_layout()
fig.savefig(FIG_DIR_P13 / "fig4_boxplot_outlier.png", dpi=180, bbox_inches="tight")
plt.show()

# Perhitungan tabel IQR dan identifikasi observasi outlier per workload
iqr_rows = []
outlier_rows = []

for w in WORKLOAD_ORDER:
    sub = df.loc[df["workload_type"] == w]
    for col, _ in box_vars:
        vals = sub[col].to_numpy(dtype=float)
        q1, q3 = np.percentile(vals, [25, 75])
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        mask = (sub[col] < lower) | (sub[col] > upper)
        note = "Variasi nol (konstan)" if iqr == 0 else "Bervariasi"

        iqr_rows.append({
            "workload_type": w,
            "variable": col,
            "n": len(sub),
            "q1": round(float(q1), 4),
            "q3": round(float(q3), 4),
            "iqr": round(float(iqr), 4),
            "lower_bound": round(float(lower), 4),
            "upper_bound": round(float(upper), 4),
            "outlier_count": int(mask.sum()),
            "note": note,
        })

        for _, r in sub.loc[mask].iterrows():
            side = "Bawah (< lower_bound)" if r[col] < lower else "Atas (> upper_bound)"
            outlier_rows.append({
                "workload_type": w,
                "input_size": int(r["input_size"]),
                "repetition": int(r["repetition"]),
                "variable": col,
                "value": round(float(r[col]), 6),
                "lower_bound": round(float(lower), 4),
                "upper_bound": round(float(upper), 4),
                "direction": side,
            })

df_iqr = pd.DataFrame(iqr_rows)
df_outliers = pd.DataFrame(outlier_rows)

df_iqr.to_csv(DOCS_DIR / "outlier_iqr_summary_p13.csv", index=False)
df_outliers.to_csv(DOCS_DIR / "outlier_observations_p13.csv", index=False)

print("=== RINGKASAN BATAS IQR PER WORKLOAD ===")
print(df_iqr.to_string(index=False))
print(f"\\nTotal kemungkinan outlier terdeteksi: {len(df_outliers)}")
print("\\n=== DAFTAR OBSERVASI TERIDENTIFIKASI OUTLIER ===")
print(df_outliers.to_string(index=False))"""
    ),
    md_cell(
        r"""**Interpretasi Identifikasi Outlier:**
- Pada `CPU Intensive` untuk variabel `ram_increase_mib`, $Q_1 = Q_3 = 0{,}0078\text{ MiB}$ sehingga $\text{IQR} = 0$.
- Sebanyak **7 observasi** berada di luar batas $1{,}5 \cdot \text{IQR}$ pada `cpu_percent_norm` (5 titik) dan `duration_sec` (2 titik: `17,0142s` pada *CPU Intensive 100M* dan `5,8668s` pada *Mixed Workload 1000×1000*). Seluruhnya berasal dari percobaan berstatus `success` akibat fluktuasi penjadwalan OS/CPU yang sah sehingga **tetap dipertahankan** ($N = 120$)."""
    ),
    md_cell(
        r"""## 2.3 Visualisasi Hubungan Antarvariabel (*Scatter Plot*)
1. `cpu_percent_norm` vs `duration_sec` per workload.
2. `ram_increase_mib` vs `duration_sec` per workload.
3. `input_size` vs `duration_sec` secara terpisah untuk masing-masing workload karena satuan ukuran input berbeda."""
    ),
    code_cell(
        """# 1. Scatter plot cpu_percent_norm vs duration_sec
fig, ax = plt.subplots(figsize=(8.2, 5.0))
for w in WORKLOAD_ORDER:
    sub = df.loc[df["workload_type"] == w]
    ax.scatter(
        sub["cpu_percent_norm"],
        sub["duration_sec"],
        label=w,
        color=WORKLOAD_COLORS[w],
        alpha=0.78,
        edgecolors="black",
        linewidths=0.4,
        s=52,
    )
ax.set_title("Hubungan Penggunaan CPU Ternormalisasi terhadap Waktu Pemrosesan", fontsize=12, fontweight="bold")
ax.set_xlabel("Penggunaan CPU Ternormalisasi (cpu_percent_norm, %)")
ax.set_ylabel("Waktu Pemrosesan (duration_sec, detik)")
ax.legend(title="Jenis Workload")
fig.tight_layout()
fig.savefig(FIG_DIR_P13 / "fig5_scatter_cpu_vs_duration.png", dpi=180, bbox_inches="tight")
plt.show()

# 2. Scatter plot ram_increase_mib vs duration_sec
fig, ax = plt.subplots(figsize=(8.2, 5.0))
for w in WORKLOAD_ORDER:
    sub = df.loc[df["workload_type"] == w]
    ax.scatter(
        sub["ram_increase_mib"],
        sub["duration_sec"],
        label=w,
        color=WORKLOAD_COLORS[w],
        alpha=0.78,
        edgecolors="black",
        linewidths=0.4,
        s=52,
    )
ax.set_title("Hubungan Peningkatan Penggunaan RAM terhadap Waktu Pemrosesan", fontsize=12, fontweight="bold")
ax.set_xlabel("Peningkatan Penggunaan RAM (ram_increase_mib, MiB)")
ax.set_ylabel("Waktu Pemrosesan (duration_sec, detik)")
ax.legend(title="Jenis Workload")
fig.tight_layout()
fig.savefig(FIG_DIR_P13 / "fig6_scatter_ram_vs_duration.png", dpi=180, bbox_inches="tight")
plt.show()

# 3. Scatter plot input_size vs duration_sec terpisah per workload
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
for ax, w in zip(axes, WORKLOAD_ORDER):
    sub = df.loc[df["workload_type"] == w]
    ax.scatter(
        sub["input_size"],
        sub["duration_sec"],
        color=WORKLOAD_COLORS[w],
        alpha=0.8,
        edgecolors="black",
        linewidths=0.4,
        s=52,
    )
    means = sub.groupby("input_size")["duration_sec"].mean()
    ax.plot(means.index, means.values, color="black", linestyle="--", linewidth=1.3, marker="o", markersize=4, label="Rata-rata per ukuran")
    ax.set_title(f"{w}", fontsize=11, fontweight="bold")
    ax.set_xlabel(f"Ukuran Input ({INPUT_UNITS[w]})")
    ax.set_ylabel("Waktu Pemrosesan (detik)")
    ax.legend(fontsize=8.5)

fig.suptitle("Hubungan Ukuran Input terhadap Waktu Pemrosesan (Terpisah per Workload)", fontsize=12.5, fontweight="bold", y=1.03)
fig.tight_layout()
fig.savefig(FIG_DIR_P13 / "fig7_input_vs_duration_per_workload.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        r"""**Interpretasi Scatter Plot:**
- Pada sumbu CPU, *CPU Intensive* dan *Memory Intensive* membentuk klaster *single-thread* (`~4,6%–5,2%`), sedangkan *Mixed Workload* terpisah pada `~13,5%–18,4%` (*4-thread BLAS*).
- Pada sumbu RAM, *CPU Intensive* membentuk garis vertikal konstan pada `0,0078 MiB`, sedangkan *Memory Intensive* dan *Mixed Workload* menunjukkan kecenderungan peningkatan durasi seiring peningkatan RAM.
- Pada hubungan ukuran input vs durasi, *CPU Intensive* dan *Memory Intensive* meningkat hampir proporsional, sedangkan *Mixed Workload* meningkat lebih curam pada dimensi matriks terbesar (`800` ke `1000`)."""
    ),

    # =========================================================================
    # BAGIAN III (PERTEMUAN 14)
    # =========================================================================
    md_cell(
        r"""---
# Bagian III (Pertemuan 14): Distribusi Probabilitas, Estimasi Parameter, Simulasi Monte Carlo, dan Pengujian Hipotesis ($\alpha = 0,05$)

## 3.1 Identifikasi Distribusi Probabilitas
Variabel `cpu_percent_norm`, `ram_increase_mib`, dan `duration_sec` bersifat **kontinu** (bukan data cacah diskrit maupun jumlah keberhasilan uji Bernoulli), sehingga distribusi diskrit **Poisson** dan **Binomial** secara teoretis tidak sesuai. Kandidat distribusi kontinu yang diuji adalah **Normal** (uji Shapiro–Wilk dan Q-Q Plot) dan **Eksponensial** (uji Kolmogorov–Smirnov dengan *parametric bootstrap* $B = 2.000$ iterasi serta koreksi Monte Carlo $(b + 1)/(B + 1)$). Variabel `ram_increase_mib` pada *CPU Intensive* bernilai konstan (`0,0078 MiB`, varians nol), sehingga tidak dimodelkan sebagai distribusi probabilitas."""
    ),
    code_cell(
        """dist_rows = []
for w in WORKLOAD_ORDER:
    sub = df.loc[df["workload_type"] == w]
    for col in ["cpu_percent_norm", "ram_increase_mib", "duration_sec"]:
        vals = sub[col].to_numpy(dtype=float)
        if np.std(vals, ddof=1) == 0:
            dist_rows.append({
                "workload_type": w,
                "variable": col,
                "n": len(vals),
                "skewness": np.nan,
                "shapiro_stat": np.nan,
                "shapiro_p": np.nan,
                "ks_expon_stat": np.nan,
                "ks_expon_p_boot": np.nan,
                "kesimpulan_distribusi": "Konstan (varians nol, tidak dimodelkan)",
            })
            continue

        skew = float(stats.skew(vals, bias=False))
        sw_stat, sw_p = stats.shapiro(vals)

        # Uji KS terhadap distribusi Eksponensial (MLE scale = mean) dengan parametric bootstrap 2.000 iterasi
        scale_exp = float(np.mean(vals))
        ks_exp_stat, _ = stats.kstest(vals, "expon", args=(0.0, scale_exp))
        rng_ks = np.random.default_rng(123)
        boot_stats = np.empty(2000, dtype=float)
        for b in range(2000):
            xb = rng_ks.exponential(scale=scale_exp, size=len(vals))
            boot_stats[b], _ = stats.kstest(xb, "expon", args=(0.0, float(np.mean(xb))))
        ks_exp_p_boot = float((np.sum(boot_stats >= ks_exp_stat) + 1) / (2000 + 1))

        if col == "ram_increase_mib":
            ket = "Multimodal (4 klaster ukuran input; tidak Normal/Eksponensial)"
        elif sw_p >= 0.05:
            ket = "Konsisten dengan Normal (Shapiro-Wilk p >= 0,05)"
        elif col == "duration_sec" and ks_exp_p_boot >= 0.05:
            ket = "Tidak Normal; secara global mendekati Eksponensial (bootstrap KS p >= 0,05)"
        else:
            ket = "Menyimpang dari Normal & Eksponensial (bootstrap KS p < 0,05)"

        dist_rows.append({
            "workload_type": w,
            "variable": col,
            "n": len(vals),
            "skewness": round(skew, 4),
            "shapiro_stat": round(float(sw_stat), 4),
            "shapiro_p": round(float(sw_p), 6),
            "ks_expon_stat": round(float(ks_exp_stat), 4),
            "ks_expon_p_boot": round(ks_exp_p_boot, 6),
            "kesimpulan_distribusi": ket,
        })

df_dist = pd.DataFrame(dist_rows)
df_dist.to_csv(DOCS_DIR / "uji_distribusi_p14.csv", index=False)
print("=== RINGKASAN UJI KESESUAIAN DISTRIBUSI PER WORKLOAD ===")
print(df_dist.to_string(index=False))

# Q-Q Plot Normal untuk cpu_percent_norm dan duration_sec per workload
fig, axes = plt.subplots(2, 3, figsize=(14, 8))
for j, w in enumerate(WORKLOAD_ORDER):
    sub = df.loc[df["workload_type"] == w]
    for i, (col, label) in enumerate([("cpu_percent_norm", "CPU Ternormalisasi (%)"), ("duration_sec", "Durasi (detik)")]):
        ax = axes[i, j]
        stats.probplot(sub[col].to_numpy(dtype=float), dist="norm", plot=ax)
        ax.get_lines()[0].set_markerfacecolor(WORKLOAD_COLORS[w])
        ax.get_lines()[0].set_markeredgecolor("black")
        ax.get_lines()[0].set_markersize(5)
        ax.get_lines()[1].set_color("red")
        ax.set_title(f"{w}\\n{label}", fontsize=10, fontweight="bold")

fig.suptitle("Q-Q Plot terhadap Distribusi Normal per Jenis Workload", fontsize=12.5, fontweight="bold", y=1.01)
fig.tight_layout()
fig.savefig(FIG_DIR_P14 / "fig8_qqplot_normal_p14.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        r"""## 3.2 Estimasi Parameter (MLE & CI 95%) dan Simulasi Monte Carlo ($N = 10.000$)
Estimasi parameter dilakukan menggunakan *Maximum Likelihood Estimation* (MLE) untuk distribusi Normal ($\hat{\mu}, \hat{\sigma}_{\text{MLE}}$) dan *Confidence Interval* 95% berbasis distribusi-$t$ untuk *mean*. Selanjutnya dilakukan simulasi Monte Carlo ($N_{\text{sim}} = 10.000$, `default_rng(42)`) untuk mengevaluasi peluang melampaui **persentil ke-90 empiris (P90)** dibandingkan dengan peluang teoretis `scipy.stats.norm.sf`.

*Catatan metodologis:* Untuk kelompok yang menyimpang dari Normal (seperti `CPU Intensive` pada `cpu_percent_norm` dan `duration_sec` `100M`, serta `Mixed Workload` pada `cpu_percent_norm` dan `duration_sec` `1000×1000`), model Normal tetap dihitung sebagai aproksimasi parametrik pembanding dengan mencatat keterbatasannya secara eksplisit."""
    ),
    code_cell(
        """est_rows = []

def add_normal_est(label_group: str, var_name: str, vals: np.ndarray, context: str) -> None:
    n = len(vals)
    mu_mle, sigma_mle = stats.norm.fit(vals)
    mean_s = float(np.mean(vals))
    std_s = float(np.std(vals, ddof=1))
    se = std_s / np.sqrt(n)
    ci_low, ci_high = stats.t.interval(0.95, df=n - 1, loc=mean_s, scale=se)
    est_rows.append({
        "kelompok_data": label_group,
        "variabel": var_name,
        "distribusi": "Normal",
        "n": n,
        "metode": "MLE & Sample t-CI",
        "param_1_mu": round(float(mu_mle), 4),
        "param_2_sigma_mle": round(float(sigma_mle), 4),
        "std_sampel": round(std_s, 4),
        "ci95_mean_bawah": round(float(ci_low), 4),
        "ci95_mean_atas": round(float(ci_high), 4),
        "konteks": context,
    })

for w in WORKLOAD_ORDER:
    vals_cpu = df.loc[df["workload_type"] == w, "cpu_percent_norm"].to_numpy(dtype=float)
    add_normal_est(w, "cpu_percent_norm", vals_cpu, "Karakteristik utilisasi CPU workload")

peak_specs = [
    ("CPU Intensive", 100_000_000, "CPU Intensive (100M iterasi)"),
    ("Memory Intensive", 32_000_000, "Memory Intensive (32M elemen)"),
    ("Mixed Workload", 1000, "Mixed Workload (1000x1000)"),
]
for w, sz, label in peak_specs:
    vals_dur = df.loc[(df["workload_type"] == w) & (df["input_size"] == sz), "duration_sec"].to_numpy(dtype=float)
    add_normal_est(label, "duration_sec", vals_dur, "Waktu pemrosesan pada beban input terbesar")

df_est = pd.DataFrame(est_rows)
df_est.to_csv(DOCS_DIR / "estimasi_parameter_p14.csv", index=False)
print("=== HASIL ESTIMASI PARAMETER ===")
print(df_est.to_string(index=False))

# Simulasi Monte Carlo
rng = np.random.default_rng(42)
N_SIM = 10_000
sim_rows = []
sim_store = {}

for w in WORKLOAD_ORDER:
    emp = df.loc[df["workload_type"] == w, "cpu_percent_norm"].to_numpy(dtype=float)
    mu = float(np.mean(emp))
    sigma = float(np.std(emp, ddof=1))
    p90_emp = float(np.percentile(emp, 90))

    sim_vals = rng.normal(loc=mu, scale=sigma, size=N_SIM)
    prob_sim = float(np.mean(sim_vals > p90_emp))
    prob_theo = float(stats.norm.sf(p90_emp, loc=mu, scale=sigma))

    sim_store[("cpu_percent_norm", w)] = (emp, sim_vals, mu, sigma, p90_emp)
    sim_rows.append({
        "skenario": f"CPU Norm - {w}",
        "variabel": "cpu_percent_norm",
        "distribusi": "Normal",
        "mu_empiris": round(mu, 4),
        "std_empiris": round(sigma, 4),
        "ambang_p90_empiris": round(p90_emp, 4),
        "mean_simulasi": round(float(np.mean(sim_vals)), 4),
        "std_simulasi": round(float(np.std(sim_vals, ddof=1)), 4),
        "p_lebih_dari_p90_sim": round(prob_sim, 4),
        "p_lebih_dari_p90_teori": round(prob_theo, 4),
    })

for w, sz, label in peak_specs:
    emp = df.loc[(df["workload_type"] == w) & (df["input_size"] == sz), "duration_sec"].to_numpy(dtype=float)
    mu = float(np.mean(emp))
    sigma = float(np.std(emp, ddof=1))
    p90_emp = float(np.percentile(emp, 90))

    sim_vals = rng.normal(loc=mu, scale=sigma, size=N_SIM)
    sim_vals = np.clip(sim_vals, a_min=0.0, a_max=None)
    prob_sim = float(np.mean(sim_vals > p90_emp))
    prob_theo = float(stats.norm.sf(p90_emp, loc=mu, scale=sigma))

    sim_store[("duration_sec", label)] = (emp, sim_vals, mu, sigma, p90_emp)
    sim_rows.append({
        "skenario": f"Durasi Puncak - {label}",
        "variabel": "duration_sec",
        "distribusi": "Normal",
        "mu_empiris": round(mu, 4),
        "std_empiris": round(sigma, 4),
        "ambang_p90_empiris": round(p90_emp, 4),
        "mean_simulasi": round(float(np.mean(sim_vals)), 4),
        "std_simulasi": round(float(np.std(sim_vals, ddof=1)), 4),
        "p_lebih_dari_p90_sim": round(prob_sim, 4),
        "p_lebih_dari_p90_teori": round(prob_theo, 4),
    })

df_sim = pd.DataFrame(sim_rows)
df_sim.to_csv(DOCS_DIR / "simulasi_probabilitas_p14.csv", index=False)
print("\\n=== HASIL SIMULASI MONTE CARLO (N_SIM = 10.000) ===")
print(df_sim.to_string(index=False))

fig, axes = plt.subplots(2, 3, figsize=(15, 8.2))
for j, w in enumerate(WORKLOAD_ORDER):
    emp, sim_vals, mu, sigma, p90_emp = sim_store[("cpu_percent_norm", w)]
    ax = axes[0, j]
    ax.hist(sim_vals, bins=35, density=True, color=WORKLOAD_COLORS[w], alpha=0.35, label="Simulasi (N=10.000)")
    ax.hist(emp, bins=8, density=True, color=WORKLOAD_COLORS[w], edgecolor="black", alpha=0.7, label=f"Empiris (n={len(emp)})")
    xs = np.linspace(min(sim_vals.min(), emp.min()), max(sim_vals.max(), emp.max()), 200)
    ax.plot(xs, stats.norm.pdf(xs, mu, sigma), "k-", linewidth=1.6, label="PDF Normal (SciPy)")
    ax.axvline(p90_emp, color="red", linestyle="--", linewidth=1.3, label=f"P90 Empiris: {p90_emp:.2f}%")
    ax.set_title(f"Simulasi CPU Norm: {w}", fontsize=10, fontweight="bold")
    ax.set_xlabel("cpu_percent_norm (%)")
    if j == 0:
        ax.set_ylabel("Kepadatan Probabilitas")
    ax.legend(fontsize=7.5)

for j, (w, sz, label) in enumerate(peak_specs):
    emp, sim_vals, mu, sigma, p90_emp = sim_store[("duration_sec", label)]
    ax = axes[1, j]
    ax.hist(sim_vals, bins=35, density=True, color=WORKLOAD_COLORS[w], alpha=0.35, label="Simulasi (N=10.000)")
    ax.hist(emp, bins=6, density=True, color=WORKLOAD_COLORS[w], edgecolor="black", alpha=0.7, label=f"Empiris (n={len(emp)})")
    xs = np.linspace(max(0.0, sim_vals.min()), max(sim_vals.max(), emp.max()), 200)
    ax.plot(xs, stats.norm.pdf(xs, mu, sigma), "k-", linewidth=1.6, label="PDF Normal (SciPy)")
    ax.axvline(p90_emp, color="red", linestyle="--", linewidth=1.3, label=f"P90 Empiris: {p90_emp:.2f}s")
    ax.set_title(f"Simulasi Durasi Puncak: {label}", fontsize=10, fontweight="bold")
    ax.set_xlabel("duration_sec (detik)")
    if j == 0:
        ax.set_ylabel("Kepadatan Probabilitas")
    ax.legend(fontsize=7.5)

fig.suptitle("Perbandingan Data Empiris, Simulasi Monte Carlo (NumPy), dan PDF Teoretis (SciPy)", fontsize=12.5, fontweight="bold", y=1.01)
fig.tight_layout()
fig.savefig(FIG_DIR_P14 / "fig9_simulasi_probabilitas_p14.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        r"""**Catatan Keterbatasan Simulasi:**
Pada `CPU Intensive (100M iterasi)`, simulasi Normal menghasilkan peluang melampaui P90 sebesar `42,70%` (teoretis `43,72%`) karena satu nilai ekstrem `17,0142` detik menarik rata-rata empiris ke `12,0723` detik—sangat dekat dengan `P90 = 12,3484` detik. Karena distribusi empiris pada subkelompok tersebut tidak memenuhi asumsi Normal, angka `42,70%` **tidak andal sebagai estimasi probabilitas operasional**, melainkan menunjukkan ketidaksesuaian model Normal pada data berekor kanan."""
    ),
    md_cell(
        r"""## 3.3 Pengujian Hipotesis ($\alpha = 0,05$)
**Pertanyaan Pengujian:** Apakah terdapat perbedaan waktu pemrosesan (`duration_sec`) yang signifikan antar empat ukuran input pada masing-masing workload?
- **$H_0$:** Tidak terdapat perbedaan waktu pemrosesan yang signifikan di antara keempat ukuran input pada workload yang diuji.
- **$H_1$:** Terdapat setidaknya satu ukuran input yang memiliki waktu pemrosesan berbeda secara signifikan.

Asumsi diperiksa terlebih dahulu menggunakan Shapiro–Wilk (normalitas residual kelompok) dan Levene (homogenitas varians). Jika kedua asumsi gagal, digunakan uji non-parametrik **Kruskal–Wallis** diikuti *post-hoc* **Mann–Whitney U** dengan koreksi perbandingan berganda **Holm–Bonferroni**."""
    ),
    code_cell(
        """ALPHA = 0.05
hyp_rows = []
posthoc_rows = []

def holm_bonferroni(p_values: list[float]) -> list[float]:
    m = len(p_values)
    order = np.argsort(p_values)
    adj = np.empty(m, dtype=float)
    prev = 0.0
    for rank, idx in enumerate(order):
        val = (m - rank) * p_values[idx]
        val = min(1.0, max(prev, val))
        adj[idx] = val
        prev = val
    return [float(x) for x in adj]

for w in WORKLOAD_ORDER:
    sub = df.loc[df["workload_type"] == w]
    sizes = sorted(sub["input_size"].unique())
    groups = [sub.loc[sub["input_size"] == sz, "duration_sec"].to_numpy(dtype=float) for sz in sizes]

    residuals = np.concatenate([g - np.mean(g) for g in groups])
    sw_res_stat, sw_res_p = stats.shapiro(residuals)
    lev_stat, lev_p = stats.levene(*groups, center="median")

    parametric_ok = (sw_res_p > ALPHA) and (lev_p > ALPHA)
    if parametric_ok:
        method = "One-Way ANOVA"
        stat_val, p_val = stats.f_oneway(*groups)
    else:
        method = "Kruskal-Wallis"
        stat_val, p_val = stats.kruskal(*groups)

    hyp_rows.append({
        "workload_type": w,
        "jumlah_kelompok": len(sizes),
        "n_per_kelompok": len(groups[0]),
        "shapiro_res_stat": round(float(sw_res_stat), 4),
        "shapiro_res_p": float(sw_res_p),
        "levene_stat": round(float(lev_stat), 4),
        "levene_p": float(lev_p),
        "asumsi_parametrik_terpenuhi": parametric_ok,
        "metode_uji": method,
        "statistik_uji": round(float(stat_val), 4),
        "p_value": float(p_val),
    })

df_hyp = pd.DataFrame(hyp_rows)
df_hyp["p_value_holm_3_workload"] = holm_bonferroni(df_hyp["p_value"].tolist())
df_hyp["keputusan_H0"] = np.where(df_hyp["p_value_holm_3_workload"] < ALPHA, "Tolak H0", "Gagal Tolak H0")

for _, row in df_hyp.iterrows():
    if row["p_value_holm_3_workload"] >= ALPHA:
        continue
    w = row["workload_type"]
    sub = df.loc[df["workload_type"] == w]
    sizes = sorted(sub["input_size"].unique())
    groups = {sz: sub.loc[sub["input_size"] == sz, "duration_sec"].to_numpy(dtype=float) for sz in sizes}

    if row["asumsi_parametrik_terpenuhi"]:
        res_tukey = stats.tukey_hsd(*[groups[sz] for sz in sizes])
        for i in range(len(sizes)):
            for j in range(i + 1, len(sizes)):
                p_adj = float(res_tukey.pvalue[i, j])
                diff = float(np.mean(groups[sizes[j]]) - np.mean(groups[sizes[i]]))
                posthoc_rows.append({
                    "workload_type": w,
                    "metode_posthoc": "Tukey HSD",
                    "kelompok_1": int(sizes[i]),
                    "kelompok_2": int(sizes[j]),
                    "selisih_mean_atau_median": round(diff, 4),
                    "p_value_raw": p_adj,
                    "p_value_adj": p_adj,
                    "signifikan_alpha_0_05": p_adj < ALPHA,
                })
    else:
        pair_raw = []
        pair_meta = []
        for s1, s2 in combinations(sizes, 2):
            u_stat, u_p = stats.mannwhitneyu(groups[s1], groups[s2], alternative="two-sided")
            pair_raw.append(float(u_p))
            pair_meta.append((s1, s2, float(np.median(groups[s2]) - np.median(groups[s1]))))
        pair_adj = holm_bonferroni(pair_raw)
        for (s1, s2, med_diff), p_r, p_a in zip(pair_meta, pair_raw, pair_adj):
            posthoc_rows.append({
                "workload_type": w,
                "metode_posthoc": "Mann-Whitney U (Holm)",
                "kelompok_1": int(s1),
                "kelompok_2": int(s2),
                "selisih_mean_atau_median": round(med_diff, 4),
                "p_value_raw": p_r,
                "p_value_adj": p_a,
                "signifikan_alpha_0_05": p_a < ALPHA,
            })

df_posthoc = pd.DataFrame(posthoc_rows)
df_hyp.to_csv(DOCS_DIR / "uji_hipotesis_p14.csv", index=False)
df_posthoc.to_csv(DOCS_DIR / "posthoc_p14.csv", index=False)

print("=== HASIL PEMERIKSAAN ASUMSI DAN PENGUJIAN HIPOTESIS ===")
print(df_hyp.to_string(index=False))
print("\\n=== HASIL UJI POST-HOC ANTAR UKURAN INPUT ===")
print(df_posthoc.to_string(index=False))"""
    ),
    md_cell(
        r"""**Interpretasi Pengujian Hipotesis:**
- Asumsi normalitas residual (Shapiro–Wilk) gagal di ketiga workload ($p < 0,05$), dan homogenitas varians (Levene) juga gagal pada *Mixed Workload* ($p = 1,23 \times 10^{-8}$), sehingga digunakan uji **Kruskal–Wallis**.
- Ketiga workload menolak $H_0$ dengan nilai statistik $H = 36,5854$ dan $p_{\text{Holm}} = 1,69 \times 10^{-7}$. Nilai $H$ identik pada ketiga workload karena pada tiap workload, rentang `duration_sec` antara 4 ukuran input terpisah sempurna tanpa tumpang-tindih peringkat (maksimum teoretis untuk $k=4, n=10$ adalah $H = 36,5854$).
- Seluruh 18 pasangan *post-hoc* Mann–Whitney U (koreksi Holm) signifikan ($p_{\text{adj}} = 0,0011 < 0,05$)."""
    ),

    # =========================================================================
    # BAGIAN IV (PERTEMUAN 15)
    # =========================================================================
    md_cell(
        r"""---
# Bagian IV (Pertemuan 15): Korelasi Pearson, Regresi Linear Sederhana, dan Kesimpulan Akhir

## 4.1 Analisis Korelasi Pearson (dan Pendamping Spearman)
Pengujian korelasi dilakukan antara `cpu_percent_norm` ($X_1$) dan `ram_increase_mib` ($X_2$) terhadap `duration_sec` ($Y$) pada data **gabungan ($N = 120$)** dan **terkelompok per workload ($n = 40$)** pada $\alpha = 0,05$. Pada *CPU Intensive*, `ram_increase_mib` bernilai konstan (`0,0078 MiB`, varians nol) sehingga korelasi tidak dapat dihitung."""
    ),
    code_cell(
        """def classify_strength(r_abs: float) -> str:
    if r_abs < 0.20:
        return "Sangat Lemah"
    if r_abs < 0.40:
        return "Lemah"
    if r_abs < 0.60:
        return "Sedang"
    if r_abs < 0.80:
        return "Kuat"
    return "Sangat Kuat"

corr_rows = []
groups_to_check = [("Keseluruhan (Gabungan)", df)] + [
    (w, df.loc[df["workload_type"] == w]) for w in WORKLOAD_ORDER
]

for grp_name, sub in groups_to_check:
    y = sub["duration_sec"].to_numpy(dtype=float)
    for x_col in ["cpu_percent_norm", "ram_increase_mib"]:
        x = sub[x_col].to_numpy(dtype=float)
        if np.std(x, ddof=1) == 0 or np.std(y, ddof=1) == 0:
            corr_rows.append({
                "kelompok": grp_name,
                "variabel_x": x_col,
                "variabel_y": "duration_sec",
                "n": len(sub),
                "pearson_r": np.nan,
                "pearson_p": np.nan,
                "arah": "Tidak dapat dihitung",
                "kekuatan": "Varians X nol (konstan)",
                "signifikan_0_05": False,
                "spearman_rho": np.nan,
                "spearman_p": np.nan,
            })
            continue

        r_val, p_val = stats.pearsonr(x, y)
        rho_val, sp_p = stats.spearmanr(x, y)
        direction = "Positif" if r_val > 0 else ("Negatif" if r_val < 0 else "Nol")
        corr_rows.append({
            "kelompok": grp_name,
            "variabel_x": x_col,
            "variabel_y": "duration_sec",
            "n": len(sub),
            "pearson_r": round(float(r_val), 4),
            "pearson_p": float(p_val),
            "arah": direction,
            "kekuatan": classify_strength(abs(float(r_val))),
            "signifikan_0_05": bool(p_val < 0.05),
            "spearman_rho": round(float(rho_val), 4),
            "spearman_p": float(sp_p),
        })

df_corr = pd.DataFrame(corr_rows)
df_corr.to_csv(DOCS_DIR / "korelasi_p15.csv", index=False)
print("=== HASIL ANALISIS KORELASI PEARSON & SPEARMAN (alpha = 0,05) ===")
print(df_corr.to_string(index=False))"""
    ),
    md_cell(
        r"""**Interpretasi Korelasi:**
- **Gabungan ($N = 120$):** `cpu_percent_norm` berkorelasi negatif lemah dengan `duration_sec` ($r = -0,2731, p = 0,0025$; Spearman $\rho = -0,0605, p = 0,5114$), dan `ram_increase_mib` berkorelasi negatif lemah ($r = -0,3923, p = 9,36 \times 10^{-6}$; Spearman $\rho = -0,5472, p = 1,00 \times 10^{-10}$). Arah negatif pada data gabungan ini merupakan **korelasi semu akibat efek pengelompokan (*Simpson's paradox*)**: *CPU Intensive* berdurasi paling lama dengan RAM konstan rendah (`0,0078 MiB`) dan CPU ~5%, sedangkan *Memory Intensive* berdurasi paling singkat dengan RAM terbesar.
- **Per Workload:**
  - **CPU Intensive ($n = 40$):** `cpu_percent_norm` tidak berkorelasi signifikan dengan `duration_sec` ($r = 0,1694, p = 0,2961$; Spearman $\rho = -0,0300, p = 0,8541$), sedangkan korelasi RAM tidak dapat dihitung karena varians nol (`0,0078 MiB`).
  - **Memory Intensive ($n = 40$):** `ram_increase_mib` berkorelasi positif sangat kuat dengan `duration_sec` ($r = 0,9956, p = 9,88 \times 10^{-41}$; Spearman $\rho = 0,9474$), sedangkan `cpu_percent_norm` tidak signifikan ($r = -0,1128, p = 0,4881$).
  - **Mixed Workload ($n = 40$):** Baik `cpu_percent_norm` ($r = 0,5899, p = 6,19 \times 10^{-5}$, sedang) maupun `ram_increase_mib` ($r = 0,9259, p = 1,19 \times 10^{-17}$, sangat kuat) berkorelasi positif signifikan dengan `duration_sec`."""
    ),
    md_cell(
        r"""## 4.2 Analisis Regresi Linear Sederhana ($Y = a + bX$) dan Diagnostik Residual
Model regresi linear sederhana dibangun untuk **Model 1** (`cpu_percent_norm` $\rightarrow$ `duration_sec`) dan **Model 2** (`ram_increase_mib` $\rightarrow$ `duration_sec`) beserta evaluasi konstanta ($a$), koefisien regresi/slope ($b$), koefisien determinasi ($R^2$), RMSE residual, uji normalitas residual (Shapiro–Wilk), dan uji indikasi heteroskedastisitas (korelasi Spearman $|\text{residual}|$ vs $\hat{Y}$)."""
    ),
    code_cell(
        """reg_rows = []
reg_models = {}

for grp_name, sub in groups_to_check:
    y = sub["duration_sec"].to_numpy(dtype=float)
    for model_name, x_col in [("Model 1 (CPU -> Durasi)", "cpu_percent_norm"), ("Model 2 (RAM -> Durasi)", "ram_increase_mib")]:
        x = sub[x_col].to_numpy(dtype=float)
        if np.std(x, ddof=1) == 0:
            reg_rows.append({
                "kelompok": grp_name,
                "model": model_name,
                "n": len(sub),
                "intercept_a": np.nan,
                "slope_b": np.nan,
                "r_squared": np.nan,
                "adj_r_squared": np.nan,
                "f_stat": np.nan,
                "p_value_model": np.nan,
                "rmse": np.nan,
                "res_shapiro_p": np.nan,
                "hetero_spearman_p": np.nan,
                "persamaan": "Tidak dibangun (varians X nol)",
            })
            continue

        res = stats.linregress(x, y)
        y_hat = res.intercept + res.slope * x
        residuals = y - y_hat
        n = len(y)
        r2 = float(res.rvalue ** 2)
        adj_r2 = 1.0 - (1.0 - r2) * (n - 1) / (n - 2)
        t_stat = res.slope / res.stderr
        f_stat = float(t_stat ** 2)
        rmse = float(np.sqrt(np.mean(residuals ** 2)))
        _, res_sw_p = stats.shapiro(residuals)
        _, het_p = stats.spearmanr(np.abs(residuals), y_hat)

        sign = "+" if res.slope >= 0 else "-"
        eq = f"Y = {res.intercept:.4f} {sign} {abs(res.slope):.4f}X"

        reg_models[(grp_name, x_col)] = (res, x, y, y_hat, residuals)
        reg_rows.append({
            "kelompok": grp_name,
            "model": model_name,
            "n": n,
            "intercept_a": round(float(res.intercept), 4),
            "slope_b": round(float(res.slope), 4),
            "r_squared": round(r2, 4),
            "adj_r_squared": round(float(adj_r2), 4),
            "f_stat": round(f_stat, 4),
            "p_value_model": float(res.pvalue),
            "rmse": round(rmse, 4),
            "res_shapiro_p": round(float(res_sw_p), 6),
            "hetero_spearman_p": round(float(het_p), 6),
            "persamaan": eq,
        })

df_reg = pd.DataFrame(reg_rows)
df_reg.to_csv(DOCS_DIR / "regresi_p15.csv", index=False)
print("=== HASIL MODEL REGRESI LINEAR SEDERHANA ===")
print(df_reg.to_string(index=False))"""
    ),
    code_cell(
        """# Visualisasi 1: Regresi Model 1 (CPU -> Durasi)
fig, axes = plt.subplots(1, 4, figsize=(16, 4.2))
ax0 = axes[0]
for w in WORKLOAD_ORDER:
    sub = df.loc[df["workload_type"] == w]
    ax0.scatter(sub["cpu_percent_norm"], sub["duration_sec"], color=WORKLOAD_COLORS[w], alpha=0.75, s=36, label=w)
res_all, x_all, _, _, _ = reg_models[("Keseluruhan (Gabungan)", "cpu_percent_norm")]
xs = np.linspace(x_all.min(), x_all.max(), 100)
ax0.plot(xs, res_all.intercept + res_all.slope * xs, "k--", linewidth=1.6, label=f"R²={res_all.rvalue**2:.3f}")
ax0.set_title("Gabungan (N=120)", fontsize=10.5, fontweight="bold")
ax0.set_xlabel("cpu_percent_norm (%)")
ax0.set_ylabel("duration_sec (detik)")
ax0.legend(fontsize=7.5)

for ax, w in zip(axes[1:], WORKLOAD_ORDER):
    res_w, x_w, y_w, _, _ = reg_models[(w, "cpu_percent_norm")]
    ax.scatter(x_w, y_w, color=WORKLOAD_COLORS[w], alpha=0.8, s=40, edgecolors="black", linewidths=0.4)
    xs_w = np.linspace(x_w.min(), x_w.max(), 100)
    ax.plot(xs_w, res_w.intercept + res_w.slope * xs_w, "k--", linewidth=1.6, label=f"R²={res_w.rvalue**2:.3f}, p={res_w.pvalue:.4f}")
    ax.set_title(f"{w} (n=40)", fontsize=10.5, fontweight="bold")
    ax.set_xlabel("cpu_percent_norm (%)")
    ax.legend(fontsize=8)

fig.suptitle("Regresi Linear Sederhana Model 1: Penggunaan CPU terhadap Waktu Pemrosesan", fontsize=12.5, fontweight="bold", y=1.03)
fig.tight_layout()
fig.savefig(FIG_DIR_P15 / "fig10_regresi_cpu_vs_duration_p15.png", dpi=180, bbox_inches="tight")
plt.show()

# Visualisasi 2: Regresi Model 2 (RAM -> Durasi)
fig, axes = plt.subplots(1, 4, figsize=(16, 4.2))
ax0 = axes[0]
for w in WORKLOAD_ORDER:
    sub = df.loc[df["workload_type"] == w]
    ax0.scatter(sub["ram_increase_mib"], sub["duration_sec"], color=WORKLOAD_COLORS[w], alpha=0.75, s=36, label=w)
res_all, x_all, _, _, _ = reg_models[("Keseluruhan (Gabungan)", "ram_increase_mib")]
xs = np.linspace(x_all.min(), x_all.max(), 100)
ax0.plot(xs, res_all.intercept + res_all.slope * xs, "k--", linewidth=1.6, label=f"R²={res_all.rvalue**2:.3f}")
ax0.set_title("Gabungan (N=120)", fontsize=10.5, fontweight="bold")
ax0.set_xlabel("ram_increase_mib (MiB)")
ax0.set_ylabel("duration_sec (detik)")
ax0.legend(fontsize=7.5)

for ax, w in zip(axes[1:], WORKLOAD_ORDER):
    sub = df.loc[df["workload_type"] == w]
    if (w, "ram_increase_mib") not in reg_models:
        ax.scatter(sub["ram_increase_mib"], sub["duration_sec"], color=WORKLOAD_COLORS[w], alpha=0.8, s=40)
        ax.set_title(f"{w} (n=40)\\n[RAM Konstan: 0,0078 MiB]", fontsize=10, fontweight="bold")
        ax.set_xlabel("ram_increase_mib (MiB)")
        continue
    res_w, x_w, y_w, _, _ = reg_models[(w, "ram_increase_mib")]
    ax.scatter(x_w, y_w, color=WORKLOAD_COLORS[w], alpha=0.8, s=40, edgecolors="black", linewidths=0.4)
    xs_w = np.linspace(x_w.min(), x_w.max(), 100)
    ax.plot(xs_w, res_w.intercept + res_w.slope * xs_w, "k--", linewidth=1.6, label=f"R²={res_w.rvalue**2:.3f}, p={res_w.pvalue:.2e}")
    ax.set_title(f"{w} (n=40)", fontsize=10.5, fontweight="bold")
    ax.set_xlabel("ram_increase_mib (MiB)")
    ax.legend(fontsize=8)

fig.suptitle("Regresi Linear Sederhana Model 2: Peningkatan RAM terhadap Waktu Pemrosesan", fontsize=12.5, fontweight="bold", y=1.03)
fig.tight_layout()
fig.savefig(FIG_DIR_P15 / "fig11_regresi_ram_vs_duration_p15.png", dpi=180, bbox_inches="tight")
plt.show()

# Visualisasi 3: Diagnostik Residual (Residual vs Fitted) pada 4 model utama
diag_specs = [
    ("Keseluruhan (Gabungan)", "cpu_percent_norm", "Gabungan: CPU -> Durasi"),
    ("Keseluruhan (Gabungan)", "ram_increase_mib", "Gabungan: RAM -> Durasi"),
    ("Memory Intensive", "ram_increase_mib", "Memory Intensive: RAM -> Durasi"),
    ("Mixed Workload", "ram_increase_mib", "Mixed Workload: RAM -> Durasi"),
]
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
for ax, (grp_name, x_col, title) in zip(axes.flat, diag_specs):
    _, _, _, y_hat, resid = reg_models[(grp_name, x_col)]
    color = WORKLOAD_COLORS.get(grp_name, "#4c566a")
    ax.scatter(y_hat, resid, color=color, alpha=0.78, edgecolors="black", linewidths=0.4, s=42)
    ax.axhline(0.0, color="red", linestyle="--", linewidth=1.3)
    ax.set_title(title, fontsize=10.5, fontweight="bold")
    ax.set_xlabel("Nilai Prediksi (detik)")
    ax.set_ylabel("Residual (detik)")

fig.suptitle("Diagnostik Residual vs Nilai Prediksi (Evaluasi Linearitas & Heteroskedastisitas)", fontsize=12.5, fontweight="bold", y=1.01)
fig.tight_layout()
fig.savefig(FIG_DIR_P15 / "fig12_residual_diagnostik_p15.png", dpi=180, bbox_inches="tight")
plt.show()

# Visualisasi 4: Ringkasan perbandingan R^2 antar model
df_reg_valid = df_reg.dropna(subset=["r_squared"]).copy()
df_reg_valid["label"] = (
    df_reg_valid["kelompok"].replace({"Keseluruhan (Gabungan)": "Gabungan"})
    + "\\n"
    + df_reg_valid["model"].str.replace("Model 1 (CPU -> Durasi)", "CPU->Dur").str.replace("Model 2 (RAM -> Durasi)", "RAM->Dur")
)

fig, ax = plt.subplots(figsize=(11, 4.5))
colors = ["#1f77b4" if "CPU" in m else "#ff7f0e" for m in df_reg_valid["model"]]
bars = ax.bar(df_reg_valid["label"], df_reg_valid["r_squared"], color=colors, edgecolor="black", alpha=0.85)
for bar, r2 in zip(bars, df_reg_valid["r_squared"]):
    ax.text(bar.get_x() + bar.get_width() / 2, r2 + 0.02, f"{r2:.4f}", ha="center", va="bottom", fontsize=9)
ax.set_ylim(0, 1.12)
ax.set_ylabel("Koefisien Determinasi (R²)")
ax.set_title("Perbandingan R² Model Regresi Linear Sederhana (Gabungan vs Terkelompok)", fontsize=12, fontweight="bold")
fig.tight_layout()
fig.savefig(FIG_DIR_P15 / "fig13_ringkasan_r2_p15.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        r"""## 4.3 Interpretasi Variabel ($X, Y$), Konstanta ($a$), Koefisien ($b$), $R^2$, dan Kesimpulan Akhir

1. **Model Gabungan ($N = 120$):**
   - `Model 1 (CPU -> Durasi)`: $Y = 5{,}1721 - 0{,}1669X_1$ ($R^2 = 0{,}0746$, $p = 0{,}0025$). Konstanta $a = 5{,}1721$ detik dan slope $b = -0{,}1669$ detik per 1% CPU, namun $R^2$ hanya menjelaskan $7{,}46\%$ variasi dan residual tidak normal ($p < 0{,}0001$) serta heteroskedastis ($p = 10^{-6}$).
   - `Model 2 (RAM -> Durasi)`: $Y = 4{,}7076 - 0{,}0174X_2$ ($R^2 = 0{,}1539$, $p = 9{,}36 \times 10^{-6}$). Slope negatif ($b = -0{,}0174$ detik/MiB) adalah artefak *Simpson's paradox* akibat mencampur tiga tipe workload yang berbeda.

2. **Memory Intensive ($n = 40$):**
   - `Model 1 (CPU -> Durasi)`: Tidak signifikan ($Y = 4{,}3971 - 0{,}5980X_1$, $R^2 = 0{,}0127$, $p = 0{,}4881$), karena CPU relatif konstan di ~1 core.
   - `Model 2 (RAM -> Durasi)`: Model terbaik dan sangat kuat ($Y = 0{,}0349 + 0{,}0093X_2$, $R^2 = 0{,}9913$, $p = 9{,}88 \times 10^{-41}$, $\text{RMSE} = 0{,}0599$ detik). Konstanta $a = 0{,}0349$ detik adalah waktu dasar teoretis ketika $X_2 = 0$, sedangkan koefisien regresi $b = 0{,}0093$ berarti **setiap kenaikan `1 MiB` RAM berasosiasi dengan pertambahan waktu pemrosesan sebesar `0,0093` detik** (~`0,93` detik per `100 MiB`). Nilai $R^2 = 0{,}9913$ menunjukkan **$99{,}13\%$ variasi durasi dijelaskan secara linear oleh peningkatan RAM**, meski terdapat sedikit penyimpangan normalitas residual ($p = 0{,}0048$) dan heteroskedastisitas ringan ($p = 0{,}0454$).

3. **Mixed Workload ($n = 40$):**
   - `Model 1 (CPU -> Durasi)`: Signifikan moderat ($Y = -11{,}8454 + 0{,}8380X_1$, $R^2 = 0{,}3479$, $p = 6{,}19 \times 10^{-5}$). Slope $b = 0{,}8380$ menunjukkan setiap kenaikan `1%` penggunaan CPU ternormalisasi berasosiasi dengan kenaikan durasi rata-rata `0,8380` detik; intercept negatif $a = -11{,}8454$ merupakan ekstrapolasi matematis di luar domain pengamatan (`13,5%–18,4%`) sehingga tidak ditafsirkan sebagai durasi fisik pada $X_1 = 0$. $R^2 = 0{,}3479$ menjelaskan $34{,}79\%$ variasi durasi.
   - `Model 2 (RAM -> Durasi)`: Signifikan kuat ($Y = -1{,}0840 + 0{,}1386X_2$, $R^2 = 0{,}8573$, $p = 1{,}19 \times 10^{-17}$, $\text{RMSE} = 0{,}5827$ detik). Slope $b = 0{,}1386$ berarti setiap kenaikan `1 MiB` RAM berasosiasi rata-rata dengan pertambahan durasi `0,1386` detik, dan $R^2 = 0{,}8573$ menjelaskan $85{,}73\%$ variasi durasi (intercept negatif $a = -1{,}0840$ juga sekadar hasil ekstrapolasi luar domain `10,39–38,30 MiB`). Plot residual menunjukkan **pola melengkung (non-linear)** dan heteroskedastisitas ($p = 10^{-6}$) karena kompleksitas perkalian matriks $\mathcal{O}(N^3)$ tumbuh lebih cepat daripada alokasi memori $\mathcal{O}(N^2)$.

4. **CPU Intensive ($n = 40$):**
   - `Model 2 (RAM -> Durasi)` **tidak dapat dibangun** karena `ram_increase_mib` konstan di `0,0078 MiB` ($\text{var} = 0$).
   - `Model 1 (CPU -> Durasi)` tidak signifikan ($Y = -41{,}2578 + 9{,}7915X_1$, $R^2 = 0{,}0287$, $p = 0{,}2961$, $\text{RMSE} = 3{,}4629$ detik), karena CPU sudah jenuh di ~1 core di seluruh tingkat ukuran iterasi.

### Kesimpulan Akhir
Hubungan antara penggunaan CPU ($X_1$) dan RAM ($X_2$) dengan waktu pemrosesan ($Y$) **sangat bergantung pada jenis beban komputasi**. Pemodelan gabungan tanpa pemisahan jenis workload memunculkan hubungan negatif semu (*Simpson's paradox*). Pada *Memory Intensive*, peningkatan RAM menjelaskan $99{,}13\%$ variasi waktu pemrosesan secara linear; pada *Mixed Workload*, RAM menjelaskan $85{,}73\%$ variasi namun mulai menunjukkan kelengkungan non-linear pada matriks besar; sedangkan pada *CPU Intensive*, waktu pemrosesan terutama ditentukan oleh jumlah iterasi ketika CPU jenuh pada 1 *logical core* dan RAM konstan di `0,0078 MiB`."""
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

            captured_pngs: list[str] = []

            def _capture_show(*args, **kwargs) -> None:
                for fig_num in plt.get_fignums():
                    fig = plt.figure(fig_num)
                    img_buf = io.BytesIO()
                    fig.savefig(img_buf, format="png", bbox_inches="tight")
                    img_buf.seek(0)
                    captured_pngs.append(base64.b64encode(img_buf.read()).decode("ascii"))
                plt.close("all")

            ns["plt"] = plt
            plt.show = _capture_show  # type: ignore[assignment]

            src = "".join(cell["source"])
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                exec(compile(src, "<notebook_lengkap_cell>", "exec"), ns)

            out_text = buf.getvalue()
            cell["execution_count"] = exec_count
            exec_count += 1
            outputs = []
            if out_text:
                outputs.append(
                    {
                        "name": "stdout",
                        "output_type": "stream",
                        "text": [line + "\n" for line in out_text.splitlines()],
                    }
                )
            for b64_png in captured_pngs:
                outputs.append(
                    {
                        "data": {
                            "image/png": b64_png,
                            "text/plain": ["<Figure>"],
                        },
                        "metadata": {},
                        "output_type": "display_data",
                    }
                )
            cell["outputs"] = outputs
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
                "version": platform.python_version(),
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }

    with NOTEBOOK_PATH.open("w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)

    print(f"Unified notebook executed and saved to: {NOTEBOOK_PATH}")


if __name__ == "__main__":
    main()
