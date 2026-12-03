# LAPORAN AKHIR PROJECT MATA KULIAH PROBABILITAS DAN STATISTIKA (INF12107)

**Judul Penelitian:**  
Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python

**Subtema:** Computer System Performance  
**Kelompok:** 5  
**Program Studi:** Teknik Informatika  

---

## BAB I — PENDAHULUAN

### 1.1 Latar Belakang
Kinerja sistem komputer dalam mengeksekusi program sangat dipengaruhi oleh karakteristik beban komputasi (*workload*) dan alokasi sumber daya perangkat keras, terutama *Central Processing Unit* (CPU) dan *Random Access Memory* (RAM). Beban yang berfokus pada perhitungan aritmetika (*CPU Intensive*), pengolahan data berkapasitas besar di memori (*Memory Intensive*), maupun gabungan keduanya (*Mixed Workload*) dapat menunjukkan pola utilisasi CPU, peningkatan RAM, dan waktu pemrosesan yang berbeda-beda. Untuk memahami karakteristik serta hubungan antarvariabel tersebut secara objektif, diperlukan pengukuran empiris secara langsung yang kemudian dianalisis menggunakan pendekatan probabilitas dan statistika.

### 1.2 Rumusan Masalah
1. Bagaimana karakteristik penggunaan CPU pada berbagai jenis beban komputasi?
2. Bagaimana karakteristik penggunaan RAM pada berbagai jenis beban komputasi?
3. Bagaimana karakteristik waktu pemrosesan pada berbagai jenis beban komputasi?
4. Bagaimana hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan pada berbagai jenis beban komputasi?

### 1.3 Tujuan Penelitian
1. Mengetahui karakteristik penggunaan CPU pada berbagai jenis beban komputasi.
2. Mengetahui karakteristik penggunaan RAM pada berbagai jenis beban komputasi.
3. Mengetahui karakteristik waktu pemrosesan pada berbagai jenis beban komputasi.
4. Menganalisis hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan pada berbagai jenis beban komputasi.

### 1.4 Manfaat Penelitian
Penelitian ini memberikan gambaran empiris mengenai perilaku konsumsi sumber daya CPU dan RAM pada berbagai jenis beban komputasi Python serta menjadi contoh penerapan metode statistika deskriptif, eksplorasi data, simulasi probabilitas, inferensi statistik, korelasi Pearson, dan regresi linear sederhana pada permasalahan *Computer System Performance*.

---

## BAB II — TINJAUAN PUSTAKA

### 2.1 Konsep Performa Komputer: CPU, RAM, dan Waktu Pemrosesan
Performa eksekusi program diukur melalui waktu penyelesaian (*wall-clock duration*), utilisasi CPU proses, dan penggunaan memori fisik (*Resident Set Size* / RSS). Pada proses *single-threaded* di Python, eksekusi cenderung memanfaatkan 1 *logical processor*, sedangkan pustaka numerik seperti NumPy dengan backend BLAS dapat memanfaatkan beberapa *thread* secara paralel.

### 2.2 Statistika Deskriptif dan Eksplorasi Data (EDA)
Statistika deskriptif (mean, median, varians, standar deviasi, kuartil, minimum, maksimum, rentang) merangkum pemusatan dan penyebaran data, sedangkan EDA menggunakan histogram, *boxplot* (metode *Interquartile Range* / IQR: $Q_1 - 1{,}5 \cdot \text{IQR}$ dan $Q_3 + 1{,}5 \cdot \text{IQR}$), dan *scatter plot* untuk mengamati bentuk distribusi, *outlier*, dan pola hubungan awal.

### 2.3 Distribusi Probabilitas, Simulasi Monte Carlo, dan Estimasi Parameter
Distribusi Normal $\mathcal{N}(\mu, \sigma^2)$ dan Eksponensial $\text{Exp}(\lambda)$ merupakan model kontinu yang umum dievaluasi pada data pengukuran performa. Parameter diestimasi menggunakan *Maximum Likelihood Estimation* (MLE) serta interval kepercayaan berbasis distribusi-$t$. Simulasi Monte Carlo memanfaatkan pembangkitan bilangan acak berdasarkan parameter empiris untuk mengevaluasi peluang kejadian ekstrem (misalnya melampaui persentil ke-90).

