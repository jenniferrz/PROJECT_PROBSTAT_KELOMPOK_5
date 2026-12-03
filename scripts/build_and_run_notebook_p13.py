"""Build and execute Stage 2 (Pertemuan 13) EDA Jupyter Notebook for INF12107 Kelompok 5.

Generates 02_NOTEBOOK/analisis_probstat_p13.ipynb, runs every code cell in order
from 02_NOTEBOOK/ working directory, captures real stdout and matplotlib PNG
outputs into the notebook JSON, and exports PNG figures and outlier CSV tables.
"""

from __future__ import annotations

import base64
import contextlib
import io
import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT_DIR = Path(__file__).resolve().parent.parent
NOTEBOOK_DIR = ROOT_DIR / "02_NOTEBOOK"
NOTEBOOK_PATH = NOTEBOOK_DIR / "analisis_probstat_p13.ipynb"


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
## Tahap 2 (Pertemuan 13): Eksplorasi dan Visualisasi Data (EDA)

**Judul Penelitian:**  
Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python

**Subtema:** Computer System Performance  
**Sumber Data:** `../01_DATASET/dataset_cleaned.csv` (120 observasi empiris hasil pengukuran langsung pada Pertemuan 12).  
**Ruang Lingkup:** Eksplorasi awal, analisis distribusi per jenis workload, identifikasi outlier (Boxplot & metode IQR), visualisasi hubungan antarvariabel, dan interpretasi hasil EDA (tanpa inferensi, korelasi Pearson, atau regresi)."""
    ),
    code_cell(
        """from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 140)
pd.set_option("display.float_format", lambda x: f"{x:.4f}")

