"""Build and execute Stage 4 (Pertemuan 15) Jupyter Notebook for INF12107 Kelompok 5.

Generates 02_NOTEBOOK/analisis_probstat_p15.ipynb, executes all cells in order
from 02_NOTEBOOK/ working directory, captures stdout and matplotlib PNG outputs,
and exports correlation and simple linear regression CSV tables.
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
NOTEBOOK_PATH = NOTEBOOK_DIR / "analisis_probstat_p15.ipynb"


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
## Tahap 4 (Pertemuan 15): Korelasi Pearson, Regresi Linear Sederhana, dan Kesimpulan Akhir

**Judul Penelitian:**  
Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python

**Subtema:** Computer System Performance  
**Sumber Data:** `../01_DATASET/dataset_cleaned.csv` ($N = 120$ observasi valid).  
**Ruang Lingkup Pertemuan 15:** Analisis korelasi Pearson (dengan Spearman sebagai pendamping non-parametrik), pemodelan regresi linear sederhana ($Y = a + bX$), evaluasi residual dan keterbatasan model, visualisasi, serta kesimpulan akhir penelitian."""
    ),
    code_cell(
        """from pathlib import Path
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

DATA_PATH = Path("..") / "01_DATASET" / "dataset_cleaned.csv"
DOCS_DIR = Path("..") / "docs"
FIG_DIR = DOCS_DIR / "figures_p15"
FIG_DIR.mkdir(parents=True, exist_ok=True)

WORKLOAD_ORDER = ["CPU Intensive", "Memory Intensive", "Mixed Workload"]
WORKLOAD_COLORS = {
    "CPU Intensive": "#1f77b4",
    "Memory Intensive": "#ff7f0e",
    "Mixed Workload": "#2ca02c",
}

df = pd.read_csv(DATA_PATH)
print(f"Dataset bersih dimuat: {df.shape[0]} baris x {df.shape[1]} kolom")
print("Kolom tersedia:", list(df.columns))"""
    ),
    md_cell(
        """## 1. Analisis Korelasi Pearson (dan Spearman Pendamping)
Analisis korelasi dilakukan pada pasangan:
1. `cpu_percent_norm` ($X_1$) terhadap `duration_sec` ($Y$).
2. `ram_increase_mib` ($X_2$) terhadap `duration_sec` ($Y$).

Pengujian dilakukan pada **keseluruhan dataset ($N = 120$)** dan **terpisah per workload ($n = 40$)** dengan $\\alpha = 0,05$. Pada `CPU Intensive`, `ram_increase_mib` memiliki varians nol (`0,0078 MiB`), sehingga korelasi tidak dapat dihitung."""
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
- **Gabungan ($N = 120$):** `cpu_percent_norm` berkorelasi negatif lemah dengan `duration_sec` ($r = -0,2731, p = 0,0025$; Spearman $\rho = -0,0605, p = 0,5114$), dan `ram_increase_mib` berkorelasi negatif lemah ($r = -0,3923, p = 9,36 \times 10^{-6}$; Spearman $\rho = -0,5472, p = 1,00 \times 10^{-10}$). Pola negatif pada data gabungan ini dipengaruhi oleh perbedaan karakteristik antar-workload (*Simpson's paradox*): *CPU Intensive* berdurasi paling lama dengan RAM konstan nol dan CPU ~5%, sedangkan *Memory Intensive* berdurasi paling singkat dengan RAM besar.
- **Per Workload:**
  - **CPU Intensive ($n = 40$):** `cpu_percent_norm` tidak berkorelasi signifikan dengan `duration_sec` ($r = 0,1694, p = 0,2961$; Spearman $\rho = -0,0300, p = 0,8541$), sedangkan korelasi RAM tidak dapat dihitung karena varians nol (`0,0078 MiB`).
  - **Memory Intensive ($n = 40$):** `ram_increase_mib` berkorelasi positif sangat kuat dengan `duration_sec` ($r = 0,9956, p = 9,88 \times 10^{-41}$; Spearman $\rho = 0,9474$), sedangkan `cpu_percent_norm` tidak signifikan ($r = -0,1128, p = 0,4881$).
  - **Mixed Workload ($n = 40$):** Baik `cpu_percent_norm` ($r = 0,5899, p = 6,19 \times 10^{-5}$, sedang) maupun `ram_increase_mib` ($r = 0,9259, p = 1,19 \times 10^{-17}$, sangat kuat) berkorelasi positif signifikan dengan `duration_sec`."""
    ),
    md_cell(
        """## 2. Analisis Regresi Linear Sederhana ($Y = a + bX$)
Model dibangun untuk **Model 1** (`cpu_percent_norm` $\\rightarrow$ `duration_sec`) dan **Model 2** (`ram_increase_mib` $\\rightarrow$ `duration_sec`) pada keseluruhan dataset serta per workload (kecuali Model 2 pada *CPU Intensive* karena `ram_increase_mib` konstan). Setiap model dievaluasi nilai $a$, $b$, $R^2$, $p$-value, RMSE residual, normalitas residual (Shapiro–Wilk), dan indikasi heteroskedastisitas (korelasi Spearman $|\\text{residual}|$ vs $\\hat{Y}$)."""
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
    md_cell(
        """## 3. Visualisasi Regresi Linear dan Diagnostik Residual
1. Garis regresi **Model 1** (`cpu_percent_norm` vs `duration_sec`) secara keseluruhan dan per workload.
2. Garis regresi **Model 2** (`ram_increase_mib` vs `duration_sec`) secara keseluruhan dan per workload (dengan `CPU Intensive` ditandai konstan).
3. Plot residual vs nilai prediksi untuk mengevaluasi linearitas dan heteroskedastisitas.
4. Ringkasan perbandingan koefisien korelasi Pearson ($r$) dan koefisien determinasi ($R^2$)."""
    ),
    code_cell(
        """# Visualisasi 1: Regresi Model 1 (CPU -> Durasi)
fig, axes = plt.subplots(1, 4, figsize=(16, 4.2))

# Panel gabungan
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
fig.savefig(FIG_DIR / "fig10_regresi_cpu_vs_duration_p15.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    code_cell(
        """# Visualisasi 2: Regresi Model 2 (RAM -> Durasi)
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
fig.savefig(FIG_DIR / "fig11_regresi_ram_vs_duration_p15.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    code_cell(
        """# Visualisasi 3: Diagnostik Residual (Residual vs Fitted) pada 4 model utama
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
fig.savefig(FIG_DIR / "fig12_residual_diagnostik_p15.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    code_cell(
        """# Visualisasi 4: Ringkasan perbandingan R^2 antar model
df_reg_valid = df_reg.dropna(subset=["r_squared"]).copy()
df_reg_valid["label"] = df_reg_valid["kelompok"].replace({"Keseluruhan (Gabungan)": "Gabungan"}) + "\\n" + df_reg_valid["model"].str.replace("Model 1 (CPU -> Durasi)", "CPU->Dur").str.replace("Model 2 (RAM -> Durasi)", "RAM->Dur")

fig, ax = plt.subplots(figsize=(11, 4.5))
colors = ["#1f77b4" if "CPU" in m else "#ff7f0e" for m in df_reg_valid["model"]]
bars = ax.bar(df_reg_valid["label"], df_reg_valid["r_squared"], color=colors, edgecolor="black", alpha=0.85)
for bar, r2 in zip(bars, df_reg_valid["r_squared"]):
    ax.text(bar.get_x() + bar.get_width() / 2, r2 + 0.02, f"{r2:.4f}", ha="center", va="bottom", fontsize=9)
ax.set_ylim(0, 1.12)
ax.set_ylabel("Koefisien Determinasi (R²)")
ax.set_title("Perbandingan R² Model Regresi Linear Sederhana (Gabungan vs Terkelompok)", fontsize=12, fontweight="bold")
fig.tight_layout()
fig.savefig(FIG_DIR / "fig13_ringkasan_r2_p15.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        r"""## 4. Evaluasi Residual, Keterbatasan Model, dan Kesimpulan Akhir
1. **Model Gabungan ($N = 120$):** Memiliki $R^2$ rendah ($0,0746$ untuk CPU dan $0,1539$ untuk RAM) dengan residual tidak normal ($p < 0,0001$) dan heteroskedastis ($p \le 10^{-6}$) akibat penggabungan tiga jenis workload yang berbeda secara struktural.
2. **Memory Intensive ($n = 40$):**
   - `Model 1 (CPU -> Durasi)` tidak signifikan ($R^2 = 0,0127, p = 0,4881$) karena CPU relatif stabil di ~1 core.
   - `Model 2 (RAM -> Durasi)` sangat kuat ($Y = 0,0349 + 0,0093X$, $R^2 = 0,9913, p = 9,88 \times 10^{-41}$, RMSE $= 0,0599$ detik), namun residual masih menunjukkan penyimpangan normalitas ($p = 0,0048$) dan indikasi heteroskedastisitas ringan ($p = 0,0454$).
3. **Mixed Workload ($n = 40$):**
   - `Model 1 (CPU -> Durasi)` menjelaskan $34,79\%$ variasi ($Y = -11,8454 + 0,8380X, p = 6,19 \times 10^{-5}$), dengan residual tidak normal ($p = 0,0058$) dan heteroskedastis ($p = 0,0289$).
   - `Model 2 (RAM -> Durasi)` memiliki $R^2 = 0,8573$ ($Y = -1,0840 + 0,1386X, p = 1,19 \times 10^{-17}$), tetapi plot residual menunjukkan **lengkungan non-linear** serta heteroskedastisitas ($p = 10^{-6}$) karena pertumbuhan waktu perkalian matriks lebih cepat daripada pertumbuhan memori matriks ($O(N^3)$ vs $O(N^2)$).
4. **CPU Intensive ($n = 40$):**
   - `Model 2 (RAM -> Durasi)` **tidak dapat dibangun** karena `ram_increase_mib` konstan (`0,0078 MiB`).
   - `Model 1 (CPU -> Durasi)` tidak signifikan ($R^2 = 0,0287, p = 0,2961$, RMSE $= 3,4629$ detik) karena CPU tetap jenuh di ~1 core di seluruh ukuran iterasi.

**Kesimpulan Akhir:** Hubungan antara penggunaan CPU dan RAM dengan waktu pemrosesan **sangat bergantung pada jenis beban komputasi**. Pemodelan gabungan mengaburkan pola spesifik tiap workload. Pada *Memory Intensive*, peningkatan RAM berasosiasi linear sangat kuat dengan waktu pemrosesan; pada *Mixed Workload*, peningkatan RAM dan CPU berasosiasi kuat namun dengan pola non-linear pada beban matriks besar; sedangkan pada *CPU Intensive*, waktu pemrosesan terutama mengikuti ukuran iterasi dengan penggunaan CPU jenuh pada 1 core dan RAM konstan."""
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
                exec(compile(src, "<notebook_p15_cell>", "exec"), ns)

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

    print(f"Pertemuan 15 notebook executed and saved to: {NOTEBOOK_PATH}")


if __name__ == "__main__":
    main()