### 2.4 Pengujian Hipotesis
Apabila asumsi parametrik (normalitas residual dan homogenitas varians) tidak terpenuhi untuk membandingkan lebih dari dua kelompok independen, digunakan uji non-parametrik Kruskal–Wallis diikuti uji *post-hoc* Mann–Whitney U dengan koreksi perbandingan berganda Holm–Bonferroni.

### 2.5 Korelasi Pearson dan Regresi Linear Sederhana
Koefisien korelasi Pearson ($r$) mengukur arah dan kekuatan hubungan linear dua variabel kontinu, sedangkan regresi linear sederhana memodelkan hubungan melalui persamaan $Y = a + bX$ dengan koefisien determinasi $R^2$ yang menunjukkan proporsi variasi $Y$ yang dijelaskan oleh $X$. Apabila asumsi linearitas atau normalitas tidak terpenuhi, korelasi peringkat Spearman digunakan sebagai pendamping.

---

## BAB III — METODOLOGI PENELITIAN

### 3.1 Jenis Penelitian dan Lingkungan Pengujian
Penelitian ini menggunakan pendekatan kuantitatif eksperimental berbasis pengukuran empiris langsung pada perangkat lokal:
- **Sistem Operasi:** Windows 11 64-bit (`Windows-11-10.0.26200-SP0`)
- **Prosesor:** Intel Core i7-12700H (`14` *physical cores*, `20` *logical processors*)
- **RAM:** 16 GB (`15,63 GiB` total)
- **Python & Pustaka:** Python `3.12.10`, `numpy 2.4.4`, `pandas 3.0.6`, `matplotlib 3.11.2`, `scipy 1.18.1`, `psutil 7.2.2`, `threadpoolctl 3.8.0`.

### 3.2 Variabel Penelitian
- `cpu_percent_raw` (%): Rata-rata penggunaan CPU proses anak oleh `psutil` (100% = 1 *logical core*).
- `cpu_percent_norm` (%): `cpu_percent_raw / 20`, merepresentasikan proporsi terhadap kapasitas total 20 *logical processors*.
- `ram_increase_mib` (MiB): Peningkatan RSS proses anak dari kondisi awal hingga puncak dalam satuan MiB ($\text{bytes} / 1024^2$).
- `duration_sec` (detik): Waktu pemrosesan diukur menggunakan `time.perf_counter()`.

### 3.3 Rancangan Eksperimen dan Prosedur Pengumpulan Data
Eksperimen terdiri atas `3` workload × `4` ukuran input × `10` pengulangan = **`120` percobaan**:
1. **CPU Intensive:** Perhitungan aritmetika Python (`25M`, `50M`, `75M`, `100M` iterasi).
2. **Memory Intensive:** Alokasi dan transformasi array NumPy `float64` (`8M`, `16M`, `24M`, `32M` elemen; `repeats=20`).
3. **Mixed Workload:** Perkalian dan operasi matriks NumPy (`400×400`, `600×600`, `800×800`, `1000×1000`; `matmul_repeats=200`; `threadpoolctl(limits=4)`).

Setiap percobaan dijalankan dalam *subprocess* terpisah (`scripts/workload_worker.py`) dengan mekanisme *handshake* `READY`/`DONE` agar waktu *startup* dan *import* modul tidak masuk ke pengukuran, disertai jeda 1 detik antarpercobaan dan pemantauan batas aman RAM sistem (`>= 1024 MiB`).

### 3.4 Pembersihan Data dan Tahapan Analisis
Dataset mentah (`01_DATASET/dataset_original.csv`) diaudit pada Pertemuan 12 (`02_NOTEBOOK/analisis_probstat.ipynb`), dilanjutkan EDA pada Pertemuan 13 (`analisis_probstat_p13.ipynb`), simulasi dan inferensi pada Pertemuan 14 (`analisis_probstat_p14.ipynb`), serta korelasi Pearson dan regresi linear sederhana pada Pertemuan 15 (`analisis_probstat_p15.ipynb`).

