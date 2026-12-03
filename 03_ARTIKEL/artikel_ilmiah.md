# Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python

**Kelompok 5**  
Program Studi Teknik Informatika — Mata Kuliah Probabilitas dan Statistika (INF12107)

---

## Abstrak
Penelitian ini menganalisis karakteristik penggunaan sumber daya CPU, peningkatan RAM, dan waktu pemrosesan serta hubungannya pada tiga jenis beban komputasi Python (*CPU Intensive*, *Memory Intensive*, dan *Mixed Workload*). Pengukuran empiris dilakukan secara langsung pada perangkat lokal (Windows 11, Intel Core i7-12700H, RAM 16 GB, Python 3.12.10) dengan isolasi *subprocess* untuk 120 percobaan (3 workload × 4 ukuran input × 10 ulangan). Analisis meliputi statistika deskriptif, *Exploratory Data Analysis* (EDA), uji distribusi, simulasi Monte Carlo, uji Kruskal–Wallis, korelasi Pearson (dengan pendamping Spearman), dan regresi linear sederhana. Hasil menunjukkan bahwa peningkatan ukuran input menghasilkan perbedaan waktu pemrosesan yang signifikan pada ketiga workload (Kruskal–Wallis $H = 36{,}5854, p_{\text{Holm}} = 1{,}69 \times 10^{-7}$). Analisis korelasi dan regresi memperlihatkan bahwa hubungan gabungan ($N = 120$) menghasilkan korelasi negatif semu akibat perbedaan karakteristik workload, sedangkan pada tingkat workload masing-masing, peningkatan RAM berasosiasi positif sangat kuat dengan durasi pada *Memory Intensive* ($r = 0{,}9956, R^2 = 0{,}9913, p = 9{,}88 \times 10^{-41}$) dan *Mixed Workload* ($r = 0{,}9259, R^2 = 0{,}8573, p = 1{,}19 \times 10^{-17}$), sementara CPU berkorelasi sedang pada *Mixed Workload* ($r = 0{,}5899, p = 6{,}19 \times 10^{-5}$).

**Kata Kunci:** *Computer System Performance*, CPU, RAM, Waktu Pemrosesan, Korelasi Pearson, Regresi Linear Sederhana, Python.

---

## 1. Pendahuluan
Kinerja eksekusi aplikasi berbasis Python sangat dipengaruhi oleh jenis beban komputasi yang dijalankan. Beban aritmetika murni (*CPU Intensive*), manipulasi struktur data berkapasitas besar di memori (*Memory Intensive*), dan komputasi matriks paralel (*Mixed Workload*) memiliki profil konsumsi CPU dan RAM yang berbeda. Menggabungkan seluruh jenis beban dalam satu analisis tanpa pengelompokan berisiko menghasilkan interpretasi yang menyesatkan. Penelitian ini bertujuan mengamati karakteristik penggunaan CPU, RAM, dan waktu pemrosesan pada ketiga beban tersebut serta menganalisis hubungannya secara empiris dan statistika.

## 2. Metode Penelitian
Pengukuran dilakukan secara lokal menggunakan Python `3.12.10` dengan pustaka `psutil` (`7.2.2`), `time.perf_counter()`, `numpy` (`2.4.4`), `pandas` (`3.0.6`), `scipy` (`1.18.1`), dan `threadpoolctl` (`3.8.0`). Setiap percobaan dijalankan dalam *subprocess* terpisah menggunakan mekanisme *handshake* `READY`/`DONE` untuk mengecualikan waktu *startup* dan *import* modul. Rancangan eksperimen terdiri atas:
- **CPU Intensive:** `25M`, `50M`, `75M`, `100M` iterasi aritmetika skalar.
- **Memory Intensive:** `8M`, `16M`, `24M`, `32M` elemen `float64` (`repeats=20`).
- **Mixed Workload:** Matriks `400×400`, `600×600`, `800×800`, `1000×1000` (`matmul_repeats=200`, `threadpoolctl(limits=4)`).

