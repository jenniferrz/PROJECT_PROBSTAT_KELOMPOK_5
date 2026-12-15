================================================================================
PROJECT MINI RESEARCH — PROBABILITAS DAN STATISTIKA (INF12107)
================================================================================

Kelompok : 5
Subtema  : Computer System Performance
Judul    : Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan
           pada Berbagai Beban Komputasi Menggunakan Python

--------------------------------------------------------------------------------
1. STRUKTUR FOLDER DAN FILE UTAMA
--------------------------------------------------------------------------------
PROJECT_PROBSTAT_KELOMPOK_5/
├── 01_DATASET/
│   ├── dataset_original.csv        : Data mentah hasil 120 percobaan empiris
│   └── dataset_cleaned.csv         : Data bersih (120 observasi valid)
├── 02_NOTEBOOK/
│   └── analisis_probstat.ipynb     : Notebook lengkap Pertemuan 12–15
│                                     (Cleaning, Deskriptif, EDA, Distribusi,
│                                      Simulasi, Uji Hipotesis, Korelasi, Regresi)
├── 03_ARTIKEL/
│   ├── draft_artikel_ilmiah.docx   : Draft artikel ilmiah (format Word)
│   └── artikel_ilmiah.md           : Draft artikel ilmiah (format Markdown)
├── 04_LAPORAN/
│   ├── laporan_project.pdf         : Laporan akhir penelitian (format PDF)
│   └── laporan_akhir.md            : Laporan akhir penelitian (format Markdown)
├── 05_PRESENTASI/
│   ├── presentasi_kemajuan.pdf     : Slide presentasi kemajuan (Pertemuan 14)
│   └── presentasi_akhir.pdf        : Slide presentasi akhir (Pertemuan 15)
├── docs/                           : Dokumentasi, hasil pilot test, tabel CSV,
│                                     dan gambar visualisasi (PNG)
├── scripts/                        : Skrip eksperimen Python (isolasi subprocess)
└── README.txt                      : Informasi sumber data, library, dan panduan

--------------------------------------------------------------------------------
2. SUMBER DATA DAN LINGKUNGAN PENGUKURAN
--------------------------------------------------------------------------------
Dataset diperoleh melalui pengukuran empiris langsung pada perangkat lokal:
- Sistem Operasi : Windows 11 64-bit
- Prosesor       : Intel Core i7-12700H (14 physical cores / 20 logical CPUs)
- RAM            : 16 GB (15,63 GiB)
- Python         : 3.12.10

Rancangan eksperimen terdiri atas 120 percobaan (3 jenis workload x 4 ukuran
input x 10 pengulangan):
- CPU Intensive    : 25M, 50M, 75M, 100M iterasi aritmetika skalar Python
- Memory Intensive : 8M, 16M, 24M, 32M elemen array NumPy float64 (repeats=20)
- Mixed Workload   : Matriks 400x400, 600x600, 800x800, 1000x1000
                     (matmul_repeats=200, threadpoolctl limits=4)

Setiap percobaan dijalankan dalam subprocess terpisah menggunakan mekanisme
handshake READY/DONE agar waktu startup dan import modul tidak masuk ke dalam
durasi pemrosesan maupun pemantauan CPU dan RAM.

--------------------------------------------------------------------------------
3. LIBRARY PYTHON YANG DIBUTUHKAN
--------------------------------------------------------------------------------
Library utama untuk menjalankan analisis pada notebook:
- numpy         (>= 2.4)
- pandas        (>= 3.0)
- matplotlib    (>= 3.11)
- scipy         (>= 1.18)

Library tambahan untuk pengumpulan data dan pembuatan dokumen pendukung:
- psutil        (>= 7.2)
- threadpoolctl (>= 3.8)
- python-docx   (>= 1.2)
- python-pptx   (>= 1.0)

--------------------------------------------------------------------------------
4. PETUNJUK MENJALANKAN NOTEBOOK
--------------------------------------------------------------------------------
Notebook `02_NOTEBOOK/analisis_probstat.ipynb` menggunakan path relatif
(`../01_DATASET/` dan `../docs/`), sehingga direktori kerja (working directory)
saat menjalankan sel harus berada di dalam folder `02_NOTEBOOK/`.

A. Melalui VS Code (Direkomendasikan)
1) Buka folder utama proyek `PROJECT_PROBSTAT_KELOMPOK_5` di VS Code.
2) Buka file `02_NOTEBOOK/analisis_probstat.ipynb`.
3) Pilih kernel Python 3.12 (atau environment `.venv` jika tersedia) di pojok
   kanan atas editor notebook.
4) Klik tombol "Run All" (atau "Restart" lalu "Run All") agar seluruh 31 sel kode
   berjalan berurutan dari Pertemuan 12 sampai Pertemuan 15.

B. Melalui Terminal + Jupyter Notebook / JupyterLab
1) Buka terminal (PowerShell/Command Prompt) di folder proyek, lalu aktifkan
   environment Python yang sudah memiliki library pada bagian 3.
2) Masuk ke folder `02_NOTEBOOK/`:
   cd 02_NOTEBOOK
3) Jalankan Jupyter:
   jupyter notebook analisis_probstat.ipynb
4) Pada antarmuka browser Jupyter, buka menu:
   Kernel -> Restart & Run All

C. Melalui Google Colab (Jika Diunggah ke Google Drive)
1) Unggah folder `01_DATASET/`, `02_NOTEBOOK/`, dan `docs/` ke Google Drive
   dengan struktur sejajar yang sama.
2) Mount Google Drive di awal notebook, lalu arahkan working directory ke
   folder `02_NOTEBOOK/` menggunakan `os.chdir("/content/drive/MyDrive/.../02_NOTEBOOK")`
   sebelum menjalankan "Runtime -> Run all".

Hasil Eksekusi yang Diharapkan:
- Seluruh sel berjalan berurutan tanpa error (exit normal).
- Dataset terbaca lengkap sebanyak 120 observasi valid (0 missing, 0 duplikasi).
- Seluruh tabel statistik CSV dan 13 grafik PNG tersimpan di folder `docs/`,
  serta seluruh grafik dan tabel tampil langsung di dalam notebook.
================================================================================