---

## BAB IV — HASIL DAN PEMBAHASAN

### 4.1 Karakteristik Dataset dan Statistik Deskriptif (Pertemuan 12)
Seluruh `120` percobaan berstatus `success` (`0` gagal, `0` *missing values*, `0` duplikasi), sehingga seluruh `120` observasi dipertahankan di `01_DATASET/dataset_cleaned.csv`.

| Workload ($n = 40$) | Variabel | Mean | Median | Std. Dev | Min | Max |
|---|---|---:|---:|---:|---:|---:|
| **CPU Intensive** | `cpu_percent_norm` (%) | 4,9645 | 4,9762 | 0,0616 | 4,7881 | 5,0496 |
| **CPU Intensive** | `ram_increase_mib` (MiB) | 0,0078 | 0,0078 | 0,0000 | 0,0078 | 0,0078 |
| **CPU Intensive** | `duration_sec` (detik) | 7,3519 | 7,0963 | 3,5585 | 2,8140 | 17,0142 |
| **Memory Intensive** | `cpu_percent_norm` (%) | 4,9126 | 4,9161 | 0,1225 | 4,6240 | 5,2265 |
| **Memory Intensive** | `ram_increase_mib` (MiB) | 152,3780 | 152,2969 | 69,1609 | 60,3555 | 244,1641 |
| **Memory Intensive** | `duration_sec` (detik) | 1,4592 | 1,4637 | 0,6493 | 0,5333 | 2,4707 |
| **Mixed Workload** | `cpu_percent_norm` (%) | 16,8212 | 16,9687 | 1,0997 | 13,5119 | 18,4417 |
| **Mixed Workload** | `ram_increase_mib` (MiB) | 24,0487 | 22,8946 | 10,4345 | 10,3867 | 38,2969 |
| **Mixed Workload** | `duration_sec` (detik) | 2,2499 | 1,8869 | 1,5623 | 0,6068 | 5,8668 |

### 4.2 Hasil Eksplorasi dan Visualisasi Data (Pertemuan 13)
Histogram dan *scatter plot* memperlihatkan pemisahan klaster yang jelas: *CPU Intensive* dan *Memory Intensive* bekerja pada ~1 *logical core* (`~4,9%` ternormalisasi), sedangkan *Mixed Workload* pada ~3,4 *logical core* (`~16,8%`). Metode IQR per workload mendeteksi `7` *outlier* alami akibat fluktuasi penjadwalan OS/CPU (termasuk `17,0142s` pada *CPU Intensive* `100M` dan `5,8668s` pada *Mixed Workload* `1000×1000`); seluruhnya merupakan data sah dan tetap dipertahankan.

### 4.3 Distribusi, Estimasi Parameter, Simulasi, dan Uji Hipotesis (Pertemuan 14)
- **Distribusi:** `cpu_percent_norm` pada *Memory Intensive* konsisten dengan Normal (Shapiro–Wilk $W = 0,9712, p = 0,3933$), sedangkan *CPU Intensive* ($p = 0,0034$) dan *Mixed Workload* ($p = 0,0190$) menyimpang di ekor kiri. `ram_increase_mib` konstan pada *CPU Intensive* (`0,0078 MiB`) dan multimodal 4 klaster pada dua workload lainnya. Uji KS Eksponensial dengan *parametric bootstrap* 2.000 iterasi dan koreksi Monte Carlo $(b+1)/(B+1)$ menolak kesesuaian Eksponensial pada seluruh variabel kontinu ($p_{\text{boot}} = 0,0005 < 0,05$).
- **Estimasi Parameter & Simulasi ($N = 10.000$):** Rata-rata CPU ternormalisasi (CI 95%) adalah `4,9645%` `[4,9448; 4,9841]` (*CPU*), `4,9126%` `[4,8734; 4,9517]` (*Memory*), dan `16,8212%` `[16,4694; 17,1729]` (*Mixed*). Simulasi Normal pada beban puncak menghasilkan peluang melampaui P90 empiris sebesar `11,92%` (*Memory 32M*) dan `14,55%` (*Mixed 1000×1000*), namun mencapai `42,70%` pada *CPU Intensive (100M)* karena distribusi empirisnya tidak Normal (dipengaruhi nilai ekstrem `17,0142s`), sehingga hasil simulasi pada skenario tersebut tidak andal sebagai estimasi probabilitas.
- **Pengujian Hipotesis ($\alpha = 0,05$):** Karena asumsi normalitas residual tidak terpenuhi di ketiga workload (dan homogenitas varians gagal pada *Mixed Workload*), digunakan uji **Kruskal–Wallis**. Ketiga workload menolak $H_0$ ($H = 36,5854$, $p_{\text{Holm}} = 1,69 \times 10^{-7}$), dan seluruh `18` pasangan *post-hoc* Mann–Whitney U (koreksi Holm) berbeda signifikan ($p_{\text{adj}} = 0,0011$).

