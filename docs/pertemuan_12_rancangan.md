# Dokumentasi Pertemuan 12 — Perencanaan & Identitas Penelitian

**Mata Kuliah:** Probabilitas dan Statistika (INF12107)  
**Kelompok:** 5  
**Subtema:** Computer System Performance  

## 1. Judul Penelitian
**Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python**

## 2. Latar Belakang Singkat
Aktivitas komputasi modern pada sistem komputer melibatkan beragam jenis beban kerja (*workload*), mulai dari pemrosesan aritmetika intensif, pengelolaan struktur data berukuran besar di memori, hingga kombinasi keduanya. Perbedaan karakteristik beban komputasi tersebut dapat menghasilkan pola penggunaan sumber daya komputer—khususnya CPU dan RAM—serta waktu pemrosesan yang berbeda-beda. Penelitian ini dilakukan melalui pengukuran empiris secara langsung menggunakan Python pada perangkat lokal untuk mengamati karakteristik masing-masing variabel dan menganalisis hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan dengan pendekatan probabilitas dan statistika.

## 3. Rumusan Masalah
1. Bagaimana karakteristik penggunaan CPU pada berbagai jenis beban komputasi?
2. Bagaimana karakteristik penggunaan RAM pada berbagai jenis beban komputasi?
3. Bagaimana karakteristik waktu pemrosesan pada berbagai jenis beban komputasi?
4. Bagaimana hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan pada berbagai jenis beban komputasi?

## 4. Tujuan Penelitian
1. Mengetahui karakteristik penggunaan CPU pada berbagai jenis beban komputasi.
2. Mengetahui karakteristik penggunaan RAM pada berbagai jenis beban komputasi.
3. Mengetahui karakteristik waktu pemrosesan pada berbagai jenis beban komputasi.
4. Menganalisis hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan pada berbagai jenis beban komputasi.

## 5. Definisi Operasional Variabel
| Variabel | Peran | Satuan | Definisi & Metode Pengukuran |
|---|---|---|---|
| `cpu_percent_raw` | Variabel Independen ($X_{1,\text{raw}}$) | % | Rata-rata penggunaan CPU oleh proses Python selama eksekusi beban uji menggunakan `psutil.Process().cpu_percent()`. Pada Windows/psutil, nilai `100%` merepresentasikan utilisasi penuh 1 *logical processor* (rentang teoretis `0%` hingga `N_logical * 100%`, yaitu `2000%` pada 20 *logical processors*). |
| `cpu_percent_norm` | Variabel Independen ($X_{1,\text{norm}}$) | % | Nilai `cpu_percent_raw` yang dinormalisasi terhadap total *logical processors* sistem (`cpu_percent_raw / 20`), sehingga berada pada skala `0%–100%` kapasitas CPU total perangkat. |
| `ram_increase_mib` | Variabel Independen ($X_2$) | MiB | Peningkatan penggunaan RAM fisik (*Resident Set Size* / `rss`) proses Python dari kondisi awal sebelum beban uji hingga nilai puncak selama eksekusi: `(ram_peak_bytes - ram_initial_bytes) / 1024**2`. |
| `ram_initial_mib`, `ram_mean_mib`, `ram_peak_mib` | Variabel Pendukung RAM | MiB | Nilai RSS awal sebelum beban uji, rata-rata RSS selama pemantauan, dan RSS puncak selama beban uji (dalam MiB = bytes / $1024^2$). |
| `duration_sec` | Variabel Dependen ($Y$) | detik | Durasi penyelesaian proses beban komputasi yang diukur menggunakan `time.perf_counter()`. |
| `workload_type` | Variabel Pengelompokan | Kategorik | Jenis beban komputasi: `CPU Intensive`, `Memory Intensive`, dan `Mixed Workload`. |
| `input_size` | Faktor Eksperimen | Numerik | Ukuran input yang disesuaikan dengan masing-masing jenis beban komputasi. |
| `repetition` | Identitas Percobaan | Bilangan bulat | Nomor pengulangan untuk setiap kombinasi `workload_type` dan `input_size`. |
| `sample_count` | Indikator Kualitas Pengukuran | Sampel | Jumlah sampel pemantauan `psutil` yang tercatat selama satu percobaan berlangsung. |

### Perbedaan `cpu_percent_raw` dan `cpu_percent_norm`
- **`cpu_percent_raw`** mengukur seberapa besar *logical core* yang digunakan oleh proses Python relatif terhadap 1 *logical core*. Jika proses *single-threaded* menggunakan 1 core penuh, nilainya sekitar `100%`. Jika proses *multi-threaded* (misalnya BLAS pada NumPy) menggunakan 4 core penuh secara bersamaan, nilainya sekitar `400%`. Nilai ini berguna untuk melihat intensitas kerja *thread* proses Python secara langsung.
- **`cpu_percent_norm`** membagi `cpu_percent_raw` dengan jumlah total *logical processors* pada perangkat (`20` pada Intel Core i7-12700H), sehingga `100%` berarti seluruh kapasitas *logical CPU* perangkat terpakai penuh. Nilai ini berguna untuk membandingkan proporsi beban proses Python terhadap kapasitas total CPU sistem secara seragam.
