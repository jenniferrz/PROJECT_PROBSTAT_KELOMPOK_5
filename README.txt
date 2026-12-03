PROJECT PROBABILITAS DAN STATISTIKA (INF12107) — KELOMPOK 5
Judul: Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan
       pada Berbagai Beban Komputasi Menggunakan Python
Subtema: Computer System Performance

1. STRUKTUR FOLDER
- 01_DATASET/
  - dataset_original.csv : Data mentah hasil 120 percobaan empiris lokal.
  - dataset_cleaned.csv  : Data bersih (120 observasi valid) untuk analisis.
- 02_NOTEBOOK/
  - analisis_probstat.ipynb     : Notebook Tahap 1 (Pertemuan 12 - Cleaning & Statistik Deskriptif).
  - analisis_probstat_p13.ipynb : Notebook Tahap 2 (Pertemuan 13 - EDA & Visualisasi).
  - analisis_probstat_p14.ipynb : Notebook Tahap 3 (Pertemuan 14 - Distribusi, Simulasi, Estimasi & Uji Hipotesis).
  - analisis_probstat_p15.ipynb : Notebook Tahap 4 (Pertemuan 15 - Korelasi Pearson, Regresi Linear & Kesimpulan).
- 03_ARTIKEL/
  - draft_artikel_ilmiah.docx : Draft artikel ilmiah (format Word).
  - artikel_ilmiah.md         : Draft artikel ilmiah (format Markdown).
- 04_LAPORAN/
  - laporan_project.pdf : Laporan akhir project (format PDF).
  - laporan_akhir.md    : Laporan akhir project lengkap (format Markdown).
- 05_PRESENTASI/
  - presentasi_kemajuan.pptx : Slide presentasi kemajuan (Pertemuan 14).
  - presentasi_akhir.pptx    : Slide presentasi akhir (Pertemuan 15).
- scripts/ : Skrip pengumpulan data (isolasi subprocess) dan pembangun notebook/dokumen.
- docs/    : Dokumentasi, hasil pilot test, tabel statistik/outlier/hipotesis/korelasi/regresi, dan gambar.

2. SUMBER DATA
Dataset diperoleh melalui pengukuran empiris langsung pada perangkat lokal
(Windows 11 64-bit, Intel Core i7-12700H, 16 GB RAM, Python 3.12.10) dengan
isolasi subprocess per percobaan dan pengendalian thread BLAS menggunakan threadpoolctl.

3. LIBRARY PYTHON YANG DIBUTUHKAN
- numpy (>= 2.4)
- pandas (>= 3.0)
- matplotlib (>= 3.11)
- scipy (>= 1.18)
- psutil (>= 7.2)
- threadpoolctl (>= 3.8)
- python-docx (>= 1.2)
- python-pptx (>= 1.0)

4. CARA MENJALANKAN NOTEBOOK
1) Pastikan berada di direktori kerja `02_NOTEBOOK/` (atau jalankan Jupyter / VS Code
   dengan working directory `02_NOTEBOOK/` karena notebook menggunakan path relatif `../01_DATASET/`).
2) Buka dan jalankan seluruh sel secara berurutan (Run All) pada:
   - `analisis_probstat.ipynb` (Pertemuan 12)
   - `analisis_probstat_p13.ipynb` (Pertemuan 13)
   - `analisis_probstat_p14.ipynb` (Pertemuan 14)
   - `analisis_probstat_p15.ipynb` (Pertemuan 15)