Setiap kombinasi diulang `10` kali sehingga diperoleh `120` observasi valid (`0` gagal). Variabel yang dianalisis meliputi `cpu_percent_norm` (% terhadap 20 *logical processors*), `ram_increase_mib` (peningkatan RSS dalam MiB), dan `duration_sec` (detik). Analisis dilakukan bertahap menggunakan uji Kruskal–Wallis ($\alpha = 0{,}05$) dengan *post-hoc* Mann–Whitney U (koreksi Holm), korelasi Pearson (dan Spearman pendamping), serta regresi linear sederhana ($Y = a + bX$) beserta diagnostik residual.

## 3. Hasil dan Pembahasan
Seluruh `120` observasi valid tanpa *missing values* maupun duplikasi. Pada *CPU Intensive*, CPU jenuh di ~1 *logical core* (`mean = 4,9645%`) dengan peningkatan RAM konstan (`0,0078 MiB`, varians nol) dan durasi rata-rata `7,3519` detik. Pada *Memory Intensive*, CPU juga di ~1 core (`mean = 4,9126%`) namun RAM meningkat tajam (`60,36–244,16 MiB`) dengan durasi singkat (`mean = 1,4592` detik). Pada *Mixed Workload*, pemanfaatan 4 *thread* BLAS menghasilkan CPU `16,8212%`, RAM `24,0487 MiB`, dan durasi `2,2499` detik.

Uji Kruskal–Wallis membuktikan perbedaan waktu pemrosesan yang signifikan antarukuran input di ketiga workload ($H = 36{,}5854, p_{\text{Holm}} = 1{,}69 \times 10^{-7}$; seluruh `18` pasangan *post-hoc* signifikan dengan $p_{\text{adj}} = 0{,}0011$).

Pada analisis korelasi dan regresi linear sederhana, data gabungan ($N = 120$) menunjukkan korelasi negatif lemah ($r_{\text{CPU}} = -0{,}2731, R^2 = 0{,}0746$; $r_{\text{RAM}} = -0{,}3923, R^2 = 0{,}1539$) akibat perbedaan karakteristik antar-workload (*Simpson's paradox*). Ketika dianalisis per workload:
- **Memory Intensive:** `ram_increase_mib` berkorelasi positif sangat kuat dengan `duration_sec` ($r = 0{,}9956, R^2 = 0{,}9913, Y = 0{,}0349 + 0{,}0093X, p = 9{,}88 \times 10^{-41}$), sedangkan `cpu_percent_norm` tidak signifikan ($r = -0{,}1128, p = 0{,}4881$).
- **Mixed Workload:** Baik `ram_increase_mib` ($r = 0{,}9259, R^2 = 0{,}8573, Y = -1{,}0840 + 0{,}1386X, p = 1{,}19 \times 10^{-17}$) maupun `cpu_percent_norm` ($r = 0{,}5899, R^2 = 0{,}3479, Y = -11{,}8454 + 0{,}8380X, p = 6{,}19 \times 10^{-5}$) berkorelasi positif signifikan, namun diagnostik residual mengindikasikan pola non-linear dan heteroskedastisitas pada matriks besar.
- **CPU Intensive:** Korelasi dan regresi RAM tidak dapat dibangun karena varians nol, sedangkan CPU terhadap durasi tidak signifikan ($r = 0{,}1694, R^2 = 0{,}0287, p = 0{,}2961$).

## 4. Kesimpulan
Hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan sangat bergantung pada jenis beban komputasi. Peningkatan RAM merupakan prediktor linear yang sangat kuat pada *Memory Intensive* dan berasosiasi kuat (dengan indikasi non-linearitas) pada *Mixed Workload*, sementara pada *CPU Intensive* waktu pemrosesan terutama ditentukan oleh jumlah iterasi ketika CPU jenuh pada satu core.

## Daftar Pustaka
1. Walpole, R. E., Myers, R. H., Myers, S. L., & Ye, K. (2012). *Probability & Statistics for Engineers & Scientists* (9th ed.). Pearson.
2. Montgomery, D. C., & Runger, G. C. (2014). *Applied Statistics and Probability for Engineers* (6th ed.). Wiley.
3. Harris, C. R., et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362.
4. Virtanen, P., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods*, 17, 261–272.
5. McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56–61.
6. Rodola, G. *psutil: Cross-platform lib for process and system monitoring in Python*. https://psutil.readthedocs.io/