### 4.4 Analisis Korelasi Pearson (Pertemuan 15)

| Kelompok | Variabel X | $n$ | Pearson $r$ | $p$-value | Arah & Kekuatan | Spearman $\rho$ ($p$) |
|---|---|---:|---:|---:|---|---|
| Gabungan | `cpu_percent_norm` | 120 | -0,2731 | 0,0025 | Negatif Lemah | -0,0605 (0,5114) |
| Gabungan | `ram_increase_mib` | 120 | -0,3923 | $9{,}36 \times 10^{-6}$ | Negatif Lemah | -0,5472 ($1{,}00 \times 10^{-10}$) |
| CPU Intensive | `cpu_percent_norm` | 40 | 0,1694 | 0,2961 | Positif Sangat Lemah (Tidak Sig.) | -0,0300 (0,8541) |
| CPU Intensive | `ram_increase_mib` | 40 | — | — | Tidak dapat dihitung (varians nol) | — |
| Memory Intensive | `cpu_percent_norm` | 40 | -0,1128 | 0,4881 | Negatif Sangat Lemah (Tidak Sig.) | -0,1447 (0,3732) |
| Memory Intensive | `ram_increase_mib` | 40 | 0,9956 | $9{,}88 \times 10^{-41}$ | Positif Sangat Kuat | 0,9474 ($2{,}13 \times 10^{-20}$) |
| Mixed Workload | `cpu_percent_norm` | 40 | 0,5899 | $6{,}19 \times 10^{-5}$ | Positif Sedang | 0,6749 ($1{,}79 \times 10^{-6}$) |
| Mixed Workload | `ram_increase_mib` | 40 | 0,9259 | $1{,}19 \times 10^{-17}$ | Positif Sangat Kuat | 0,9435 ($8{,}11 \times 10^{-20}$) |

### 4.5 Analisis Regresi Linear Sederhana (Pertemuan 15)

| Kelompok | Model | Persamaan ($Y = a + bX$) | $R^2$ | $p$-value | RMSE (s) | Catatan Diagnostik |
|---|---|---|---:|---:|---:|---|
| Gabungan | CPU $\rightarrow$ Durasi | $Y = 5{,}1721 - 0{,}1669X$ | 0,0746 | 0,0025 | 3,3137 | Residual non-normal & heteroskedastis |
| Gabungan | RAM $\rightarrow$ Durasi | $Y = 4{,}7076 - 0{,}0174X$ | 0,1539 | $9{,}36 \times 10^{-6}$ | 3,1685 | Residual non-normal & heteroskedastis |
| CPU Intensive | CPU $\rightarrow$ Durasi | $Y = -41{,}2578 + 9{,}7915X$ | 0,0287 | 0,2961 | 3,4629 | Tidak signifikan (CPU jenuh ~1 core) |
| CPU Intensive | RAM $\rightarrow$ Durasi | — | — | — | — | Tidak dibangun (RAM konstan) |
| Memory Intensive | CPU $\rightarrow$ Durasi | $Y = 4{,}3971 - 0{,}5980X$ | 0,0127 | 0,4881 | 0,6370 | Tidak signifikan |
| Memory Intensive | RAM $\rightarrow$ Durasi | $Y = 0{,}0349 + 0{,}0093X$ | 0,9913 | $9{,}88 \times 10^{-41}$ | 0,0599 | Sangat kuat; residual sedikit non-normal ($p=0,0048$) |
| Mixed Workload | CPU $\rightarrow$ Durasi | $Y = -11{,}8454 + 0{,}8380X$ | 0,3479 | $6{,}19 \times 10^{-5}$ | 1,2457 | Residual non-normal & heteroskedastis ($p=0,0289$) |
| Mixed Workload | RAM $\rightarrow$ Durasi | $Y = -1{,}0840 + 0{,}1386X$ | 0,8573 | $1{,}19 \times 10^{-17}$ | 0,5827 | Pola residual melengkung (non-linear) & heteroskedastis |

