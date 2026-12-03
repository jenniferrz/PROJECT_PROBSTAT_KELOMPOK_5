"""Generate progress presentation (05_PRESENTASI/presentasi_kemajuan.pptx) for Pertemuan 14."""

from __future__ import annotations

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PPTX = ROOT_DIR / "05_PRESENTASI" / "presentasi_kemajuan.pptx"
FIG13 = ROOT_DIR / "docs" / "figures_p13"
FIG14 = ROOT_DIR / "docs" / "figures_p14"

NAVY = RGBColor(0x16, 0x32, 0x5C)
BLUE = RGBColor(0x1F, 0x77, 0xB4)
DARK = RGBColor(0x22, 0x22, 0x22)
GRAY = RGBColor(0x55, 0x55, 0x55)
LIGHT_BG = RGBColor(0xF4, 0xF7, 0xFB)


def add_header(slide, title: str, subtitle: str = "") -> None:
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.28), Inches(12.2), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = NAVY
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(12.5)
        p2.font.color.rgb = GRAY


def add_bullets(slide, items: list[str], left=0.6, top=1.25, width=12.0, height=5.6, font_size=15) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, text in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"• {text}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = DARK
        p.space_after = Pt(8)


def add_notes(slide, notes: str) -> None:
    slide.notes_slide.notes_text_frame.text = notes


def add_table(slide, headers: list[str], rows: list[list[str]], left=0.55, top=1.3, width=12.2, height=3.8, font_size=11.5) -> None:
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    table = table_shape.table
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.font.bold = True
        p.font.size = Pt(font_size)
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.text = val
            if i % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = LIGHT_BG
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(font_size)
            p.font.color.rgb = DARK


