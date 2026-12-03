"""Generate final deliverables for INF12107 Kelompok 5 (Pertemuan 15):
1. 03_ARTIKEL/draft_artikel_ilmiah.docx
2. 04_LAPORAN/laporan_project.pdf (via Microsoft Edge headless HTML-to-PDF)
3. 05_PRESENTASI/presentasi_akhir.pptx (12 slides + speaker notes)
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from docx import Document
from docx.shared import Inches as DocxInches
from docx.shared import Pt as DocxPt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parent.parent
FIG13 = ROOT_DIR / "docs" / "figures_p13"
FIG14 = ROOT_DIR / "docs" / "figures_p14"
FIG15 = ROOT_DIR / "docs" / "figures_p15"

DOCX_OUT = ROOT_DIR / "03_ARTIKEL" / "draft_artikel_ilmiah.docx"
PDF_OUT = ROOT_DIR / "04_LAPORAN" / "laporan_project.pdf"
HTML_TMP = ROOT_DIR / "docs" / "_laporan_tmp.html"
PPTX_OUT = ROOT_DIR / "05_PRESENTASI" / "presentasi_akhir.pptx"

EDGE_EXE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

NAVY = RGBColor(0x16, 0x32, 0x5C)
BLUE = RGBColor(0x1F, 0x77, 0xB4)
DARK = RGBColor(0x22, 0x22, 0x22)
GRAY = RGBColor(0x55, 0x55, 0x55)
LIGHT_BG = RGBColor(0xF4, 0xF7, 0xFB)


def build_article_docx() -> None:
    DOCX_OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = DocxPt(11)

    t = doc.add_heading(
        "Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python",
        level=0,
    )
    t.alignment = 1
    p_meta = doc.add_paragraph("Kelompok 5 — Program Studi Teknik Informatika | Mata Kuliah Probabilitas dan Statistika (INF12107)")
    p_meta.alignment = 1

    doc.add_heading("Abstrak", level=1)
    doc.add_paragraph(
        "Penelitian ini menganalisis karakteristik penggunaan CPU, peningkatan RAM, dan waktu pemrosesan serta hubungannya pada tiga beban komputasi Python (CPU Intensive, Memory Intensive, dan Mixed Workload). Pengukuran empiris dilakukan pada perangkat lokal (Windows 11, Intel Core i7-12700H, RAM 16 GB, Python 3.12.10) dengan isolasi subprocess sebanyak 120 percobaan (3 workload × 4 ukuran input × 10 ulangan). Uji Kruskal–Wallis menunjukkan perbedaan waktu pemrosesan yang signifikan antarukuran input di ketiga workload (H = 36,5854; p_Holm = 1,69e-07). Analisis korelasi Pearson dan regresi linear sederhana menunjukkan bahwa data gabungan menghasilkan korelasi negatif semu akibat perbedaan karakteristik workload, sedangkan pada analisis terkelompok peningkatan RAM berkorelasi positif sangat kuat dengan durasi pada Memory Intensive (r = 0,9956; R² = 0,9913; p = 9,88e-41) dan Mixed Workload (r = 0,9259; R² = 0,8573; p = 1,19e-17), sementara CPU berkorelasi sedang pada Mixed Workload (r = 0,5899; p = 6,19e-05)."
    )
    doc.add_paragraph("Kata Kunci: Computer System Performance, CPU, RAM, Waktu Pemrosesan, Korelasi Pearson, Regresi Linear Sederhana, Python.")

    doc.add_heading("1. Pendahuluan", level=1)
    doc.add_paragraph(
        "Kinerja eksekusi program Python sangat dipengaruhi oleh karakteristik beban komputasi yang dijalankan. Beban aritmetika intensif (CPU Intensive), pengolahan array berukuran besar di memori (Memory Intensive), dan perkalian matriks paralel (Mixed Workload) memiliki profil pemanfaatan CPU dan RAM yang berbeda. Menggabungkan seluruh beban tanpa pengelompokan berisiko mengaburkan hubungan aktual antarvariabel. Penelitian ini mengamati karakteristik sumber daya dan menganalisis hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan melalui pendekatan probabilitas dan statistika."
    )

    doc.add_heading("2. Metode Penelitian", level=1)
    doc.add_paragraph(
        "Pengukuran dilakukan menggunakan Python 3.12.10 dengan pustaka psutil (7.2.2), time.perf_counter(), NumPy (2.4.4), Pandas (3.0.6), SciPy (1.18.1), dan threadpoolctl (3.8.0). Setiap percobaan dijalankan dalam subprocess terpisah dengan handshake READY/DONE agar waktu startup dan import modul tidak masuk ke pengukuran. Variasi uji meliputi CPU Intensive (25M–100M iterasi), Memory Intensive (8M–32M elemen float64, repeats=20), dan Mixed Workload (matriks 400–1000, matmul_repeats=200, threadpoolctl limits=4), masing-masing 10 ulangan (N = 120 valid, 0 gagal)."
    )

    doc.add_heading("3. Hasil dan Pembahasan", level=1)
    doc.add_paragraph(
        "Seluruh 120 observasi lengkap tanpa missing values maupun duplikasi. Tabel berikut merangkum hasil korelasi Pearson dan regresi linear sederhana (α = 0,05):"
    )

    tbl = doc.add_table(rows=1, cols=6)
    tbl.style = "Table Grid"
    hdr = tbl.rows[0].cells
    for j, h in enumerate(["Kelompok", "Variabel X", "Pearson r", "p-value", "Persamaan Regresi", "R²"]):
        hdr[j].text = h

    rows_data = [
        ["Gabungan (N=120)", "cpu_percent_norm", "-0,2731", "0,0025", "Y = 5,1721 - 0,1669X", "0,0746"],
        ["Gabungan (N=120)", "ram_increase_mib", "-0,3923", "9,36e-06", "Y = 4,7076 - 0,0174X", "0,1539"],
        ["CPU Intensive (n=40)", "cpu_percent_norm", "0,1694", "0,2961", "Y = -41,2578 + 9,7915X", "0,0287"],
        ["CPU Intensive (n=40)", "ram_increase_mib", "N/A", "N/A", "Tidak dibangun (varians nol)", "N/A"],
        ["Memory Intensive (n=40)", "cpu_percent_norm", "-0,1128", "0,4881", "Y = 4,3971 - 0,5980X", "0,0127"],
        ["Memory Intensive (n=40)", "ram_increase_mib", "0,9956", "9,88e-41", "Y = 0,0349 + 0,0093X", "0,9913"],
        ["Mixed Workload (n=40)", "cpu_percent_norm", "0,5899", "6,19e-05", "Y = -11,8454 + 0,8380X", "0,3479"],
        ["Mixed Workload (n=40)", "ram_increase_mib", "0,9259", "1,19e-17", "Y = -1,0840 + 0,1386X", "0,8573"],
    ]
    for rdata in rows_data:
        rc = tbl.add_row().cells
        for j, val in enumerate(rdata):
            rc[j].text = val

    doc.add_paragraph("")
    doc.add_picture(str(FIG15 / "fig10_regresi_cpu_vs_duration_p15.png"), width=DocxInches(6.2))
    doc.add_picture(str(FIG15 / "fig11_regresi_ram_vs_duration_p15.png"), width=DocxInches(6.2))

    doc.add_heading("4. Kesimpulan", level=1)
    doc.add_paragraph(
        "Hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan sangat bergantung pada jenis beban komputasi. Peningkatan RAM berasosiasi positif sangat kuat dengan waktu pemrosesan pada Memory Intensive dan Mixed Workload (dengan indikasi pola non-linear pada matriks besar), sedangkan pada CPU Intensive waktu pemrosesan terutama mengikuti jumlah iterasi dengan penggunaan CPU jenuh pada 1 core dan RAM konstan."
    )

    doc.add_heading("Daftar Pustaka", level=1)
    refs = [
        "1. Walpole, R. E., Myers, R. H., Myers, S. L., & Ye, K. (2012). Probability & Statistics for Engineers & Scientists (9th ed.). Pearson.",
        "2. Montgomery, D. C., & Runger, G. C. (2014). Applied Statistics and Probability for Engineers (6th ed.). Wiley.",
        "3. Harris, C. R., et al. (2020). Array programming with NumPy. Nature, 585, 357–362.",
        "4. Virtanen, P., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. Nature Methods, 17, 261–272.",
        "5. McKinney, W. (2010). Data structures for statistical computing in Python. Proc. 9th Python in Science Conf., 56–61.",
        "6. Rodola, G. psutil: Cross-platform lib for process and system monitoring in Python. https://psutil.readthedocs.io/",
    ]
    for rf in refs:
        doc.add_paragraph(rf)

    doc.save(str(DOCX_OUT))
    print(f"Article DOCX saved to: {DOCX_OUT}")


def build_report_pdf() -> None:
    """Generate clean multi-page A4 PDF report using matplotlib PdfPages."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.image as mpimg
    from matplotlib.backends.backend_pdf import PdfPages

    PDF_OUT.parent.mkdir(parents=True, exist_ok=True)
    HTML_TMP.unlink(missing_ok=True)

    def new_page(title: str, subtitle: str = ""):
        fig = plt.figure(figsize=(8.27, 11.69))  # A4
        fig.patch.set_facecolor("white")
        if title:
            fig.text(0.08, 0.94, title, fontsize=14, fontweight="bold", color="#16325C")
        if subtitle:
            fig.text(0.08, 0.915, subtitle, fontsize=9.5, color="#555555")
        return fig

    with PdfPages(str(PDF_OUT)) as pdf:
        # Page 1: Cover + BAB I, II, III
        fig = new_page(
            "LAPORAN AKHIR PROJECT PROBABILITAS DAN STATISTIKA (INF12107)",
            "Kelompok 5 | Program Studi Teknik Informatika | Subtema: Computer System Performance",
        )
        body_p1 = (
            "Judul Penelitian:\n"
            "Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai\n"
            "Beban Komputasi Menggunakan Python\n\n"
            "BAB I — PENDAHULUAN\n"
            "Kinerja eksekusi program Python dipengaruhi oleh jenis beban komputasi (CPU Intensive,\n"
            "Memory Intensive, dan Mixed Workload) serta alokasi sumber daya CPU dan RAM.\n"
            "Penelitian ini mengukur secara empiris penggunaan CPU, peningkatan RAM, dan waktu\n"
            "pemrosesan untuk menjawab karakteristik masing-masing variabel dan hubungannya.\n\n"
            "BAB II — TINJAUAN PUSTAKA\n"
            "Analisis mengintegrasikan statistika deskriptif, EDA (histogram, boxplot IQR, scatter plot),\n"
            "uji distribusi (Shapiro-Wilk & Kolmogorov-Smirnov parametric bootstrap), estimasi MLE & CI 95%,\n"
            "simulasi Monte Carlo, uji Kruskal-Wallis dengan post-hoc Mann-Whitney U (Holm-Bonferroni),\n"
            "korelasi Pearson/Spearman, serta regresi linear sederhana (Y = a + bX).\n\n"
            "BAB III — METODOLOGI PENELITIAN\n"
            "Pengujian dilakukan secara lokal pada Windows 11 64-bit, Intel Core i7-12700H\n"
            "(20 logical processors), RAM 16 GB, Python 3.12.10 (NumPy 2.4.4, Pandas 3.0.6,\n"
            "SciPy 1.18.1, Matplotlib 3.11.2, psutil 7.2.2, threadpoolctl 3.8.0).\n"
            "Sebanyak 120 percobaan (3 workload x 4 ukuran input x 10 ulangan) dijalankan dengan\n"
            "isolasi subprocess (handshake READY/DONE) dan pengendalian 4 thread BLAS pada Mixed Workload."
        )
        fig.text(0.08, 0.87, body_p1, fontsize=9.8, va="top", linespacing=1.45, color="#222222")
        pdf.savefig(fig)
        plt.close(fig)

        # Page 2: BAB IV (Deskriptif, EDA, P14)
        fig = new_page("BAB IV — HASIL DAN PEMBAHASAN (BAGIAN 1)", "Statistik Deskriptif, EDA, Distribusi, Simulasi, dan Uji Hipotesis")
        body_p2 = (
            "4.1 Statistik Deskriptif (N = 120 valid, 0 gagal, 0 missing, 0 duplikasi)\n"
            "- CPU Intensive (n=40): CPU Norm mean=4,9645% (sd=0,0616); RAM konstan 0,0078 MiB;\n"
            "  Durasi mean=7,3519s (min=2,8140s, max=17,0142s).\n"
            "- Memory Intensive (n=40): CPU Norm mean=4,9126% (sd=0,1225); RAM mean=152,3780 MiB\n"
            "  (60,36 - 244,16 MiB); Durasi mean=1,4592s (0,5333 - 2,4707s).\n"
            "- Mixed Workload (n=40): CPU Norm mean=16,8212% (sd=1,0997); RAM mean=24,0487 MiB\n"
            "  (10,39 - 38,30 MiB); Durasi mean=2,2499s (0,6068 - 5,8668s).\n\n"
            "4.2 EDA, Distribusi, Simulasi & Uji Hipotesis (Pertemuan 13-14)\n"
            "- Metode IQR mendeteksi 7 outlier alami yang sah sehingga seluruh 120 observasi dipertahankan.\n"
            "- Memory Intensive cpu_percent_norm konsisten Normal (p=0,3933); seluruh bootstrap KS\n"
            "  Eksponensial (B=2.000, koreksi (b+1)/(B+1)) menolak Eksponensial (p_boot=0,0005).\n"
            "- Uji Kruskal-Wallis menolak H0 di ketiga workload (H=36,5854; p_Holm=1,69e-07);\n"
            "  seluruh 18 pasangan post-hoc Mann-Whitney U (Holm) signifikan (p_adj=0,0011)."
        )
        fig.text(0.08, 0.88, body_p2, fontsize=9.3, va="top", linespacing=1.4, color="#222222")
        ax1 = fig.add_axes([0.08, 0.08, 0.84, 0.36])
        ax1.imshow(mpimg.imread(str(FIG14 / "fig9_simulasi_probabilitas_p14.png")))
        ax1.axis("off")
        pdf.savefig(fig)
        plt.close(fig)

        # Page 3: BAB IV (Korelasi & Regresi) + BAB V + Daftar Pustaka
        fig = new_page("BAB IV (BAGIAN 2) & BAB V — KORELASI, REGRESI, KESIMPULAN", "Hasil Pertemuan 15 dan Daftar Pustaka")
        body_p3 = (
            "4.3 Korelasi Pearson dan Regresi Linear Sederhana (alpha = 0,05)\n"
            "- Gabungan (N=120): CPU vs Durasi r=-0,2731 (R^2=0,0746, p=0,0025); RAM vs Durasi\n"
            "  r=-0,3923 (R^2=0,1539, p=9,36e-06) -> hubungan negatif semu akibat efek klaster workload.\n"
            "- CPU Intensive (n=40): CPU vs Durasi tidak signifikan (r=0,1694, R^2=0,0287, p=0,2961);\n"
            "  RAM vs Durasi tidak dibangun (varians RAM nol).\n"
            "- Memory Intensive (n=40): RAM vs Durasi sangat kuat (r=0,9956, R^2=0,9913, p=9,88e-41,\n"
            "  Y = 0,0349 + 0,0093X, RMSE=0,0599s); CPU vs Durasi tidak signifikan (r=-0,1128, p=0,4881).\n"
            "- Mixed Workload (n=40): RAM vs Durasi r=0,9259 (R^2=0,8573, Y=-1,0840+0,1386X, p=1,19e-17,\n"
            "  indikasi non-linear & heteroskedastis); CPU vs Durasi r=0,5899 (R^2=0,3479, p=6,19e-05).\n\n"
            "BAB V — KESIMPULAN DAN SARAN\n"
            "Hubungan CPU dan RAM terhadap durasi sangat bergantung pada jenis beban komputasi. Peningkatan\n"
            "RAM adalah prediktor linear sangat kuat pada Memory Intensive & Mixed Workload, sedangkan pada\n"
            "CPU Intensive durasi mengikuti jumlah iterasi saat CPU jenuh di 1 core dan RAM konstan.\n\n"
            "DAFTAR PUSTAKA\n"
            "1. Walpole et al. (2012). Probability & Statistics for Engineers & Scientists. Pearson.\n"
            "2. Montgomery & Runger (2014). Applied Statistics and Probability for Engineers. Wiley.\n"
            "3. Harris et al. (2020) NumPy; Virtanen et al. (2020) SciPy; McKinney (2010) Pandas; Rodola psutil."
        )
        fig.text(0.08, 0.88, body_p3, fontsize=8.8, va="top", linespacing=1.35, color="#222222")
        ax2 = fig.add_axes([0.08, 0.05, 0.84, 0.25])
        ax2.imshow(mpimg.imread(str(FIG15 / "fig11_regresi_ram_vs_duration_p15.png")))
        ax2.axis("off")
        pdf.savefig(fig)
        plt.close(fig)

    print(f"Report PDF saved to: {PDF_OUT}")


