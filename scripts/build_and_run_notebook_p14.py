"""Build and execute Stage 3 (Pertemuan 14) Jupyter Notebook for INF12107 Kelompok 5.

Generates 02_NOTEBOOK/analisis_probstat_p14.ipynb, executes all cells in order
from 02_NOTEBOOK/ working directory, captures stdout and matplotlib PNG outputs,
and exports parameter estimation, simulation, and hypothesis testing tables.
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
NOTEBOOK_PATH = NOTEBOOK_DIR / "analisis_probstat_p14.ipynb"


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
        r"""# Project Probabilitas dan Statistika (INF12107) — Kelompok 5
## Tahap 3 (Pertemuan 14): Distribusi Probabilitas, Simulasi, Estimasi Parameter, dan Pengujian Hipotesis

**Judul Penelitian:**  
Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python

**Subtema:** Computer System Performance  
**Sumber Data:** `../01_DATASET/dataset_cleaned.csv` ($N = 120$ observasi valid).  
**Ruang Lingkup Pertemuan 14:** Identifikasi distribusi probabilitas, estimasi parameter, simulasi probabilitas (NumPy & SciPy), serta pengujian hipotesis ($\alpha = 0,05$) dengan pemeriksaan asumsi. *(Tanpa korelasi Pearson atau regresi linear, yang merupakan materi Pertemuan 15.)*"""
    ),
    code_cell(
        """from pathlib import Path
from itertools import combinations
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 150)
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
FIG_DIR = DOCS_DIR / "figures_p14"
FIG_DIR.mkdir(parents=True, exist_ok=True)

WORKLOAD_ORDER = ["CPU Intensive", "Memory Intensive", "Mixed Workload"]
WORKLOAD_COLORS = {
    "CPU Intensive": "#1f77b4",
    "Memory Intensive": "#ff7f0e",
    "Mixed Workload": "#2ca02c",
}

df = pd.read_csv(DATA_PATH)
print(f"Dataset bersih dimuat: {df.shape[0]} baris x {df.shape[1]} kolom")
print("Distribusi observasi per workload:")
print(df["workload_type"].value_counts(sort=False))"""
    ),
    md_cell(
        """## 1. Identifikasi Distribusi Probabilitas
Variabel `cpu_percent_norm`, `ram_increase_mib`, dan `duration_sec` bersifat **kontinu** (bukan data cacah diskrit maupun jumlah keberhasilan uji Bernoulli), sehingga distribusi **Poisson** dan **Binomial** secara teoretis tidak sesuai. Kandidat distribusi kontinu yang diperiksa per jenis workload adalah **Normal** dan **Eksponensial** (khusus `duration_sec` yang bernilai positif).