def main() -> None:
    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Cover
    s1 = prs.slides.add_slide(blank)
    tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.7), Inches(11.5), Inches(4.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "PRESENTASI KEMAJUAN PROJECT (PERTEMUAN 14)"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = BLUE
    p2 = tf.add_paragraph()
    p2.text = "Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python"
    p2.font.size = Pt(28)
    p2.font.bold = True
    p2.font.color.rgb = NAVY
    p2.space_before = Pt(14)
    p3 = tf.add_paragraph()
    p3.text = "Kelompok 5 | Probabilitas dan Statistika (INF12107) | Subtema: Computer System Performance"
    p3.font.size = Pt(15)
    p3.font.color.rgb = GRAY
    p3.space_before = Pt(22)
    add_notes(s1, "Pembukaan: Perkenalan Kelompok 5, judul penelitian, dan fokus progres hingga Pertemuan 14.")

    # Slide 2: Latar Belakang, Rumusan Masalah & Tujuan
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Latar Belakang, Rumusan Masalah, dan Tujuan")
    add_bullets(s2, [
        "Latar Belakang: Beban komputasi berbeda menghasilkan pola penggunaan CPU, RAM, dan waktu pemrosesan yang berbeda.",
        "Rumusan Masalah 1–3: Bagaimana karakteristik CPU, RAM, dan waktu pemrosesan pada ketiga beban komputasi?",
        "Rumusan Masalah 4: Bagaimana hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan?",
        "Tujuan: Mengukur secara empiris, memodelkan secara probabilitas, dan menguji perbedaan performa secara statistika.",
    ], top=1.35, font_size=16)
    add_notes(s2, "Jelaskan singkat latar belakang dan 4 rumusan masalah yang selaras dengan tujuan penelitian.")

    # Slide 3: Dataset, Sumber Data & Variabel
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Dataset, Sumber Data, dan Variabel Penelitian", "Pengukuran empiris lokal pada Windows 11, Intel Core i7-12700H (20 logical cores), RAM 16 GB, Python 3.12.10")
    add_table(s3,
        ["Komponen", "Rincian"],
        [
            ["Jumlah Observasi", "120 percobaan valid (0 gagal): 3 workload × 4 ukuran input × 10 ulangan"],
            ["Workload & Ukuran", "CPU (25M–100M iterasi), Memory (8M–32M float64), Mixed (matriks 400–1000, 4 threads)"],
            ["Mekanisme Ukur", "Isolasi subprocess per percobaan (READY/DONE) + threadpoolctl(limits=4)"],
            ["Variabel X1 (CPU)", "cpu_percent_raw (%) & cpu_percent_norm (% terhadap 20 logical processors)"],
            ["Variabel X2 (RAM)", "ram_increase_mib (peningkatan RSS awal ke puncak dalam MiB)"],
            ["Variabel Y (Waktu)", "duration_sec (durasi eksekusi menggunakan time.perf_counter())"],
        ],
        top=1.35, height=4.5, font_size=13
    )
    add_notes(s3, "Tekankan bahwa seluruh 120 data berasal dari pengukuran langsung dengan isolasi subprocess agar tidak ada bias sisa memori.")

    # Slide 4: Metode Pengolahan dan Analisis
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Metode Pengolahan dan Analisis (Pertemuan 12–14)")
    add_bullets(s4, [
        "Pertemuan 12 (Cleaning & Deskriptif): Audit missing value/duplikasi, validasi 10 ulangan/kombinasi, statistik deskriptif NumPy & Pandas.",
        "Pertemuan 13 (EDA & Visualisasi): Histogram per workload, Boxplot + metode IQR untuk deteksi outlier, serta Scatter Plot hubungan antarvariabel.",
        "Pertemuan 14 (Probabilitas & Inferensi): Uji kesesuaian distribusi (Shapiro-Wilk, KS, Q-Q plot), estimasi parameter MLE & CI 95%, simulasi Monte Carlo (N = 10.000), dan uji Kruskal–Wallis + post-hoc Mann–Whitney U (koreksi Holm).",
    ], top=1.35, font_size=15.5)
    add_notes(s4, "Jelaskan alur bertahap dari Pertemuan 12 hingga 14 sesuai panduan mata kuliah.")

    # Slide 5: Hasil Statistik Deskriptif
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "Hasil Statistik Deskriptif per Workload (n = 40 per kelompok)")
    add_table(s5,
        ["Workload", "Variabel", "Mean", "Median", "Std. Dev", "Min", "Max"],
        [
            ["CPU Intensive", "cpu_percent_norm (%)", "4,9645", "4,9762", "0,0616", "4,7881", "5,0496"],
            ["CPU Intensive", "ram_increase_mib (MiB)", "0,0078", "0,0078", "0,0000", "0,0078", "0,0078"],
            ["CPU Intensive", "duration_sec (detik)", "7,3519", "7,0963", "3,5585", "2,8140", "17,0142"],
            ["Memory Intensive", "cpu_percent_norm (%)", "4,9126", "4,9161", "0,1225", "4,6240", "5,2265"],
            ["Memory Intensive", "ram_increase_mib (MiB)", "152,3780", "152,2969", "69,1609", "60,3555", "244,1641"],
            ["Memory Intensive", "duration_sec (detik)", "1,4592", "1,4637", "0,6493", "0,5333", "2,4707"],
            ["Mixed Workload", "cpu_percent_norm (%)", "16,8212", "16,9687", "1,0997", "13,5119", "18,4417"],
            ["Mixed Workload", "ram_increase_mib (MiB)", "24,0487", "22,8946", "10,4345", "10,3867", "38,2969"],
            ["Mixed Workload", "duration_sec (detik)", "2,2499", "1,8869", "1,5623", "0,6068", "5,8668"],
        ],
        top=1.25, height=5.1, font_size=12
    )
    add_notes(s5, "Soroti perbedaan mencolok: CPU Intensive konstan di RAM, Memory Intensive paling tinggi di RAM, Mixed Workload paling tinggi di CPU.")

    # Slide 6: Visualisasi EDA - Distribusi & Outlier
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "Hasil Visualisasi & EDA: Distribusi dan Outlier")
    s6.shapes.add_picture(str(FIG13 / "fig1_distribusi_cpu_norm.png"), Inches(0.5), Inches(1.25), width=Inches(6.0))
    s6.shapes.add_picture(str(FIG13 / "fig4_boxplot_outlier.png"), Inches(6.75), Inches(1.25), width=Inches(6.05))
    add_bullets(s6, [
        "CPU & Memory Intensive terkonsentrasi di ~5% CPU (1 core), Mixed Workload di ~13,5–18,4% (4 threads).",
        "Metode IQR mendeteksi 7 outlier alami (fluktuasi OS/CPU); seluruh 120 observasi valid tetap dipertahankan.",
    ], left=0.55, top=5.35, width=12.2, height=1.6, font_size=13.5)
    add_notes(s6, "Tunjukkan histogram CPU ternormalisasi dan boxplot outlier.")

    # Slide 7: Visualisasi EDA - Hubungan Antarvariabel
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Hasil Visualisasi & EDA: Pola Hubungan Antarvariabel")
    s7.shapes.add_picture(str(FIG13 / "fig6_scatter_ram_vs_duration.png"), Inches(0.5), Inches(1.25), width=Inches(5.6))
    s7.shapes.add_picture(str(FIG13 / "fig7_input_vs_duration_per_workload.png"), Inches(6.3), Inches(1.25), width=Inches(6.5))
    add_bullets(s7, [
        "RAM vs Durasi: CPU Intensive membentuk garis vertikal konstan (0,0078 MiB); Memory & Mixed meningkat seiring RAM.",
        "Ukuran Input vs Durasi (terpisah karena satuan berbeda): seluruh workload menunjukkan kenaikan durasi saat input membesar.",
    ], left=0.55, top=5.35, width=12.2, height=1.6, font_size=13.5)
    add_notes(s7, "Jelaskan mengapa grafik ukuran input dibuat terpisah untuk ketiga workload.")

    # Slide 8: Simulasi Probabilitas (Monte Carlo)
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Hasil Sementara Simulasi Probabilitas (NumPy & SciPy)")
    s8.shapes.add_picture(str(FIG14 / "fig9_simulasi_probabilitas_p14.png"), Inches(0.5), Inches(1.2), width=Inches(7.7))
    add_bullets(s8, [
        "Simulasi Monte Carlo N = 10.000 dengan parameter empiris (Normal).",
        "CPU Norm P(> P90 empiris): simulasi 15,22% (CPU), 12,69% (Memory), 17,45% (Mixed) — konsisten dengan teori SciPy (15,33%; 11,74%; 17,07%).",
        "Durasi Puncak P(> P90 empiris): 42,70% (CPU 100M), 11,92% (Memory 32M), 14,55% (Mixed 1000×1000).",
    ], left=8.35, top=1.4, width=4.45, height=5.3, font_size=13.5)
    add_notes(s8, "Jelaskan bahwa simulasi digunakan untuk memodelkan variabilitas performa berbasis data empiris, bukan menggantikan data nyata.")

    # Slide 9: Estimasi Parameter & Pengujian Hipotesis
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Estimasi Parameter & Pengujian Hipotesis (α = 0,05)")
    add_table(s9,
        ["Workload (Uji Kruskal–Wallis)", "Statistik H", "p-value (Holm)", "Keputusan", "Post-Hoc (Mann–Whitney Holm)"],
        [
            ["CPU Intensive (25M–100M)", "36,5854", "1,69 × 10⁻⁷", "Tolak H0", "Semua 6 pasangan signifikan (p_adj = 0,0011)"],
            ["Memory Intensive (8M–32M)", "36,5854", "1,69 × 10⁻⁷", "Tolak H0", "Semua 6 pasangan signifikan (p_adj = 0,0011)"],
            ["Mixed Workload (400–1000)", "36,5854", "1,69 × 10⁻⁷", "Tolak H0", "Semua 6 pasangan signifikan (p_adj = 0,0011)"],
        ],
        top=1.25, height=2.5, font_size=12
    )
    add_bullets(s9, [
        "Alasan Kruskal–Wallis: Asumsi normalitas residual (Shapiro-Wilk p < 0,05) tidak terpenuhi di semua workload, dan varians Mixed Workload tidak homogen (Levene p = 1,23 × 10⁻⁸).",
        "Estimasi Parameter (MLE & 95% CI Mean): CPU Norm = 4,96% [4,94; 4,98] (CPU), 4,91% [4,87; 4,95] (Memory), 16,82% [16,47; 17,17] (Mixed).",
    ], left=0.55, top=4.1, width=12.2, height=2.6, font_size=13.5)
    add_notes(s9, "Tekankan alasan statistik pemilihan Kruskal–Wallis dan konsistensi hasil post-hoc.")

    # Slide 10: Kendala & Rencana Penyelesaian (Pertemuan 15)
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "Kendala yang Ditemukan dan Rencana Pertemuan 15")
    add_bullets(s10, [
        "Kendala/Keterbatasan 1: ram_increase_mib pada CPU Intensive bernilai konstan (0,0078 MiB, varians nol), sehingga tidak dapat dimodelkan distribusinya.",
        "Kendala/Keterbatasan 2: Variasi CPU di dalam workload single-thread sempit (~1 core), sementara perbedaan besar muncul antar-workload.",
        "Rencana Pertemuan 15: Analisis korelasi Pearson dan model regresi linear sederhana (Y = a + bX) per pasangan variabel dan per workload.",
        "Finalisasi Luaran: Integrasi revisi presentasi kemajuan, penyusunan laporan akhir PDF, draft artikel ilmiah (.docx), dan presentasi akhir.",
    ], top=1.35, font_size=15.5)
    add_notes(s10, "Penutup: rangkum keterbatasan yang jujur dan target penyelesaian di Pertemuan 15.")

    prs.save(str(OUT_PPTX))
    print(f"Presentation saved to: {OUT_PPTX}")


if __name__ == "__main__":
    main()
