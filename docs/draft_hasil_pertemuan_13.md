# Draft Awal Bagian Hasil Penelitian — Pertemuan 13 (Exploratory Data Analysis)

**Judul Penelitian:**  
Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python

**Kelompok:** 5  
**Mata Kuliah:** Probabilitas dan Statistika (INF12107)  
**Sumber Dataset:** `01_DATASET/dataset_cleaned.csv` ($N = 120$ observasi valid: 3 jenis workload × 4 ukuran input × 10 ulangan).

---

## 1. Gambaran Umum Eksplorasi Awal
Pemeriksaan ulang terhadap `01_DATASET/dataset_cleaned.csv` memastikan seluruh `120` observasi (`17` kolom) berada dalam kondisi lengkap tanpa *missing values* pada kolom pengukuran, tanpa duplikasi baris maupun kunci `(workload_type, input_size, repetition)`, dan setiap kombinasi workload serta ukuran input memiliki tepat `10` ulangan valid.

## 2. Karakteristik Distribusi per Jenis Workload

### A. Penggunaan CPU Ternormalisasi (`cpu_percent_norm`)
Berdasarkan histogram distribusi (`docs/figures_p13/fig1_distribusi_cpu_norm.png`):
- **CPU Intensive ($n = 40$):** Terkonsentrasi sempit pada rentang `4,7881% – 5,0496%` (mean `4,9645%`, median `4,9762%`). Nilai ini merepresentasikan pemanfaatan penuh ~1 *logical core* dari 20 *logical processors* yang tersedia.
- **Memory Intensive ($n = 40$):** Menunjukkan konsentrasi serupa pada rentang `4,6240% – 5,2265%` (mean `4,9126%`, median `4,9161%`), namun dengan sebaran sedikit lebih lebar dibanding *CPU Intensive*.
- **Mixed Workload ($n = 40$):** Berada pada tingkat yang jauh lebih tinggi dan menyebar di rentang `13,5119% – 18,4417%` (mean `16,8212%`, median `16,9687%`), mencerminkan pemanfaatan 4 *thread* BLAS melalui `threadpoolctl(limits=4)`.

### B. Peningkatan Penggunaan RAM (`ram_increase_mib`)
Berdasarkan histogram distribusi (`docs/figures_p13/fig2_distribusi_ram_increase.png`):
- **CPU Intensive ($n = 40$):** Bernilai konstan di **`0,0078 MiB`** (`std = 0,0000`), sehingga tidak membentuk sebaran atau rentang variasi karena proses aritmetika skalar tidak mengalokasikan struktur array besar di memori.
- **Memory Intensive ($n = 40$):** Terbagi ke dalam 4 kelompok terpisah di sekitar `~60,8`, `~121,8`, `~182,9`, dan `~244,0 MiB` (rentang keseluruhan `60,3555 – 244,1641 MiB`), sesuai dengan 4 variasi ukuran array `float64` (8–32 juta elemen).
- **Mixed Workload ($n = 40$):** Terkelompok pada 4 tingkat ukuran matriks (`~11,3`, `~17,9`, `~28,7`, dan `~38,3 MiB`; rentang `10,3867 – 38,2969 MiB`).

### C. Waktu Pemrosesan (`duration_sec`)
Berdasarkan histogram distribusi (`docs/figures_p13/fig3_distribusi_duration.png`):
- **CPU Intensive ($n = 40$):** Memiliki rentang durasi terpanjang (`2,8140 – 17,0142` detik; mean `7,3519` detik, median `7,0963` detik) dengan kecenderungan condong ke kanan (*right-skewed*) akibat adanya ulangan berukuran 100 juta yang berdurasi lebih lama.
- **Memory Intensive ($n = 40$):** Memiliki rentang durasi paling singkat (`0,5333 – 2,4707` detik; mean `1,4592` detik, median `1,4637` detik) dan tersebar relatif merata mengikuti 4 ukuran array.
- **Mixed Workload ($n = 40$):** Sebagian besar observasi berada pada `0,6068 – 2,3797` detik (matriks `400–800`), sedangkan matriks `1000×1000` membentuk kelompok terpisah pada `3,9069 – 5,8668` detik (cenderung *right-skewed*).

---

## 3. Hasil Identifikasi Outlier (Boxplot & Metode IQR)
Identifikasi dilakukan per jenis workload menggunakan batas `Q1 - 1,5 × IQR` dan `Q3 + 1,5 × IQR` (`docs/figures_p13/fig4_boxplot_outlier.png`, `docs/outlier_iqr_summary_p13.csv`, `docs/outlier_observations_p13.csv`):