def _add_header(slide, title: str, subtitle: str = "") -> None:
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


def _add_bullets(slide, items: list[str], left=0.6, top=1.25, width=12.0, height=5.6, font_size=15) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, text in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"• {text}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = DARK
        p.space_after = Pt(8)


def _add_table(slide, headers: list[str], rows: list[list[str]], left=0.55, top=1.3, width=12.2, height=4.0, font_size=11.5) -> None:
    ts = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    table = ts.table
    for j, h in enumerate(headers):
        c = table.cell(0, j)
        c.text = h
        c.fill.solid()
        c.fill.fore_color.rgb = NAVY
        c.text_frame.paragraphs[0].font.bold = True
        c.text_frame.paragraphs[0].font.size = Pt(font_size)
        c.text_frame.paragraphs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for i, r in enumerate(rows, start=1):
        for j, val in enumerate(r):
            c = table.cell(i, j)
            c.text = val
            if i % 2 == 0:
                c.fill.solid()
                c.fill.fore_color.rgb = LIGHT_BG
            c.text_frame.paragraphs[0].font.size = Pt(font_size)
            c.text_frame.paragraphs[0].font.color.rgb = DARK


def build_final_pptx() -> None:
    PPTX_OUT.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 1. Cover
    s1 = prs.slides.add_slide(blank)
    tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.7), Inches(11.5), Inches(4.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "PRESENTASI AKHIR PROJECT (PERTEMUAN 15)"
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
    p3.text = "Kelompok 5 | Teknik Informatika | Probabilitas dan Statistika (INF12107) | Computer System Performance"
    p3.font.size = Pt(15)
    p3.font.color.rgb = GRAY
    p3.space_before = Pt(22)
    s1.notes_slide.notes_text_frame.text = "Pembukaan: Perkenalan Kelompok 5 dan topik penelitian."

    # 2. Latar Belakang & Rumusan Masalah
    s2 = prs.slides.add_slide(blank)
    _add_header(s2, "Latar Belakang dan Rumusan Masalah")
    _add_bullets(s2, [
        "Beban komputasi berbeda (CPU Intensive, Memory Intensive, Mixed Workload) menghasilkan pola penggunaan CPU, RAM, dan waktu pemrosesan yang berbeda.",
        "Rumusan Masalah 1: Bagaimana karakteristik penggunaan CPU pada berbagai beban komputasi?",
        "Rumusan Masalah 2: Bagaimana karakteristik penggunaan RAM pada berbagai beban komputasi?",
        "Rumusan Masalah 3: Bagaimana karakteristik waktu pemrosesan pada berbagai beban komputasi?",
        "Rumusan Masalah 4: Bagaimana hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan?",
    ], top=1.35, font_size=15.5)
    s2.notes_slide.notes_text_frame.text = "Jelaskan konteks masalah dan 4 rumusan masalah."

    # 3. Tujuan Penelitian
    s3 = prs.slides.add_slide(blank)
    _add_header(s3, "Tujuan Penelitian")
    _add_bullets(s3, [
        "Mengidentifikasi karakteristik penggunaan CPU (cpu_percent_raw & cpu_percent_norm) pada ketiga workload.",
        "Mengidentifikasi karakteristik peningkatan penggunaan RAM (ram_increase_mib) pada ketiga workload.",
        "Mengukur dan membandingkan waktu pemrosesan (duration_sec) di berbagai ukuran input.",
        "Menganalisis hubungan dan memodelkan pengaruh CPU dan RAM terhadap waktu pemrosesan melalui korelasi Pearson dan regresi linear sederhana.",
    ], top=1.4, font_size=16)
    s3.notes_slide.notes_text_frame.text = "Sampaikan 4 tujuan penelitian yang selaras dengan rumusan masalah."

    # 4. Dataset dan Variabel
    s4 = prs.slides.add_slide(blank)
    _add_header(s4, "Dataset dan Variabel Penelitian", "Perangkat uji: Windows 11, Intel Core i7-12700H (20 logical cores), RAM 16 GB, Python 3.12.10")
    _add_table(s4,
        ["Komponen", "Keterangan"],
        [
            ["Total Observasi", "120 percobaan valid (0 gagal): 3 workload × 4 ukuran × 10 ulangan"],
            ["CPU Intensive", "25M, 50M, 75M, 100M iterasi aritmetika Python"],
            ["Memory Intensive", "8M, 16M, 24M, 32M elemen float64 (repeats=20)"],
            ["Mixed Workload", "Matriks 400–1000 (matmul_repeats=200, threadpoolctl limits=4)"],
            ["Variabel Utama", "X1 = cpu_percent_norm (%), X2 = ram_increase_mib (MiB), Y = duration_sec (s)"],
        ],
        top=1.35, height=4.2, font_size=13.5
    )
    s4.notes_slide.notes_text_frame.text = "Jelaskan desain eksperimen dan isolasi subprocess."

    # 5. Metodologi Pengumpulan & Analisis
    s5 = prs.slides.add_slide(blank)
    _add_header(s5, "Metodologi Pengumpulan dan Analisis Data")
    _add_bullets(s5, [
        "Pengumpulan Data: Isolasi subprocess per percobaan dengan handshake READY/DONE agar startup & import tidak terhitung.",
        "Pertemuan 12: Audit cleaning (0 missing, 0 duplikasi) dan statistik deskriptif NumPy/Pandas.",
        "Pertemuan 13: EDA (histogram per workload, boxplot IQR 7 outlier alami, scatter plot terkelompok).",
        "Pertemuan 14: Uji distribusi (Shapiro–Wilk, bootstrap KS), MLE & CI 95%, simulasi Monte Carlo (N=10.000), Kruskal–Wallis + Mann–Whitney Holm.",
        "Pertemuan 15: Korelasi Pearson (pendamping Spearman) dan regresi linear sederhana (Y = a + bX) + diagnostik residual.",
    ], top=1.3, font_size=14.5)
    s5.notes_slide.notes_text_frame.text = "Ringkas alur metode dari P12 hingga P15."

    # 6. Statistik Deskriptif & Hasil EDA
    s6 = prs.slides.add_slide(blank)
    _add_header(s6, "Statistik Deskriptif dan Hasil EDA")
    s6.shapes.add_picture(str(FIG13 / "fig1_distribusi_cpu_norm.png"), Inches(0.5), Inches(1.25), width=Inches(6.05))
    s6.shapes.add_picture(str(FIG13 / "fig4_boxplot_outlier.png"), Inches(6.75), Inches(1.25), width=Inches(6.05))
    _add_bullets(s6, [
        "CPU & Memory Intensive bekerja pada ~1 core (~4,9% ternormalisasi); Mixed Workload pada ~3,4 core (~16,8%).",
        "RAM pada CPU Intensive konstan (0,0078 MiB); Memory Intensive mencapai 244,16 MiB; terdeteksi 7 outlier alami yang tetap dipertahankan.",
    ], left=0.55, top=5.35, width=12.2, height=1.6, font_size=13.5)
    s6.notes_slide.notes_text_frame.text = "Soroti perbedaan karakteristik ketiga workload pada grafik EDA."

    # 7. Distribusi & Simulasi Probabilitas
    s7 = prs.slides.add_slide(blank)
    _add_header(s7, "Distribusi dan Simulasi Probabilitas (N = 10.000)")
    s7.shapes.add_picture(str(FIG14 / "fig9_simulasi_probabilitas_p14.png"), Inches(0.5), Inches(1.2), width=Inches(7.7))
    _add_bullets(s7, [
        "Memory Intensive cpu_percent_norm konsisten dengan Normal (p = 0,3933); seluruh bootstrap KS Eksponensial menolak (p_boot = 0,0005).",
        "Simulasi Monte Carlo P(> P90 empiris): 11,92% (Memory 32M) dan 14,55% (Mixed 1000).",
        "Catatan keterbatasan: CPU 100M menghasilkan 42,70% karena tidak Normal (outlier 17,0142s).",
    ], left=8.35, top=1.4, width=4.45, height=5.3, font_size=13.5)
    s7.notes_slide.notes_text_frame.text = "Jelaskan kesesuaian distribusi dan keterbatasan simulasi Normal pada CPU 100M."

    # 8. Estimasi Parameter & Pengujian Hipotesis
    s8 = prs.slides.add_slide(blank)
    _add_header(s8, "Estimasi Parameter dan Pengujian Hipotesis (α = 0,05)")
    _add_table(s8,
        ["Workload (Kruskal–Wallis)", "Statistik H", "p_Holm", "Keputusan", "Post-Hoc Mann–Whitney (Holm)"],
        [
            ["CPU Intensive (25M–100M)", "36,5854", "1,69 × 10⁻⁷", "Tolak H0", "Semua 6 pasangan signifikan (p_adj = 0,0011)"],
            ["Memory Intensive (8M–32M)", "36,5854", "1,69 × 10⁻⁷", "Tolak H0", "Semua 6 pasangan signifikan (p_adj = 0,0011)"],
            ["Mixed Workload (400–1000)", "36,5854", "1,69 × 10⁻⁷", "Tolak H0", "Semua 6 pasangan signifikan (p_adj = 0,0011)"],
        ],
        top=1.25, height=2.5, font_size=12
    )
    _add_bullets(s8, [
        "Kruskal–Wallis dipilih karena normalitas residual tidak terpenuhi di ketiga workload (Shapiro-Wilk p < 0,05).",
        "Estimasi 95% CI Mean CPU Norm: 4,96% [4,94; 4,98] (CPU), 4,91% [4,87; 4,95] (Memory), 16,82% [16,47; 17,17] (Mixed).",
    ], left=0.55, top=4.1, width=12.2, height=2.6, font_size=13.5)
    s8.notes_slide.notes_text_frame.text = "Jelaskan alasan Kruskal–Wallis dan hasil signifikan pada seluruh pasangan ukuran input."

    # 9. Hasil Korelasi Pearson
    s9 = prs.slides.add_slide(blank)
    _add_header(s9, "Hasil Analisis Korelasi Pearson (dan Spearman Pendamping)")
    _add_table(s9,
        ["Kelompok", "Variabel X", "Pearson r", "p-value", "Arah & Kekuatan", "Spearman ρ"],
        [
            ["Gabungan (N=120)", "cpu_percent_norm", "-0,2731", "0,0025", "Negatif Lemah (efek klaster)", "-0,0605"],
            ["Gabungan (N=120)", "ram_increase_mib", "-0,3923", "9,36e-06", "Negatif Lemah (efek klaster)", "-0,5472"],
            ["CPU Intensive", "cpu_percent_norm", "0,1694", "0,2961", "Tidak Signifikan", "-0,0300"],
            ["CPU Intensive", "ram_increase_mib", "N/A", "N/A", "Tidak dihitung (varians nol)", "N/A"],
            ["Memory Intensive", "cpu_percent_norm", "-0,1128", "0,4881", "Tidak Signifikan", "-0,1447"],
            ["Memory Intensive", "ram_increase_mib", "0,9956", "9,88e-41", "Positif Sangat Kuat", "0,9474"],
            ["Mixed Workload", "cpu_percent_norm", "0,5899", "6,19e-05", "Positif Sedang", "0,6749"],
            ["Mixed Workload", "ram_increase_mib", "0,9259", "1,19e-17", "Positif Sangat Kuat", "0,9435"],
        ],
        top=1.25, height=4.8, font_size=11.5
    )
    s9.notes_slide.notes_text_frame.text = "Tekankan perbedaan korelasi gabungan (negatif semu) vs korelasi terkelompok."

    # 10. Hasil Regresi Linear Sederhana
    s10 = prs.slides.add_slide(blank)
    _add_header(s10, "Hasil Regresi Linear Sederhana (Y = a + bX)")
    s10.shapes.add_picture(str(FIG15 / "fig10_regresi_cpu_vs_duration_p15.png"), Inches(0.5), Inches(1.2), width=Inches(6.05))
    s10.shapes.add_picture(str(FIG15 / "fig11_regresi_ram_vs_duration_p15.png"), Inches(6.75), Inches(1.2), width=Inches(6.05))
    _add_bullets(s10, [
        "Memory Intensive (RAM → Durasi): Y = 0,0349 + 0,0093X (R² = 0,9913; RMSE = 0,0599 s; p = 9,88e-41).",
        "Mixed Workload (RAM → Durasi): Y = -1,0840 + 0,1386X (R² = 0,8573; p = 1,19e-17; ada pola non-linear & heteroskedastis).",
        "CPU Intensive (RAM → Durasi): tidak dibangun karena varians RAM nol; (CPU → Durasi) tidak signifikan (R² = 0,0287).",
    ], left=0.55, top=5.1, width=12.2, height=2.1, font_size=12.5)
    s10.notes_slide.notes_text_frame.text = "Tunjukkan garis regresi dan jelaskan model yang kuat vs tidak signifikan/tidak dibangun."

    # 11. Pembahasan & Temuan Utama
    s11 = prs.slides.add_slide(blank)
    _add_header(s11, "Pembahasan dan Temuan Utama")
    s11.shapes.add_picture(str(FIG15 / "fig13_ringkasan_r2_p15.png"), Inches(0.55), Inches(1.3), width=Inches(6.6))
    _add_bullets(s11, [
        "Penggabungan 3 workload menghasilkan hubungan negatif semu (Simpson's paradox) karena tiap workload berbeda skala CPU, RAM, dan durasi.",
        "Pada Memory Intensive dan Mixed Workload, peningkatan RAM berasosiasi sangat kuat dengan waktu pemrosesan.",
        "Pada Mixed Workload, residual melengkung karena kompleksitas perkalian matriks O(N³) tumbuh lebih cepat daripada memori O(N²).",
    ], left=7.35, top=1.45, width=5.4, height=5.2, font_size=14)
    s11.notes_slide.notes_text_frame.text = "Bandingkan R^2 antar model dan tekankan pentingnya pengelompokan workload."

    # 12. Kesimpulan & Keterbatasan
    s12 = prs.slides.add_slide(blank)
    _add_header(s12, "Kesimpulan dan Keterbatasan Penelitian")
    _add_bullets(s12, [
        "Kesimpulan 1: CPU & Memory Intensive bekerja di ~1 core (~4,9%), sedangkan Mixed Workload memanfaatkan 4 thread (~16,8%).",
        "Kesimpulan 2: Ukuran input berpengaruh signifikan terhadap durasi di ketiga workload (Kruskal–Wallis p_Holm = 1,69e-07).",
        "Kesimpulan 3: Hubungan CPU & RAM terhadap durasi bergantung pada workload; RAM sangat kuat pada Memory (R² = 0,9913) & Mixed (R² = 0,8573).",
        "Keterbatasan: Varians nol RAM pada CPU Intensive, pola non-linear/heteroskedastis pada Mixed Workload, serta pengujian pada satu perangkat lokal.",
    ], top=1.4, font_size=15)
    s12.notes_slide.notes_text_frame.text = "Penutup: rangkum jawaban atas 4 rumusan masalah dan keterbatasan penelitian."

    prs.save(str(PPTX_OUT))
    print(f"Final presentation PPTX saved to: {PPTX_OUT}")


def main() -> None:
    build_article_docx()
    build_report_pdf()
    build_final_pptx()


if __name__ == "__main__":
    main()