### 4.6 Pembahasan Menyeluruh
Hasil korelasi dan regresi menegaskan bahwa analisis gabungan ($N = 120$) menghasilkan arah hubungan negatif semu akibat efek pengelompokan (*Simpson's paradox*): *CPU Intensive* memiliki durasi terlama dengan RAM konstan nol, sedangkan *Memory Intensive* memiliki durasi tersingkat dengan RAM terbesar. Ketika dianalisis per workload, peningkatan RAM berasosiasi positif sangat kuat dengan waktu pemrosesan pada *Memory Intensive* ($R^2 = 0,9913$) dan *Mixed Workload* ($R^2 = 0,8573$, meski cenderung non-linear pada matriks besar). Sebaliknya, pada *CPU Intensive*, persentase CPU tidak bervariasi lebar karena menjenuhkan 1 *logical core*, sehingga durasi terutama mengikuti jumlah iterasi, bukan fluktuasi persentase CPU.

---

## BAB V — KESIMPULAN DAN SARAN

### 5.1 Kesimpulan
1. **Karakteristik CPU:** *CPU Intensive* (`4,96%`) dan *Memory Intensive* (`4,91%`) bekerja pada ~1 *logical core*, sedangkan *Mixed Workload* (`16,82%`) memanfaatkan beberapa *thread* BLAS (`threadpoolctl(limits=4)`).
2. **Karakteristik RAM:** *CPU Intensive* konstan di `0,0078 MiB`, *Memory Intensive* meningkat linear hingga `244,16 MiB`, dan *Mixed Workload* berada pada skala moderat (`10,39–38,30 MiB`).
3. **Karakteristik Waktu Pemrosesan:** Ketiga workload menunjukkan perbedaan durasi yang signifikan antarukuran input (Kruskal–Wallis $H = 36,5854, p_{\text{Holm}} = 1,69 \times 10^{-7}$).
4. **Hubungan CPU & RAM terhadap Durasi:** Hubungan sangat bergantung pada jenis workload; RAM berkorelasi positif sangat kuat dengan durasi pada *Memory Intensive* ($r = 0,9956$) dan *Mixed Workload* ($r = 0,9259$), CPU berkorelasi sedang pada *Mixed Workload* ($r = 0,5899$), sedangkan pada *CPU Intensive* korelasi CPU tidak signifikan dan korelasi RAM tidak dapat dihitung.

### 5.2 Keterbatasan dan Saran
Keterbatasan meliputi varians nol RAM pada *CPU Intensive*, adanya pola non-linear dan heteroskedastisitas pada regresi *Mixed Workload*, serta pengujian pada satu perangkat lokal. Penelitian selanjutnya disarankan mengeksplorasi regresi non-linear/polinomial untuk beban matriks dan memvariasikan jumlah *thread* pada beban CPU.

---

## DAFTAR PUSTAKA
1. Walpole, R. E., Myers, R. H., Myers, S. L., & Ye, K. (2012). *Probability & Statistics for Engineers & Scientists* (9th ed.). Pearson.
2. Montgomery, D. C., & Runger, G. C. (2014). *Applied Statistics and Probability for Engineers* (6th ed.). Wiley.
3. Harris, C. R., et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362.
4. Virtanen, P., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods*, 17, 261–272.
5. McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56–61.
6. Rodola, G. *psutil: Cross-platform lib for process and system monitoring in Python*. https://psutil.readthedocs.io/