| Workload | Variabel | Q1 | Q3 | IQR | Batas Bawah | Batas Atas | Jumlah Outlier | Catatan |
|---|---|---:|---:|---:|---:|---:|---:|---|
| CPU Intensive | `cpu_percent_norm` | 4,9327 | 5,0137 | 0,0810 | 4,8112 | 5,1353 | 2 | Normal |
| CPU Intensive | `ram_increase_mib` | 0,0078 | 0,0078 | 0,0000 | 0,0078 | 0,0078 | 0 | Variasi nol (konstan) |
| CPU Intensive | `duration_sec` | 4,9852 | 9,5237 | 4,5385 | -1,8226 | 16,3314 | 1 | Normal |
| Memory Intensive | `cpu_percent_norm` | 4,8506 | 4,9821 | 0,1315 | 4,6533 | 5,1794 | 2 | Normal |
| Memory Intensive | `ram_increase_mib` | 105,9326 | 198,2851 | 92,3525 | -32,5962 | 336,8140 | 0 | Normal |
| Memory Intensive | `duration_sec` | 1,0258 | 1,9798 | 0,9540 | -0,4052 | 3,4108 | 0 | Normal |
| Mixed Workload | `cpu_percent_norm` | 16,2010 | 17,6764 | 1,4753 | 13,9880 | 19,8894 | 1 | Normal |
| Mixed Workload | `ram_increase_mib` | 16,2998 | 31,1719 | 14,8720 | -6,0082 | 53,4799 | 0 | Normal |
| Mixed Workload | `duration_sec` | 0,8748 | 2,7615 | 1,8867 | -1,9552 | 5,5915 | 1 | Normal |

Total teridentifikasi **`7` observasi** di luar batas `1,5 × IQR`:
1. `CPU Intensive` (`25.000.000`, rep `7` & `10`) pada `cpu_percent_norm`: `4,8098%` dan `4,7881%` (sedikit di bawah batas `4,8112%` karena IQR yang sangat sempit `0,0810%`).
2. `CPU Intensive` (`100.000.000`, rep `10`) pada `duration_sec`: `17,0142` detik (di atas batas `16,3314` detik).
3. `Memory Intensive` (`8.000.000`, rep `1` & `2`) pada `cpu_percent_norm`: `4,6240%` (bawah) dan `5,2265%` (atas) akibat durasi eksekusi yang singkat (`~0,5–0,7` detik) sehingga jumlah sampel pemantauan relatif lebih sedikit.
4. `Mixed Workload` (`600`, rep `4`) pada `cpu_percent_norm`: `13,5119%` (bawah batas `13,9880%`).
5. `Mixed Workload` (`1000`, rep `2`) pada `duration_sec`: `5,8668` detik (atas batas `5,5915` detik).

Seluruh 7 observasi tersebut merupakan hasil pengukuran yang sah (`status = success`) dan mencerminkan fluktuasi alami penjadwalan CPU/OS pada eksekusi nyata, sehingga **tidak dihapus** dari dataset.

---

## 4. Pola Hubungan Antarvariabel (Visualisasi Scatter Plot)
1. **`cpu_percent_norm` vs `duration_sec` (`fig5_scatter_cpu_vs_duration.png`):** Terlihat dua klaster utama yang dipisahkan oleh karakteristik *threading* workload (`~5%` untuk *single-thread* CPU/Memory Intensive vs `~13,5%–18,4%` untuk *4-thread* Mixed Workload). Pada *CPU Intensive*, durasi meningkat lebar meski persentase CPU nyaris konstan.
2. **`ram_increase_mib` vs `duration_sec` (`fig6_scatter_ram_vs_duration.png`):** *CPU Intensive* membentuk garis vertikal konstan di `0,0078 MiB`. Sementara itu, pada *Memory Intensive* dan *Mixed Workload*, peningkatan RAM cenderung berjalan seiring dengan peningkatan waktu pemrosesan pada skala masing-masing.
3. **`input_size` vs `duration_sec` terpisah per workload (`fig7_input_vs_duration_per_workload.png`):** Ketiga workload menunjukkan peningkatan rata-rata waktu pemrosesan seiring bertambahnya ukuran input. *CPU Intensive* dan *Memory Intensive* menunjukkan pola pertumbuhan yang relatif mendekati proporsional, sedangkan *Mixed Workload* menunjukkan kenaikan yang lebih curam pada dimensi matriks terbesar (`800` ke `1000`).

---

## 5. Keterbatasan Hasil Eksplorasi (Pertemuan 13)
1. Analisis pada tahap ini bersifat eksploratif-visual; belum dilakukan pengujian signifikansi statistik, simulasi probabilitas, perhitungan korelasi Pearson, maupun pemodelan regresi linear.
2. Variabel `ram_increase_mib` pada `CPU Intensive` tidak memiliki variasi (`IQR = 0`), sehingga tidak dapat dianalisis hubungannya secara internal pada subkelompok tersebut.
3. Penggabungan ketiga workload dalam satu grafik tanpa pembeda kelompok berpotensi mencampurkan efek perbedaan arsitektur *threading* (*single-thread* vs *multi-thread*) dan skala memori.