Catatan khusus: `ram_increase_mib` pada `CPU Intensive` bernilai konstan (`0,0078 MiB`, varians nol), sehingga tidak layak dimodelkan sebagai distribusi probabilitas."""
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
print(df_dist.to_string(index=False))"""
    ),
    code_cell(
        """# Q-Q Plot Normal untuk cpu_percent_norm dan duration_sec per workload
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
fig.savefig(FIG_DIR / "fig8_qqplot_normal_p14.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        """**Interpretasi Pemeriksaan Distribusi:**
- **`cpu_percent_norm`:** Pada `Memory Intensive` ($p = 0,3933$), pola Q-Q plot konsisten dengan distribusi Normal. Pada `CPU Intensive` ($p = 0,0034$) dan `Mixed Workload` ($p = 0,0190$), terdapat deviasi ekor kiri akibat nilai ekor bawah dan perbedaan utilisasi thread pada matriks `400×400`.
- **`ram_increase_mib`:** Pada `CPU Intensive` konstan (`0,0078 MiB`), sedangkan pada `Memory Intensive` dan `Mixed Workload` berbentuk multimodal 4 klaster sesuai ukuran input sehingga tidak cocok dengan satu distribusi Normal/Eksponensial tunggal ($p < 0,001$).
- **`duration_sec`:** Pada level workload agregat, `duration_sec` menyimpang baik dari Normal maupun Eksponensial (*parametric bootstrap* KS $p < 0,05$) karena menggabungkan 4 tingkat ukuran input yang terpisah."""
    ),
    md_cell(
        """## 2. Estimasi Parameter
Estimasi parameter dilakukan menggunakan **Maximum Likelihood Estimation (MLE)** untuk distribusi Normal (`mu_hat`, `sigma_hat_mle`) serta statistik sampel (`mean`, `std_sample` dengan `ddof=1`, dan **Confidence Interval 95%** untuk mean menggunakan distribusi-$t$) pada `cpu_percent_norm` per workload dan `duration_sec` pada beban puncak masing-masing workload."""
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
print(df_est.to_string(index=False))"""
    ),
    md_cell(
        r"""## 3. Simulasi Probabilitas Menggunakan NumPy dan SciPy
Simulasi Monte Carlo ($N_{\text{sim}} = 10.000$ sampel acak per skenario dengan `numpy.random.default_rng(42)`) dijalankan menggunakan parameter empiris ($\hat{\mu}, s$) untuk:
1. Memodelkan sebaran teoretis **penggunaan CPU (`cpu_percent_norm`)** pada ketiga workload dan menghitung peluang melampaui **persentil ke-90 empiris (P90)** masing-masing workload.
2. Memodelkan sebaran **waktu pemrosesan (`duration_sec`)** pada kondisi beban puncak tiap workload (`100M`, `32M`, `1000×1000`) dan membandingkan peluang simulasi vs peluang teoretis `scipy.stats.norm.sf` untuk melampaui **P90 empiris**."""
    ),
    code_cell(
        """rng = np.random.default_rng(42)
N_SIM = 10_000
sim_rows = []
sim_store = {}

# Skenario 1: Simulasi CPU ternormalisasi per workload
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

# Skenario 2: Simulasi waktu pemrosesan pada beban input terbesar
for w, sz, label in peak_specs:
    emp = df.loc[(df["workload_type"] == w) & (df["input_size"] == sz), "duration_sec"].to_numpy(dtype=float)
    mu = float(np.mean(emp))
    sigma = float(np.std(emp, ddof=1))
    p90_emp = float(np.percentile(emp, 90))

    sim_vals = rng.normal(loc=mu, scale=sigma, size=N_SIM)
    sim_vals = np.clip(sim_vals, a_min=0.0, a_max=None)  # durasi fisik non-negatif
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
print("=== HASIL SIMULASI MONTE CARLO (N_SIM = 10.000) ===")
print(df_sim.to_string(index=False))"""
    ),
    code_cell(
        """# Visualisasi hasil simulasi vs data empiris dan kurva PDF teoretis SciPy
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
fig.savefig(FIG_DIR / "fig9_simulasi_probabilitas_p14.png", dpi=180, bbox_inches="tight")
plt.show()"""
    ),
    md_cell(
        """**Interpretasi & Catatan Keterbatasan Simulasi:**
- Pada `cpu_percent_norm` dan `Memory Intensive (32M)` (`duration_sec`), hasil simulasi Monte Carlo cukup dekat dengan peluang teoretis Normal (`~11,9%–17,5%` melampaui P90 empiris).
- Namun pada **`CPU Intensive (100M)`**, simulasi Normal menghasilkan peluang **`42,70%`** (teori `43,72%`) melampaui `P90 = 12,3484` detik. Hal ini terjadi karena distribusi data empiris `100M` **tidak memenuhi asumsi Normal** (condong kanan akibat satu nilai ekstrem `17,0142` detik yang menarik rata-rata ke `12,0723` detik, sangat dekat dengan P90). Oleh karena itu, hasil simulasi Normal pada `CPU Intensive (100M)` **memiliki keterbatasan dan tidak boleh dianggap sebagai estimasi probabilitas yang andal**."""
    ),
    md_cell(
        """## 4. Perumusan dan Pengujian Hipotesis ($\\alpha = 0,05$)
**Pertanyaan Pengujian:** Apakah terdapat perbedaan waktu pemrosesan (`duration_sec`) yang signifikan berdasarkan ukuran input pada masing-masing jenis workload?

- **$H_0$:** Tidak terdapat perbedaan waktu pemrosesan yang signifikan di antara keempat ukuran input pada workload yang diuji.
- **$H_1$:** Terdapat setidaknya satu ukuran input yang memiliki waktu pemrosesan berbeda secara signifikan.

Pemeriksaan asumsi dilakukan terlebih dahulu (Shapiro-Wilk pada residual kelompok dan uji Levene untuk homogenitas varians). Jika kedua asumsi terpenuhi ($p > 0,05$), digunakan **One-Way ANOVA**; jika salah satu atau keduanya tidak terpenuhi, digunakan **Kruskal–Wallis H-test**. Koreksi Holm–Bonferroni diterapkan untuk mengontrol kesalahan tipe I pada pengujian tiga workload sekaligus serta pada uji *post-hoc*."""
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

    # Asumsi 1: Normalitas residual kelompok
    residuals = np.concatenate([g - np.mean(g) for g in groups])
    sw_res_stat, sw_res_p = stats.shapiro(residuals)

    # Asumsi 2: Homogenitas varians (Levene)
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

# Uji post-hoc untuk setiap workload yang menolak H0
for row in hyp_rows:
    w = row["workload_type"]
    sub = df.loc[df["workload_type"] == w]
    sizes = sorted(sub["input_size"].unique())
    groups = {sz: sub.loc[sub["input_size"] == sz, "duration_sec"].to_numpy(dtype=float) for sz in sizes}

    if row["p_value"] >= ALPHA:
        continue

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
        """## 5. Kesimpulan Sementara Pertemuan 14
1. **Distribusi Probabilitas:** `cpu_percent_norm` pada `Memory Intensive` konsisten dengan Normal ($p = 0,3933$), sedangkan `CPU Intensive` ($p = 0,0034$) dan `Mixed Workload` ($p = 0,0190$) menyimpang di ekor kiri. `ram_increase_mib` bersifat konstan pada `CPU Intensive` dan multimodal pada dua workload lainnya. `duration_sec` agregat menyimpang dari Normal maupun Eksponensial (*parametric bootstrap* KS $p < 0,05$).
2. **Simulasi & Estimasi Parameter:** Simulasi Monte Carlo ($N = 10.000$) menghasilkan rata-rata dan simpangan baku yang dekat dengan parameter empiris, namun pada `CPU Intensive (100M)` peluang melampaui P90 mencapai `42,70%` akibat ketidakcocokan asumsi Normal (dipengaruhi nilai ekstrem `17,0142` detik), sehingga hasil tersebut memiliki keterbatasan dan tidak andal sebagai estimasi probabilitas.
3. **Pengujian Hipotesis:** Pada ketiga jenis workload, terdapat perbedaan waktu pemrosesan yang signifikan antar keempat ukuran input (`p < 0,001`, termasuk setelah koreksi Holm–Bonferroni), dan seluruh pasangan ukuran input berbeda secara signifikan pada uji *post-hoc*."""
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
                exec(compile(src, "<notebook_p14_cell>", "exec"), ns)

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

    print(f"Pertemuan 14 notebook executed and saved to: {NOTEBOOK_PATH}")


if __name__ == "__main__":
    main()
