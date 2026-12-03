# Draft Awal Laporan Ilmiah — Pertemuan 12, 13, dan 14

**Judul Penelitian:**  
Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python

**Kelompok:** 5  
**Mata Kuliah:** Probabilitas dan Statistika (INF12107)  
**Subtema:** Computer System Performance  

---

## 1. Pengumpulan dan Karakteristik Dataset (Pertemuan 12)
Dataset diperoleh melalui pengukuran empiris langsung pada perangkat lokal (Windows 11 64-bit, Intel Core i7-12700H dengan 20 *logical processors*, RAM 16 GB, Python 3.12.10). Setiap percobaan dijalankan dalam *subprocess* terpisah menggunakan mekanisme *handshake* `READY`/`DONE` agar waktu *startup* dan *import* modul tidak masuk ke pengukuran, serta pengendalian *thread* BLAS (`threadpoolctl(limits=4)`) pada *Mixed Workload*.

Total terkumpul **`120` percobaan valid (`0` gagal)** yang terdiri dari 3 jenis workload (*CPU Intensive*, *Memory Intensive*, *Mixed Workload*), masing-masing 4 ukuran input dan 10 pengulangan (`01_DATASET/dataset_original.csv` dan `01_DATASET/dataset_cleaned.csv`). Tidak ditemukan *missing values* maupun duplikasi.

## 2. Statistik Deskriptif (Pertemuan 12)
Ringkasan statistik deskriptif per jenis workload ($n = 40$ per kelompok):

| Workload | Variabel | Mean | Median | Std. Dev | Min | Max |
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

## 3. Hasil Eksplorasi dan Visualisasi Data (Pertemuan 13)
- **Distribusi & Klaster:** *CPU Intensive* dan *Memory Intensive* beroperasi pada ~1 *logical core* (`~4,9%` ternormalisasi), sedangkan *Mixed Workload* beroperasi pada ~3,4 *logical core* (`~16,8%` ternormalisasi). Peningkatan RAM pada *CPU Intensive* konstan (`0,0078 MiB`), sedangkan pada *Memory Intensive* dan *Mixed Workload* terbagi ke dalam 4 klaster sesuai ukuran input.
- **Identifikasi Outlier (Metode IQR per Workload):** Terdeteksi **`7` observasi** di luar batas `1,5 × IQR` (masing-masing 2 pada `cpu_percent_norm` *CPU Intensive* & *Memory Intensive*, 1 pada `cpu_percent_norm` *Mixed Workload*, serta 1 pada `duration_sec` *CPU Intensive* `100M` = `17,0142s` dan *Mixed Workload* `1000` = `5,8668s`). Seluruhnya merupakan variasi alami eksekusi OS/CPU yang sah sehingga tetap dipertahankan.

## 4. Identifikasi Distribusi Probabilitas (Pertemuan 14)
Variabel `cpu_percent_norm`, `ram_increase_mib`, dan `duration_sec` bersifat **kontinu**, sehingga distribusi diskrit (**Poisson** dan **Binomial**) tidak sesuai. Hasil pemeriksaan kandidat kontinu (**Normal** dan **Eksponensial**) per workload:
- **`cpu_percent_norm`:** Pada *Memory Intensive* konsisten dengan distribusi Normal (Shapiro-Wilk $W = 0,9712, p = 0,3933$). Pada *CPU Intensive* ($W = 0,9084, p = 0,0034$) dan *Mixed Workload* ($W = 0,9322, p = 0,0190$) terdapat kemencengan kiri (*skewness* $-1,15$ dan $-1,02$) akibat nilai ekor bawah.
- **`ram_increase_mib`:** Pada *CPU Intensive* bervarians nol (`0,0078 MiB`) sehingga tidak dimodelkan; pada *Memory Intensive* dan *Mixed Workload* bersifat multimodal 4 klaster (ukuran input eksperimental) sehingga tidak cocok dengan Normal maupun Eksponensial tunggal ($p < 0,001$).
- **`duration_sec` (agregat workload):** Menyimpang dari Normal dan Eksponensial tunggal (*parametric bootstrap* KS 2.000 iterasi dengan koreksi Monte Carlo $(b + 1)/(B + 1)$, $p_{\text{boot}} = 0,0005 < 0,05$ pada ketiga workload) karena menggabungkan 4 ukuran input yang berbeda.

## 5. Estimasi Parameter (Pertemuan 14)
Estimasi dilakukan dengan metode **MLE** untuk distribusi Normal serta **Confidence Interval 95%** untuk mean menggunakan distribusi-$t$:

| Kelompok Data | Variabel | $n$ | $\hat{\mu}$ | $\hat{\sigma}_{\text{MLE}}$ | Std. Sampel ($s$) | CI 95% Mean |
|---|---|---:|---:|---:|---:|---|
| CPU Intensive | `cpu_percent_norm` (%) | 40 | 4,9645 | 0,0608 | 0,0616 | [4,9448 ; 4,9841] |
| Memory Intensive | `cpu_percent_norm` (%) | 40 | 4,9126 | 0,1210 | 0,1225 | [4,8734 ; 4,9517] |
| Mixed Workload | `cpu_percent_norm` (%) | 40 | 16,8212 | 1,0859 | 1,0997 | [16,4694 ; 17,1729] |
| CPU Intensive (100M) | `duration_sec` (detik) | 10 | 12,0723 | 1,6576 | 1,7472 | [10,8224 ; 13,3222] |
| Memory Intensive (32M) | `duration_sec` (detik) | 10 | 2,3156 | 0,0739 | 0,0779 | [2,2599 ; 2,3713] |
| Mixed Workload (1000×1000) | `duration_sec` (detik) | 10 | 4,6448 | 0,7468 | 0,7872 | [4,0817 ; 5,2080] |

## 6. Hasil Simulasi Probabilitas (Pertemuan 14)
Simulasi Monte Carlo ($N_{\text{sim}} = 10.000$) menggunakan parameter empiris menunjukkan kesesuaian erat antara peluang simulasi dan peluang teoretis `scipy.stats.norm.sf` untuk melampaui **persentil ke-90 empiris (P90)**:
- **CPU (`cpu_percent_norm`):** Peluang melampaui P90 empiris pada simulasi adalah `0,1522` (CPU Intensive, P90 = `5,0274%`), `0,1269` (Memory Intensive, P90 = `5,0581%`), dan `0,1745` (Mixed Workload, P90 = `17,8673%`), masing-masing dekat dengan nilai teoretis `0,1533`, `0,1174`, dan `0,1707`.
- **Durasi Beban Puncak (`duration_sec`):** Peluang melampaui P90 empiris adalah `0,4270` (CPU 100M, P90 = `12,3484s`, teoretis `0,4372`), `0,1192` (Memory 32M, P90 = `2,4050s`, teoretis `0,1256`), dan `0,1455` (Mixed 1000×1000, P90 = `5,4692s`, teoretis `0,1475`). **Catatan keterbatasan:** Pada `CPU Intensive (100M)`, peluang simulasi Normal sebesar `42,70%` terjadi karena distribusi data empiris tidak memenuhi asumsi Normal (terutama dipengaruhi nilai ekstrem `17,0142` detik yang menarik rata-rata mendekati P90), sehingga hasil simulasi pada skenario tersebut memiliki keterbatasan dan tidak boleh dianggap sebagai estimasi probabilitas yang andal.

## 7. Hasil Pengujian Hipotesis (Pertemuan 14)
Pengujian perbedaan `duration_sec` antar 4 ukuran input pada tiap workload ($\alpha = 0,05$):
- **Pemeriksaan Asumsi:** Normalitas residual (Shapiro-Wilk) tidak terpenuhi pada ketiga workload ($p = 2,63 \times 10^{-11}$ untuk CPU Intensive; $p = 0,0028$ untuk Memory Intensive; $p = 0,00059$ untuk Mixed Workload), dan homogenitas varians (Levene) tidak terpenuhi pada Mixed Workload ($p = 1,23 \times 10^{-8}$). Oleh karena itu digunakan uji non-parametrik **Kruskal–Wallis**.
- **Hasil Uji:** Ketiga workload menghasilkan statistik uji $H = 36,5854$, $p = 5,63 \times 10^{-8}$ ($p_{\text{Holm}} = 1,69 \times 10^{-7} < 0,05$). **$H_0$ ditolak** pada ketiga workload.
- **Uji Post-Hoc (Mann–Whitney U dengan koreksi Holm–Bonferroni):** Seluruh 6 pasangan ukuran input pada masing-masing workload berbeda signifikan ($p_{\text{adj}} = 0,0011 < 0,05$).

## 8. Pembahasan & Kesimpulan Sementara
Hasil pengujian membuktikan secara statistik bahwa peningkatan ukuran input menghasilkan perbedaan waktu pemrosesan yang signifikan pada seluruh jenis beban komputasi, dengan karakteristik penggunaan CPU dan RAM yang khas per workload. Tahap selanjutnya pada **Pertemuan 15** akan menganalisis hubungan linear menggunakan korelasi Pearson dan regresi linear sederhana, serta menyusun laporan akhir dan artikel ilmiah.