plt.rcParams.update({
    "figure.dpi": 130,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

DATA_PATH = Path("..") / "01_DATASET" / "dataset_cleaned.csv"
DOCS_DIR = Path("..") / "docs"
FIG_DIR = DOCS_DIR / "figures_p13"
FIG_DIR.mkdir(parents=True, exist_ok=True)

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
print("Dataset   :", DATA_PATH)"""
    ),
    md_cell(
        """## A. Eksplorasi Awal Dataset
Memeriksa dimensi dataset, tipe data kolom, jumlah observasi per kombinasi `workload_type` dan `input_size`, pemeriksaan ulang *missing values* dan duplikasi, serta ringkasan rentang nilai numerik."""
    ),
    code_cell(
        """df = pd.read_csv(DATA_PATH)
print(f"Dimensi dataset: {df.shape[0]} baris x {df.shape[1]} kolom")
print("\\nTipe data setiap kolom:")
print(df.dtypes)

print("\\nJumlah observasi per workload dan ukuran input:")
print(df.groupby(["workload_type", "input_size"], sort=False)["repetition"].count())

print("\\nPemeriksaan missing values (kecuali error_message):")
print(df.drop(columns=["error_message"]).isna().sum())
print(f"Duplikasi baris penuh: {df.duplicated().sum()}")
print(f"Duplikasi kunci (workload_type, input_size, repetition): {df.duplicated(subset=['workload_type', 'input_size', 'repetition']).sum()}")

num_cols = [
    "cpu_percent_raw",
    "cpu_percent_norm",
    "ram_initial_mib",
    "ram_mean_mib",
    "ram_peak_mib",
    "ram_increase_mib",
    "duration_sec",
    "sample_count",
]
print("\\nRingkasan rentang nilai variabel numerik:")
summary = df[num_cols].agg(["count", "min", "mean", "median", "std", "max"]).T
summary["range"] = summary["max"] - summary["min"]
print(summary)"""
    ),
    md_cell(
        """## B. Analisis Distribusi Data per Jenis Workload
Distribusi `cpu_percent_norm`, `ram_increase_mib`, dan `duration_sec` divisualisasikan dengan histogram secara terpisah untuk masing-masing jenis workload agar karakteristik setiap kelompok tidak tercampur."""
    ),
    code_cell(
        """# 1. Histogram cpu_percent_norm per workload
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
fig.savefig(FIG_DIR / "fig1_distribusi_cpu_norm.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        """**Interpretasi Histogram `cpu_percent_norm`:**
- **CPU Intensive** dan **Memory Intensive** terkonsentrasi sempit di sekitar `4,8%–5,2%` kapasitas CPU total (setara ~1 *logical core* penuh pada sistem 20 *logical processors*).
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
fig.savefig(FIG_DIR / "fig2_distribusi_ram_increase.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        """**Interpretasi Histogram `ram_increase_mib`:**
- **CPU Intensive** memiliki nilai peningkatan RAM yang **konstan** di `0,0078 MiB` (`std = 0`), sehingga membentuk satu batang tunggal tanpa penyebaran; kondisi ini wajar karena beban aritmetika skalar tidak mengalokasikan array besar di memori.
- **Memory Intensive** menunjukkan 4 kelompok batang terpisah di sekitar `~60,8`, `~121,8`, `~182,9`, dan `~244,0 MiB`, sesuai langsung dengan 4 variasi ukuran array `float64` (8–32 juta elemen).
- **Mixed Workload** juga terkelompok sesuai 4 ukuran matriks (`~11,3`, `~17,9`, `~28,7`, dan `~38,3 MiB`) pada skala yang lebih moderat dibanding *Memory Intensive*."""
    ),
    code_cell(
        """# 3. Histogram duration_sec per workload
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
fig.savefig(FIG_DIR / "fig3_distribusi_duration.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        """**Interpretasi Histogram `duration_sec`:**
- **CPU Intensive** memiliki rentang waktu terpanjang (`2,81–17,01` detik) dengan puncak frekuensi di 4 tingkat ukuran input serta ekor kanan (*right-skewed*) akibat beberapa ulangan ukuran `100 juta` yang berdurasi lebih lama.
- **Memory Intensive** berdurasi paling singkat (`0,53–2,47` detik) dan tersebar relatif merata mengikuti 4 ukuran array.
- **Mixed Workload** terkonsentrasi di bawah `2,5` detik (`0,61–2,38` detik untuk matriks `400–800`) dan memiliki kelompok terpisah pada `3,91–5,87` detik untuk matriks `1000×1000` (cenderung *right-skewed*)."""
    ),
    md_cell(
        """## C. Identifikasi Outlier (Boxplot & Metode IQR per Workload)
Pemeriksaan kemungkinan *outlier* dilakukan pada `cpu_percent_norm`, `ram_increase_mib`, dan `duration_sec` secara terpisah untuk tiap workload menggunakan aturan `Q1 - 1,5 × IQR` dan `Q3 + 1,5 × IQR`."""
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
fig.savefig(FIG_DIR / "fig4_boxplot_outlier.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    code_cell(
        """# Perhitungan tabel IQR dan identifikasi observasi outlier per workload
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
        note = "Variasi nol (konstan)" if iqr == 0 else "Normal"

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
if len(df_outliers) > 0:
    print("\\n=== DAFTAR OBSERVASI TERIDENTIFIKASI OUTLIER ===")
    print(df_outliers.to_string(index=False))"""
    ),
    md_cell(
        """**Interpretasi Identifikasi Outlier:**
- Pada `CPU Intensive` untuk variabel `ram_increase_mib`, `Q1 = Q3 = 0,0078 MiB` sehingga `IQR = 0`. Tidak ada variasi maupun outlier pada variabel tersebut karena beban aritmetika skalar memang tidak mengalokasikan memori tambahan.
- Observasi yang terdeteksi di luar batas `1,5 × IQR` pada `duration_sec` maupun `cpu_percent_norm` (jika ada) seluruhnya berada dalam konteks percobaan yang valid (`status = success`, `sample_count` memadai) dan mencerminkan fluktuasi penjadwalan OS/CPU atau sifat rentang ukuran input yang lebar, sehingga **tidak dihapus** dan seluruh 120 observasi tetap dipertahankan."""
    ),
    md_cell(
        """## D. Visualisasi Hubungan Antarvariabel
1. *Scatter plot* `cpu_percent_norm` terhadap `duration_sec` berdasarkan jenis workload.
2. *Scatter plot* `ram_increase_mib` terhadap `duration_sec` berdasarkan jenis workload.
3. *Scatter plot* `input_size` terhadap `duration_sec` secara terpisah untuk masing-masing workload karena satuan ukuran input berbeda."""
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
fig.savefig(FIG_DIR / "fig5_scatter_cpu_vs_duration.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        """**Interpretasi Scatter Plot `cpu_percent_norm` vs `duration_sec`:**
- Titik-titik terpisah jelas menjadi dua klaster horizontal pada sumbu CPU: klaster kiri (`~4,6%–5,2%`) milik **CPU Intensive** dan **Memory Intensive** (*single-thread*), serta klaster kanan (`~13,5%–18,4%`) milik **Mixed Workload** (*4-thread BLAS*).
- Di dalam **CPU Intensive**, waktu pemrosesan bervariasi lebar (`2,81–17,01` detik) meskipun `cpu_percent_norm` relatif konstan di sekitar `5%`, menunjukkan bahwa peningkatan durasi terutama mengikuti bertambahnya ukuran input, bukan kenaikan persentase CPU."""
    ),
    code_cell(
        """# 2. Scatter plot ram_increase_mib vs duration_sec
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
fig.savefig(FIG_DIR / "fig6_scatter_ram_vs_duration.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        """**Interpretasi Scatter Plot `ram_increase_mib` vs `duration_sec`:**
- **CPU Intensive** membentuk garis vertikal di `ram_increase_mib = 0,0078 MiB` dengan durasi naik dari `~2,8` ke `~17,0` detik.
- **Memory Intensive** dan **Mixed Workload** memperlihatkan pola peningkatan `duration_sec` seiring bertambahnya `ram_increase_mib` di dalam masing-masing kelompok, namun dengan kemiringan dan skala RAM yang berbeda (sehingga penggabungan ketiga workload dapat mencampur dua pola berbeda)."""
    ),
    code_cell(
        """# 3. Scatter plot input_size vs duration_sec terpisah per workload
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
fig.savefig(FIG_DIR / "fig7_input_vs_duration_per_workload.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        """**Interpretasi Scatter Plot Ukuran Input vs Waktu Pemrosesan:**
- Pada **CPU Intensive** (`25–100 juta` iterasi) dan **Memory Intensive** (`8–32 juta` elemen), rata-rata waktu pemrosesan meningkat hampir secara proporsional mengikuti pertambahan ukuran input.
- Pada **Mixed Workload** (`400×400` hingga `1000×1000`), waktu pemrosesan meningkat lebih tajam pada ukuran matriks besar (`800` ke `1000`), sejalan dengan sifat kompleksitas perkalian matriks yang tumbuh lebih cepat daripada linear terhadap dimensi `N`."""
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

            # Monkey-patch plt.show inside notebook execution to capture PNG output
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
                exec(compile(src, "<notebook_p13_cell>", "exec"), ns)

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
                "version": "3.12.10",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }

    with NOTEBOOK_PATH.open("w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)

    print(f"Pertemuan 13 notebook executed and saved to: {NOTEBOOK_PATH}")


if __name__ == "__main__":
    main()
