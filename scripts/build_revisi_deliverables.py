"""Build expanded deliverables matching INF12107 guidelines while keeping
04_LAPORAN/laporan_project.pdf completely untouched:
1. 03_ARTIKEL/draft_artikel_ilmiah.docx
2. 04_LAPORAN/laporan_project_lengkap.pdf (via Microsoft Edge headless HTML-to-PDF)
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parent.parent
FIG13 = ROOT_DIR / "docs" / "figures_p13"
FIG14 = ROOT_DIR / "docs" / "figures_p14"
FIG15 = ROOT_DIR / "docs" / "figures_p15"

DOCX_OUT = ROOT_DIR / "03_ARTIKEL" / "draft_artikel_ilmiah.docx"
PDF_OUT = ROOT_DIR / "04_LAPORAN" / "laporan_project_lengkap.pdf"
HTML_TMP = ROOT_DIR / "docs" / "_laporan_lengkap_tmp.html"

EDGE_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]

NAVY = RGBColor(0x16, 0x32, 0x5C)
BLUE = RGBColor(0x1F, 0x77, 0xB4)
DARK = RGBColor(0x22, 0x22, 0x22)
GRAY = RGBColor(0x55, 0x55, 0x55)


def _shade_cell(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top=80, bottom=80, left=110, right=110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _add_styled_table(
    doc: Document, headers: list[str], rows: list[list[str]], font_size: float = 8.5
) -> None:
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_cells = tbl.rows[0].cells
    for j, h in enumerate(headers):
        hdr_cells[j].text = ""
        p = hdr_cells[j].paragraphs[0]
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(font_size)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        _shade_cell(hdr_cells[j], "16325C")
        _set_cell_margins(hdr_cells[j])

    for i, rdata in enumerate(rows, start=1):
        rc = tbl.add_row().cells
        for j, val in enumerate(rdata):
            rc[j].text = ""
            p = rc[j].paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(val)
            run.font.size = Pt(font_size)
            run.font.color.rgb = DARK
            if i % 2 == 0:
                _shade_cell(rc[j], "F4F7FB")
            _set_cell_margins(rc[j])


def _add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 6.2) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    r_cap = p_cap.add_run(caption)
    r_cap.italic = True
    r_cap.font.size = Pt(9.5)
    r_cap.font.color.rgb = GRAY


def _add_p(doc: Document, text: str, justify: bool = True, bold_prefix: str = "") -> None:
    p = doc.add_paragraph()
    if justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
    p.add_run(text)


def build_article_docx() -> None:
    DOCX_OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.9)
        section.bottom_margin = Inches(0.9)
        section.left_margin = Inches(0.95)
        section.right_margin = Inches(0.95)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = DARK

    for lvl, sz in ((1, 13), (2, 11.5)):
        h = doc.styles[f"Heading {lvl}"]
        h.font.name = "Calibri"
        h.font.size = Pt(sz)
        h.font.bold = True
        h.font.color.rgb = NAVY if lvl == 1 else BLUE

    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_after = Pt(4)
    rt = title_p.add_run(
        "Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python"
    )
    rt.bold = True
    rt.font.size = Pt(15)
    rt.font.color.rgb = NAVY

    meta_p = doc.add_paragraph()
    meta_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta_p.paragraph_format.space_after = Pt(12)
    rm = meta_p.add_run(
        "Kelompok 5 — Program Studi Teknik Informatika | Mata Kuliah Probabilitas dan Statistika (INF12107)"
    )
    rm.font.size = Pt(10)
    rm.font.color.rgb = GRAY

    doc.add_heading("Abstrak", level=1)
    _add_p(
        doc,
        "Penelitian ini menganalisis karakteristik penggunaan CPU, peningkatan penggunaan RAM, dan waktu pemrosesan serta hubungannya pada tiga jenis beban komputasi Python (CPU Intensive, Memory Intensive, dan Mixed Workload). Pengukuran empiris dilakukan secara langsung pada perangkat lokal (Windows 11 64-bit, Intel Core i7-12700H dengan 20 logical processors, RAM 16 GB, Python 3.12) menggunakan isolasi subprocess dan pengendalian thread BLAS (threadpoolctl) sebanyak 120 percobaan (3 workload × 4 ukuran input × 10 ulangan). Analisis mencakup pembersihan data, statistika deskriptif, Exploratory Data Analysis (EDA), uji kesesuaian distribusi (Shapiro–Wilk dan Kolmogorov–Smirnov parametric bootstrap), estimasi parameter (MLE dan interval kepercayaan 95%), simulasi Monte Carlo (N = 10.000), uji Kruskal–Wallis dengan post-hoc Mann–Whitney U (koreksi Holm–Bonferroni), korelasi Pearson/Spearman, dan regresi linear sederhana (Y = a + bX) beserta diagnostik residual. Hasil membuktikan bahwa peningkatan ukuran input menghasilkan perbedaan waktu pemrosesan yang signifikan di ketiga workload (Kruskal–Wallis H = 36,5854; p_Holm = 1,69 × 10⁻⁷; seluruh 18 pasangan post-hoc signifikan dengan p_adj = 0,0011). Analisis gabungan (N = 120) memunculkan korelasi negatif semu akibat Simpson's paradox (r_CPU = -0,2731, R² = 0,0746; r_RAM = -0,3923, R² = 0,1539). Sebaliknya, pada analisis terkelompok, peningkatan RAM berasosiasi positif sangat kuat dengan waktu pemrosesan pada Memory Intensive (r = 0,9956; Y = 0,0349 + 0,0093X; R² = 0,9913; p = 9,88 × 10⁻⁴¹) dan Mixed Workload (r = 0,9259; Y = -1,0840 + 0,1386X; R² = 0,8573; p = 1,19 × 10⁻¹⁷ dengan pola non-linear), sedangkan pada CPU Intensive hubungan CPU tidak signifikan (r = 0,1694; p = 0,2961) dan model RAM tidak dibangun karena bernilai konstan pada 0,0078 MiB.",
    )
    _add_p(
        doc,
        "Computer System Performance, CPU, RAM, Waktu Pemrosesan, Simpson's Paradox, Korelasi Pearson, Regresi Linear Sederhana, Python.",
        justify=False,
        bold_prefix="Kata Kunci: ",
    )

    doc.add_heading("1. Pendahuluan", level=1)
    _add_p(
        doc,
        "Kinerja eksekusi aplikasi berbasis Python sangat ditentukan oleh karakteristik beban komputasi yang dijalankan serta bagaimana beban tersebut memanfaatkan sumber daya Central Processing Unit (CPU) dan Random Access Memory (RAM). Beban aritmetika skalar pada level interpreter Python (CPU Intensive), manipulasi struktur array berkapasitas besar di memori (Memory Intensive), dan perkalian matriks paralel (Mixed Workload) memperlihatkan pola utilisasi perangkat keras serta kompleksitas waktu yang berbeda secara mendasar.",
    )
    _add_p(
        doc,
        "Penelitian terdahulu di bidang komputasi ilmiah Python menunjukkan bahwa pustaka numerik berbasis C dan backend Basic Linear Algebra Subprograms (BLAS) seperti NumPy (Harris et al., 2020), SciPy (Virtanen et al., 2020), dan Pandas (McKinney, 2010) memproses struktur array kontinu di memori jauh lebih efisien dibanding perulangan Python murni, namun tetap dipengaruhi pola akses memori serta manajemen thread. Kajian empiris mengenai performa dan pemanfaatan sumber daya Python oleh Stoico et al. (2025) menegaskan bahwa perbedaan model eksekusi memengaruhi utilisasi CPU, jejak memori, dan waktu eksekusi secara signifikan. Di sisi metodologi statistika, studi multikelompok oleh Kievit et al. (2013) memperingatkan bahwa penggabungan subpopulasi heterogen ke dalam satu analisis korelasi atau regresi berisiko menimbulkan Simpson's paradox, yaitu berbaliknya arah hubungan pada data agregat dibanding hubungan aktual di tingkat kelompok.",
    )
    _add_p(
        doc,
        "Meskipun demikian, masih terdapat kesenjangan penelitian (research gap) dalam evaluasi performa sistem Python: mayoritas kajian benchmark hanya membandingkan rata-rata waktu eksekusi tanpa memadukan pemodelan distribusi probabilitas, simulasi Monte Carlo untuk risiko beban puncak, pengujian hipotesis non-parametrik beserta uji post-hoc, serta pembuktian empiris Simpson's paradox dan diagnostik residual pada pemodelan regresi linear sederhana antarjenis beban kerja. Oleh karena itu, penelitian ini bertujuan untuk: (1) mengidentifikasi karakteristik penggunaan CPU pada ketiga workload; (2) mengidentifikasi karakteristik peningkatan RAM; (3) menguji signifikansi perbedaan waktu pemrosesan antarukuran input serta memodelkan probabilitas beban puncak; dan (4) menganalisis hubungan CPU dan RAM terhadap waktu pemrosesan secara gabungan maupun terkelompok menggunakan korelasi Pearson dan regresi linear sederhana.",
    )

    doc.add_heading("2. Metode Penelitian", level=1)
    doc.add_heading("2.1 Desain Eksperimen dan Pengumpulan Data", level=2)
    _add_p(
        doc,
        "Penelitian ini menggunakan desain kuantitatif eksperimental berbasis pengukuran empiris langsung pada perangkat lokal (Windows 11 64-bit, Intel Core i7-12700H dengan 14 physical cores / 20 logical processors, RAM 16 GB / 15,63 GiB, Python 3.12). Untuk mencegah bias sisa memori dan mengecualikan waktu startup/impor modul, setiap percobaan dijalankan dalam subprocess terpisah dengan mekanisme handshake READY/DONE melalui standard I/O. Pemantauan proses dilakukan dengan psutil (Rodola, t.t.) pada interval 0,05 detik, disertai jeda 1 detik antarpercobaan dan pemantauan batas aman RAM sistem (>= 1024 MiB).",
    )
    _add_p(
        doc,
        "Eksperimen terdiri atas 3 workload × 4 ukuran input × 10 pengulangan = 120 percobaan: (1) CPU Intensive berupa perulangan aritmetika Python murni (25M, 50M, 75M, dan 100M iterasi); (2) Memory Intensive berupa alokasi dan transformasi berulang array NumPy float64 (8M, 16M, 24M, dan 32M elemen, repeats=20); serta (3) Mixed Workload berupa alokasi dan perkalian matriks NumPy berulang (dimensi 400×400, 600×600, 800×800, dan 1000×1000, matmul_repeats=200) dengan pembatasan 4 thread BLAS menggunakan threadpoolctl (Harris et al., 2020).",
    )
    doc.add_heading("2.2 Variabel Penelitian dan Tahapan Analisis", level=2)
    _add_p(
        doc,
        "Variabel penelitian meliputi cpu_percent_norm (X1, %, yaitu cpu_percent_raw / 20 yang menormalisasi penggunaan CPU proses terhadap 20 logical processors), ram_increase_mib (X2, MiB, selisih RSS puncak terhadap RSS awal proses), dan duration_sec (Y, detik, diukur menggunakan time.perf_counter()). Analisis dilaksanakan menggunakan NumPy, Pandas, Matplotlib, dan SciPy dalam notebook terpadu (02_NOTEBOOK/analisis_probstat.ipynb) melalui lima tahap: (a) audit kualitas data dan statistika deskriptif (ddof=1); (b) EDA dengan histogram, boxplot metode IQR (Q1 - 1,5·IQR hingga Q3 + 1,5·IQR), dan scatter plot; (c) uji kesesuaian distribusi Normal (Shapiro–Wilk, Q-Q plot) dan Eksponensial (Kolmogorov–Smirnov parametric bootstrap B=2.000), estimasi MLE & t-CI 95%, serta simulasi Monte Carlo N=10.000 untuk peluang melampaui P90 empiris; (d) uji asumsi dan pengujian hipotesis Kruskal–Wallis serta post-hoc Mann–Whitney U berkoreksi Holm–Bonferroni (α = 0,05); dan (e) korelasi Pearson/Spearman serta regresi linear sederhana (Y = a + bX) disertai diagnostik normalitas residual dan heteroskedastisitas.",
    )

    doc.add_heading("3. Hasil dan Pembahasan", level=1)
    doc.add_heading("3.1 Hasil Data Cleaning, Statistika Deskriptif, dan EDA", level=2)
    _add_p(
        doc,
        "Audit data memastikan seluruh 120 percobaan berstatus success tanpa missing values pada kolom pengukuran maupun duplikasi, sehingga seluruh 120 observasi dipertahankan. Karena metrik kinerja bersifat kontinu, modus tidak informatif kecuali pada ram_increase_mib kelompok CPU Intensive yang bernilai konstan di 0,0078 MiB (40/40 observasi). Ringkasan statistika deskriptif disajikan pada Tabel 1.",
    )
    _add_p(doc, "Tabel 1. Ringkasan Statistika Deskriptif per Jenis Workload (n = 40 per kelompok)", justify=False, bold_prefix="")
    _add_styled_table(
        doc,
        ["Workload", "Variabel", "Mean", "Median", "Std. Dev", "Q1", "Q3", "Min", "Max"],
        [
            ["CPU Intensive", "cpu_percent_norm (%)", "4,9645", "4,9762", "0,0616", "4,9327", "5,0137", "4,7881", "5,0496"],
            ["CPU Intensive", "ram_increase_mib (MiB)", "0,0078", "0,0078", "0,0000", "0,0078", "0,0078", "0,0078", "0,0078"],
            ["CPU Intensive", "duration_sec (detik)", "7,3519", "7,0963", "3,5585", "4,9852", "9,5237", "2,8140", "17,0142"],
            ["Memory Intensive", "cpu_percent_norm (%)", "4,9126", "4,9161", "0,1225", "4,8506", "4,9821", "4,6240", "5,2265"],
            ["Memory Intensive", "ram_increase_mib (MiB)", "152,3780", "152,2969", "69,1609", "105,9326", "198,2851", "60,3555", "244,1641"],
            ["Memory Intensive", "duration_sec (detik)", "1,4592", "1,4637", "0,6493", "1,0258", "1,9798", "0,5333", "2,4707"],
            ["Mixed Workload", "cpu_percent_norm (%)", "16,8212", "16,9687", "1,0997", "16,2010", "17,6764", "13,5119", "18,4417"],
            ["Mixed Workload", "ram_increase_mib (MiB)", "24,0487", "22,8946", "10,4345", "16,2998", "31,1719", "10,3867", "38,2969"],
            ["Mixed Workload", "duration_sec (detik)", "2,2499", "1,8869", "1,5623", "0,8748", "2,7615", "0,6068", "5,8668"],
        ],
        font_size=8.2,
    )
    doc.add_paragraph("")
    _add_p(
        doc,
        "Hasil EDA (Gambar 1) memperlihatkan bahwa CPU Intensive dan Memory Intensive bekerja pada ~1 logical core (~4,9% kapasitas CPU), sedangkan Mixed Workload beroperasi pada ~3,4 logical core (16,82%). Metode IQR per workload mendeteksi 7 outlier alami (termasuk durasi 17,0142 detik pada CPU Intensive 100M dan 5,8668 detik pada Mixed Workload 1000×1000); seluruhnya merupakan variasi sah penjadwalan sistem operasi sehingga tetap dipertahankan.",
    )
    _add_figure(doc, FIG13 / "fig4_boxplot_outlier.png", "Gambar 1. Boxplot penyebaran data dan deteksi outlier (metode IQR) per jenis workload.", 6.3)

    doc.add_heading("3.2 Distribusi Probabilitas, Simulasi Monte Carlo, dan Pengujian Hipotesis", level=2)
    _add_p(
        doc,
        "Variabel kinerja yang diukur bersifat kontinu sehingga distribusi diskrit Poisson dan Binomial tidak sesuai. Uji Shapiro–Wilk menunjukkan cpu_percent_norm pada Memory Intensive konsisten dengan Normal (W = 0,9712; p = 0,3933), sedangkan CPU Intensive (p = 0,0034) dan Mixed Workload (p = 0,0190) miring ke kiri. Pada level workload agregat, ram_increase_mib (multimodal 4 klaster) dan duration_sec menolak distribusi Normal maupun Eksponensial (parametric bootstrap KS B = 2.000 dengan koreksi (b+1)/(B+1), p_boot = 0,0005 < 0,05).",
    )
    _add_p(
        doc,
        "Simulasi Monte Carlo (N = 10.000) dengan parameter empiris (Tabel 2, Gambar 2) menghasilkan peluang melampaui P90 empiris sebesar 11,92% pada Memory Intensive 32M (teori 12,56%) dan 14,55% pada Mixed Workload 1000×1000 (teori 14,75%). Namun, pada CPU Intensive 100M, model Normal menghasilkan 42,70% (teori 43,72%) karena nilai ekstrem 17,0142 detik menarik mean ke 12,0723 detik (sangat dekat dengan P90 = 12,3484 detik), sehingga pendekatan Normal tidak andal pada skenario tersebut.",
    )
    _add_p(
        doc,
        "Untuk menguji perbedaan waktu pemrosesan antar empat ukuran input (α = 0,05), asumsi normalitas residual (Shapiro–Wilk p <= 0,0028) dan homogenitas varians pada Mixed Workload (Levene p = 1,23 × 10⁻⁸) tidak terpenuhi, sehingga diterapkan uji Kruskal–Wallis. Ketiga workload menolak H0 dengan statistik identik H = 36,5854 (p_Holm = 1,69 × 10⁻⁷) karena tidak ada tumpang-tindih peringkat antar-4 ukuran input, dan seluruh 18 pasangan post-hoc Mann–Whitney U (koreksi Holm) signifikan (p_adj = 0,0011).",
    )
    _add_p(doc, "Tabel 2. Estimasi Parameter (CI 95%), Simulasi Monte Carlo (N = 10.000), dan Uji Kruskal–Wallis", justify=False, bold_prefix="")
    _add_styled_table(
        doc,
        ["Workload (Beban Puncak)", "CI 95% Mean CPU (%)", "Simulasi Durasi P(>P90)", "Kruskal–Wallis H", "p_Holm", "Post-Hoc Mann–Whitney (Holm)"],
        [
            ["CPU Intensive (100M)", "4,9645 [4,9448; 4,9841]", "0,4270 (non-normal)", "36,5854", "1,69e-07", "6/6 pasangan sig. (p_adj = 0,0011)"],
            ["Memory Intensive (32M)", "4,9126 [4,8734; 4,9517]", "0,1192 (teori 0,1256)", "36,5854", "1,69e-07", "6/6 pasangan sig. (p_adj = 0,0011)"],
            ["Mixed Workload (1000×1000)", "16,8212 [16,4694; 17,1729]", "0,1455 (teori 0,1475)", "36,5854", "1,69e-07", "6/6 pasangan sig. (p_adj = 0,0011)"],
        ],
        font_size=8.2,
    )
    doc.add_paragraph("")
    _add_figure(doc, FIG14 / "fig9_simulasi_probabilitas_p14.png", "Gambar 2. Perbandingan data empiris, simulasi Monte Carlo (N = 10.000), dan PDF Normal teoretis.", 6.3)

    doc.add_heading("3.3 Korelasi Pearson, Regresi Linear Sederhana, dan Pembahasan", level=2)
    _add_p(
        doc,
        "Hasil analisis korelasi Pearson, korelasi Spearman pendamping, regresi linear sederhana (Y = a + bX), dan diagnostik residual dirangkum pada Tabel 3 dan divisualisasikan pada Gambar 3–5.",
    )
    _add_p(doc, "Tabel 3. Ringkasan Korelasi Pearson/Spearman, Regresi Linear Sederhana, dan Diagnostik Residual", justify=False, bold_prefix="")
    _add_styled_table(
        doc,
        ["Kelompok", "Variabel X", "Pearson r (p)", "Spearman ρ", "Persamaan (Y = a + bX)", "R²", "RMSE (s)"],
        [
            ["Gabungan (N=120)", "cpu_percent_norm", "-0,2731 (0,0025)", "-0,0605", "Y = 5,1721 - 0,1669X", "0,0746", "3,3137"],
            ["Gabungan (N=120)", "ram_increase_mib", "-0,3923 (9,36e-06)", "-0,5472", "Y = 4,7076 - 0,0174X", "0,1539", "3,1685"],
            ["CPU Intensive (n=40)", "cpu_percent_norm", "0,1694 (0,2961)", "-0,0300", "Y = -41,2578 + 9,7915X", "0,0287", "3,4629"],
            ["CPU Intensive (n=40)", "ram_increase_mib", "N/A (var = 0)", "N/A", "Tidak dibangun (konstan)", "N/A", "N/A"],
            ["Memory Intensive (n=40)", "cpu_percent_norm", "-0,1128 (0,4881)", "-0,1447", "Y = 4,3971 - 0,5980X", "0,0127", "0,6370"],
            ["Memory Intensive (n=40)", "ram_increase_mib", "0,9956 (9,88e-41)", "0,9474", "Y = 0,0349 + 0,0093X", "0,9913", "0,0599"],
            ["Mixed Workload (n=40)", "cpu_percent_norm", "0,5899 (6,19e-05)", "0,6749", "Y = -11,8454 + 0,8380X", "0,3479", "1,2457"],
            ["Mixed Workload (n=40)", "ram_increase_mib", "0,9259 (1,19e-17)", "0,9435", "Y = -1,0840 + 0,1386X", "0,8573", "0,5827"],
        ],
        font_size=8.0,
    )
    doc.add_paragraph("")
    _add_figure(doc, FIG15 / "fig10_regresi_cpu_vs_duration_p15.png", "Gambar 3. Regresi linear sederhana Model 1: penggunaan CPU ternormalisasi (X1) terhadap durasi (Y).", 6.3)
    _add_figure(doc, FIG15 / "fig11_regresi_ram_vs_duration_p15.png", "Gambar 4. Regresi linear sederhana Model 2: peningkatan RAM (X2) terhadap durasi (Y).", 6.3)
    _add_figure(doc, FIG15 / "fig12_residual_diagnostik_p15.png", "Gambar 5. Plot diagnostik residual terhadap nilai prediksi untuk evaluasi linearitas dan heteroskedastisitas.", 5.8)

    _add_p(
        doc,
        "Temuan utama penelitian ini memperlihatkan efek Simpson's paradox yang nyata (Kievit et al., 2013): pada data gabungan (N = 120), baik CPU maupun RAM berkorelasi negatif lemah terhadap durasi (b = -0,1669 detik/% dan b = -0,0174 detik/MiB) karena menggabungkan CPU Intensive yang lambat (rata-rata 7,35 detik, RAM konstan 0,0078 MiB) dengan Memory Intensive yang cepat (rata-rata 1,46 detik, RAM hingga 244,16 MiB). Ketika dianalisis per workload, interpretasi parameter regresi menjadi bermakna secara fisik: pada Memory Intensive (Model 2), konstanta a = 0,0349 detik dan koefisien b = 0,0093 menunjukkan bahwa setiap kenaikan 1 MiB RAM meningkatkan waktu pemrosesan sebesar 0,0093 detik dengan R² = 0,9913 (99,13% variasi dijelaskan, RMSE = 0,0599 detik). Pada Mixed Workload, kenaikan 1 MiB RAM berasosiasi dengan kenaikan 0,1386 detik (R² = 0,8573) dan kenaikan 1% CPU berasosiasi dengan kenaikan 0,8380 detik (R² = 0,3479); nilai intercept negatif (a = -1,0840 dan a = -11,8454) adalah artefak ekstrapolasi di luar domain pengamatan, sedangkan pola melengkung pada Gambar 5 (heteroskedastisitas p = 10⁻⁶) terjadi karena kompleksitas waktu perkalian matriks O(N³) tumbuh lebih cepat daripada alokasi memori O(N²). Sebaliknya, pada CPU Intensive, penjenuhan CPU di 1 core menyebabkan korelasi CPU tidak signifikan (p = 0,2961) dan durasi terutama mengikuti jumlah iterasi.",
    )

    doc.add_heading("4. Kesimpulan", level=1)
    _add_p(
        doc,
        "Hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan sangat bergantung pada jenis beban komputasi. Peningkatan ukuran input menghasilkan perbedaan durasi yang signifikan pada ketiga workload (Kruskal–Wallis H = 36,5854; p_Holm = 1,69 × 10⁻⁷). Pemodelan gabungan mengaburkan hubungan aktual akibat Simpson's paradox, sedangkan pemodelan terkelompok membuktikan bahwa peningkatan RAM merupakan prediktor linear sangat kuat pada Memory Intensive (R² = 0,9913) dan berasosiasi kuat namun non-linear pada Mixed Workload (R² = 0,8573), sementara pada CPU Intensive waktu pemrosesan ditentukan oleh ukuran iterasi pada CPU jenuh 1 core dan RAM konstan 0,0078 MiB. Keterbatasan penelitian meliputi penggunaan satu perangkat lokal, varians RAM nol pada beban skalar, dan non-linearitas matriks; penelitian lanjutan disarankan menguji model regresi polinomial dan variasi jumlah thread paralel.",
    )

    doc.add_heading("Daftar Pustaka", level=1)
    refs = [
        "1. Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. Nature, 585, 357–362. https://doi.org/10.1038/s41586-020-2649-2",
        "2. Kievit, R. A., Frankenhuis, W. E., Waldorp, L. J., & Borsboom, D. (2013). Simpson's paradox in psychological science: a practical guide. Frontiers in Psychology, 4, 513. https://doi.org/10.3389/fpsyg.2013.00513",
        "3. McKinney, W. (2010). Data structures for statistical computing in Python. Proceedings of the 9th Python in Science Conference (SciPy 2010), 56–61. https://doi.org/10.25080/Majora-92bf1922-00a",
        "4. Montgomery, D. C., & Runger, G. C. (2014). Applied Statistics and Probability for Engineers (6th ed.). John Wiley & Sons.",
        "5. Rodola, G. (t.t.). psutil: Cross-platform lib for process and system monitoring in Python. https://psutil.readthedocs.io/",
        "6. Stoico, V., Dragomir, A. C., & Lago, P. (2025). An Empirical Study on the Performance and Energy Usage of Compiled Python Code. Proceedings of the 29th International Conference on Evaluation and Assessment in Software Engineering (EASE). Preprint: https://doi.org/10.48550/arXiv.2505.02346",
        "7. Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. Nature Methods, 17, 261–272. https://doi.org/10.1038/s41592-019-0686-2",
        "8. Walpole, R. E., Myers, R. H., Myers, S. L., & Ye, K. (2012). Probability & Statistics for Engineers & Scientists (9th ed.). Pearson.",
    ]
    for rf in refs:
        p = doc.add_paragraph(rf)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)

    doc.save(str(DOCX_OUT))
    print(f"Article DOCX saved to: {DOCX_OUT}")


def _find_edge() -> Path:
    for cand in EDGE_CANDIDATES:
        if cand.exists():
            return cand
    raise FileNotFoundError("Microsoft Edge executable not found for HTML-to-PDF conversion.")


def build_complete_report_pdf() -> None:
    PDF_OUT.parent.mkdir(parents=True, exist_ok=True)
    edge_exe = _find_edge()

    def uri(p: Path) -> str:
        return p.resolve().as_uri()

    html_content = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8" />
<title>Laporan Akhir Project INF12107 - Kelompok 5</title>
<style>
  @page {{
    size: A4;
    margin: 16mm 16mm 18mm 16mm;
  }}
  body {{
    font-family: 'Segoe UI', Calibri, Arial, sans-serif;
    font-size: 10pt;
    line-height: 1.48;
    color: #1f2937;
    margin: 0;
  }}
  .cover-banner {{
    background: linear-gradient(135deg, #16325C 0%, #1F4E8C 100%);
    color: #ffffff;
    padding: 20px 24px;
    border-radius: 6px;
    margin-bottom: 14px;
  }}
  .cover-banner .tag {{
    font-size: 9pt;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: #bfdbfe;
    font-weight: 600;
  }}
  .cover-banner h1 {{
    font-size: 15.5pt;
    margin: 6px 0 8px 0;
    line-height: 1.28;
    color: #ffffff;
    border: none;
    padding: 0;
  }}
  .cover-banner .meta {{
    font-size: 9.5pt;
    color: #e2e8f0;
  }}
  .abstract-box {{
    background: #f4f7fb;
    border-left: 4px solid #16325C;
    padding: 12px 15px;
    margin-bottom: 14px;
    border-radius: 0 4px 4px 0;
    text-align: justify;
  }}
  .abstract-box h2 {{
    margin: 0 0 6px 0;
    font-size: 11pt;
    color: #16325C;
    border: none;
    padding: 0;
  }}
  h1.sec {{
    font-size: 12.5pt;
    color: #16325C;
    border-bottom: 2px solid #16325C;
    padding-bottom: 3px;
    margin: 16px 0 8px 0;
    page-break-after: avoid;
  }}
  h2.sub {{
    font-size: 10.8pt;
    color: #1F77B4;
    margin: 11px 0 5px 0;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 7px 0;
    text-align: justify;
  }}
  ul, ol {{
    margin: 4px 0 8px 18px;
    padding: 0;
  }}
  li {{
    margin-bottom: 3px;
    text-align: justify;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 10px 0;
    font-size: 8.2pt;
    page-break-inside: avoid;
  }}
  th {{
    background: #16325C;
    color: #ffffff;
    padding: 5px 6px;
    text-align: left;
    border: 1px solid #cbd5e1;
  }}
  td {{
    padding: 4px 6px;
    border: 1px solid #cbd5e1;
  }}
  tr:nth-child(even) td {{
    background: #f8fafc;
  }}
  .num {{
    text-align: right;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }}
  .nowrap {{
    white-space: nowrap;
  }}
  .fig {{
    text-align: center;
    margin: 10px 0 12px 0;
    page-break-inside: avoid;
  }}
  .fig img {{
    max-width: 100%;
    max-height: 215px;
    border: 1px solid #e2e8f0;
    border-radius: 3px;
  }}
  .fig-lg img {{
    max-height: 270px;
  }}
  .caption {{
    font-size: 8.5pt;
    color: #475569;
    font-style: italic;
    margin-top: 3px;
  }}
  code {{
    font-family: Consolas, monospace;
    font-size: 8.6pt;
    background: #f1f5f9;
    padding: 0 3px;
    border-radius: 2px;
  }}
  .refs p {{
    font-size: 9pt;
    padding-left: 18px;
    text-indent: -18px;
    margin-bottom: 4px;
    text-align: left;
  }}
  .page-break {{
    page-break-before: always;
  }}
</style>
</head>
<body>

<div class="cover-banner">
  <div class="tag">Laporan Akhir Project • Probabilitas dan Statistika (INF12107)</div>
  <h1>Analisis Hubungan Penggunaan CPU dan RAM terhadap Waktu Pemrosesan pada Berbagai Beban Komputasi Menggunakan Python</h1>
  <div class="meta"><strong>Kelompok 5</strong> &nbsp;|&nbsp; Program Studi Teknik Informatika &nbsp;|&nbsp; Subtema: <em>Computer System Performance</em></div>
</div>

<div class="abstract-box">
  <h2>ABSTRAK</h2>
  Penelitian ini menganalisis karakteristik penggunaan <em>Central Processing Unit</em> (CPU), peningkatan <em>Random Access Memory</em> (RAM), dan waktu pemrosesan serta hubungannya pada tiga jenis beban komputasi Python (<em>CPU Intensive</em>, <em>Memory Intensive</em>, dan <em>Mixed Workload</em>). Pengukuran empiris dilakukan pada perangkat lokal (Windows 11 64-bit, Intel Core i7-12700H dengan 20 <em>logical processors</em>, RAM 16 GB, Python 3.12) menggunakan isolasi <em>subprocess</em> dan pengendalian <em>thread</em> BLAS (<code>threadpoolctl</code>) untuk 120 percobaan (3 workload &times; 4 ukuran input &times; 10 ulangan). Tahapan analisis mencakup audit kualitas data, statistika deskriptif, EDA, uji distribusi Normal dan Eksponensial (<em>parametric bootstrap</em> Kolmogorov–Smirnov), estimasi MLE &amp; CI 95%, simulasi Monte Carlo (<em>N</em> = 10.000), uji Kruskal–Wallis beserta <em>post-hoc</em> Mann–Whitney U (Holm–Bonferroni), korelasi Pearson/Spearman, serta regresi linear sederhana (<em>Y = a + bX</em>). Hasil menunjukkan seluruh 120 observasi valid tanpa <em>missing values</em> maupun duplikasi, dengan 7 <em>outlier</em> alami yang dipertahankan. Uji Kruskal–Wallis membuktikan perbedaan waktu pemrosesan yang signifikan antarukuran input di ketiga workload (<em>H</em> = 36,5854; <em>p</em><sub>Holm</sub> = 1,69 &times; 10<sup>-7</sup>; seluruh 18 pasangan <em>post-hoc</em> signifikan dengan <em>p</em><sub>adj</sub> = 0,0011). Analisis gabungan (<em>N</em> = 120) memunculkan korelasi negatif semu akibat <em>Simpson's paradox</em> (<em>r</em><sub>CPU</sub> = -0,2731, <em>R</em><sup>2</sup> = 0,0746; <em>r</em><sub>RAM</sub> = -0,3923, <em>R</em><sup>2</sup> = 0,1539). Sebaliknya, pada analisis terkelompok, peningkatan RAM berasosiasi positif sangat kuat terhadap durasi pada <em>Memory Intensive</em> (<em>r</em> = 0,9956; <em>Y</em> = 0,0349 + 0,0093<em>X</em>; <em>R</em><sup>2</sup> = 0,9913) dan <em>Mixed Workload</em> (<em>r</em> = 0,9259; <em>Y</em> = -1,0840 + 0,1386<em>X</em>; <em>R</em><sup>2</sup> = 0,8573 dengan indikasi pola non-linear), sedangkan pada <em>CPU Intensive</em> hubungan CPU tidak signifikan (<em>p</em> = 0,2961) dan model RAM tidak dibangun karena bernilai konstan pada 0,0078 MiB.
</div>

<h1 class="sec">BAB I — PENDAHULUAN</h1>
<h2 class="sub">1.1 Latar Belakang dan Fenomena</h2>
<p>Kinerja sistem komputer dalam mengeksekusi program sangat dipengaruhi oleh karakteristik beban komputasi (<em>workload</em>) dan alokasi sumber daya perangkat keras, terutama CPU dan RAM. Pada beban aritmetika skalar murni (<em>CPU Intensive</em>), proses Python <em>single-threaded</em> menjenuhkan satu <em>logical core</em> dengan tambahan memori yang nyaris konstan. Sebaliknya, pengolahan array besar di memori (<em>Memory Intensive</em>) mengalokasikan RAM fisik yang tinggi dalam waktu singkat, sedangkan perkalian matriks paralel (<em>Mixed Workload</em>) menggabungkan konsumsi memori menengah dengan eksekusi banyak <em>thread</em> BLAS. Oleh karena itu, metrik kinerja aplikasi tidak dapat digeneralisasi tanpa memperhitungkan jenis beban kerjanya.</p>

<h2 class="sub">1.2 Penelitian Terdahulu dan Kesenjangan Penelitian (<em>Research Gap</em>)</h2>
<p>Kajian komputasi ilmiah pada ekosistem Python menunjukkan bahwa pustaka numerik berbasis C dan backend BLAS seperti NumPy (Harris et al., 2020), SciPy (Virtanen et al., 2020), dan Pandas (McKinney, 2010) mengeksekusi operasi array kontinu di memori jauh lebih efisien daripada perulangan Python standar, tetapi perilaku konsumsi CPU dan memorinya bergantung pada struktur beban kerja dan manajemen <em>thread</em>. Studi empiris oleh Stoico et al. (2025) menegaskan bahwa variasi model eksekusi dan kompilasi Python menghasilkan perbedaan nyata pada waktu eksekusi, utilisasi CPU, dan jejak memori. Di sisi metodologi statistika, Kievit et al. (2013) memperingatkan bahwa penggabungan subpopulasi heterogen ke dalam satu analisis korelasi atau regresi berisiko memunculkan <em>Simpson's paradox</em>, yaitu berbaliknya arah hubungan pada data agregat dibanding hubungan di tingkat subkelompok.</p>
<p><strong>Kesenjangan penelitian (<em>research gap</em>):</strong> Penelitian kinerja Python terdahulu umumnya hanya membandingkan rata-rata waktu eksekusi antarbahasa atau kompiler tanpa memadukan pengujian distribusi probabilitas, simulasi Monte Carlo untuk risiko beban puncak, uji hipotesis non-parametrik beserta <em>post-hoc</em>, serta pembuktian empiris <em>Simpson's paradox</em> dan diagnostik residual pada regresi linear sederhana antarjenis beban kerja.</p>

<h2 class="sub">1.3 Rumusan Masalah &amp; 1.4 Tujuan Penelitian</h2>
<ol>
  <li>Bagaimana karakteristik penggunaan CPU pada berbagai jenis beban komputasi? <em>(Tujuan 1: Mengetahui profil utilisasi CPU tiap workload.)</em></li>
  <li>Bagaimana karakteristik penggunaan RAM pada berbagai jenis beban komputasi? <em>(Tujuan 2: Mengetahui profil peningkatan RAM tiap workload.)</em></li>
  <li>Bagaimana karakteristik waktu pemrosesan pada berbagai jenis beban komputasi? <em>(Tujuan 3: Menguji perbedaan durasi antarukuran input dan memodelkan peluang beban puncak.)</em></li>
  <li>Bagaimana hubungan penggunaan CPU dan RAM terhadap waktu pemrosesan? <em>(Tujuan 4: Menganalisis hubungan gabungan vs terkelompok melalui korelasi Pearson dan regresi linear sederhana.)</em></li>
</ol>

<h1 class="sec">BAB II — TINJAUAN PUSTAKA</h1>
<p>Pengukuran kinerja sistem komputer mencakup durasi <em>wall-clock</em>, utilisasi CPU proses, dan memori fisik (<em>Resident Set Size</em> / RSS) (Rodola, t.t.). Statistika deskriptif merangkum pemusatan dan penyebaran data, sedangkan EDA menggunakan histogram, <em>boxplot</em> aturan IQR (<em>Q</em><sub>1</sub> &minus; 1,5&middot;IQR dan <em>Q</em><sub>3</sub> + 1,5&middot;IQR), dan <em>scatter plot</em> (Walpole et al., 2012). Model probabilitas kontinu (Normal dan Eksponensial) dievaluasi melalui uji Shapiro–Wilk dan Kolmogorov–Smirnov; estimasi parameter menggunakan MLE serta <em>t</em>-CI 95%; dan simulasi Monte Carlo digunakan untuk mengevaluasi risiko kejadian ekstrem (Montgomery &amp; Runger, 2014). Apabila asumsi parametrik gagal, digunakan uji Kruskal–Wallis beserta <em>post-hoc</em> Mann–Whitney U berkoreksi Holm–Bonferroni, serta korelasi Pearson/Spearman dan regresi linear sederhana <em>Y = a + bX</em>.</p>

<h1 class="sec">BAB III — METODOLOGI PENELITIAN</h1>
<p>Pengukuran empiris dijalankan secara lokal pada <strong>Windows 11 64-bit</strong>, prosesor <strong>Intel Core i7-12700H</strong> (14 <em>physical cores</em>, 20 <em>logical processors</em>), <strong>RAM 16 GB (15,63 GiB)</strong>, menggunakan <strong>Python 3.12</strong> (<code>numpy</code>, <code>pandas</code>, <code>matplotlib</code>, <code>scipy</code>, <code>psutil</code>, dan <code>threadpoolctl</code>). Rancangan eksperimen terdiri atas <strong>3 workload &times; 4 ukuran input &times; 10 ulangan = 120 percobaan</strong>: (1) <em>CPU Intensive</em> (25M, 50M, 75M, 100M iterasi skalar); (2) <em>Memory Intensive</em> (8M, 16M, 24M, 32M elemen <code>float64</code>, <code>repeats=20</code>); dan (3) <em>Mixed Workload</em> (matriks 400&times;400, 600&times;600, 800&times;800, 1000&times;1000, <code>matmul_repeats=200</code>, <code>threadpoolctl(limits=4)</code>).</p>
<p>Setiap percobaan diisolasi dalam <em>subprocess</em> (<code>scripts/workload_worker.py</code> via <code>scripts/collect_dataset.py</code>) dengan mekanisme <em>handshake</em> <code>READY/DONE</code> agar waktu <em>startup</em> dan impor modul tidak terhitung, interval sampling 0,05 detik, jeda antarpercobaan 1 detik, serta batas aman RAM sistem &ge; 1024 MiB. Variabel utama yang dianalisis pada notebook terpadu <code>02_NOTEBOOK/analisis_probstat.ipynb</code> adalah <code>cpu_percent_norm</code> (<em>X</em><sub>1</sub> = <code>cpu_percent_raw / 20</code>, %), <code>ram_increase_mib</code> (<em>X</em><sub>2</sub>, MiB), dan <code>duration_sec</code> (<em>Y</em>, detik).</p>

<div class="page-break"></div>
<h1 class="sec">BAB IV — HASIL DAN PEMBAHASAN</h1>

<h2 class="sub">4.1 Hasil Data Cleaning dan Statistika Deskriptif (Pertemuan 12)</h2>
<p>Audit pada <code>01_DATASET/dataset_original.csv</code> membuktikan seluruh 120 percobaan berstatus <code>success</code> (0 gagal, 0 <em>missing values</em> kolom pengukuran, 0 duplikasi), sehingga 120 observasi dipertahankan di <code>01_DATASET/dataset_cleaned.csv</code>. Karena metrik kinerja bersifat kontinu, modus tidak informatif kecuali pada <code>ram_increase_mib</code> <em>CPU Intensive</em> yang konstan di <code>0,0078 MiB</code> (40/40 observasi).</p>

<table>
  <thead>
    <tr>
      <th>Workload (<em>n</em>=40)</th><th>Variabel</th><th class="num">Mean</th><th class="num">Median</th><th class="num">Std. Dev</th><th class="num">Varians</th><th class="num">Q1</th><th class="num">Q3</th><th class="num">Min</th><th class="num">Max</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>CPU Intensive</td><td>cpu_percent_norm (%)</td><td class="num">4,9645</td><td class="num">4,9762</td><td class="num">0,0616</td><td class="num">0,0038</td><td class="num">4,9327</td><td class="num">5,0137</td><td class="num">4,7881</td><td class="num">5,0496</td></tr>
    <tr><td>CPU Intensive</td><td>ram_increase_mib (MiB)</td><td class="num">0,0078</td><td class="num">0,0078</td><td class="num">0,0000</td><td class="num">0,0000</td><td class="num">0,0078</td><td class="num">0,0078</td><td class="num">0,0078</td><td class="num">0,0078</td></tr>
    <tr><td>CPU Intensive</td><td>duration_sec (detik)</td><td class="num">7,3519</td><td class="num">7,0963</td><td class="num">3,5585</td><td class="num">12,6626</td><td class="num">4,9852</td><td class="num">9,5237</td><td class="num">2,8140</td><td class="num">17,0142</td></tr>
    <tr><td>Memory Intensive</td><td>cpu_percent_norm (%)</td><td class="num">4,9126</td><td class="num">4,9161</td><td class="num">0,1225</td><td class="num">0,0150</td><td class="num">4,8506</td><td class="num">4,9821</td><td class="num">4,6240</td><td class="num">5,2265</td></tr>
    <tr><td>Memory Intensive</td><td>ram_increase_mib (MiB)</td><td class="num">152,3780</td><td class="num">152,2969</td><td class="num">69,1609</td><td class="num">4783,2360</td><td class="num">105,9326</td><td class="num">198,2851</td><td class="num">60,3555</td><td class="num">244,1641</td></tr>
    <tr><td>Memory Intensive</td><td>duration_sec (detik)</td><td class="num">1,4592</td><td class="num">1,4637</td><td class="num">0,6493</td><td class="num">0,4216</td><td class="num">1,0258</td><td class="num">1,9798</td><td class="num">0,5333</td><td class="num">2,4707</td></tr>
    <tr><td>Mixed Workload</td><td>cpu_percent_norm (%)</td><td class="num">16,8212</td><td class="num">16,9687</td><td class="num">1,0997</td><td class="num">1,2094</td><td class="num">16,2010</td><td class="num">17,6764</td><td class="num">13,5119</td><td class="num">18,4417</td></tr>
    <tr><td>Mixed Workload</td><td>ram_increase_mib (MiB)</td><td class="num">24,0487</td><td class="num">22,8946</td><td class="num">10,4345</td><td class="num">108,8789</td><td class="num">16,2998</td><td class="num">31,1719</td><td class="num">10,3867</td><td class="num">38,2969</td></tr>
    <tr><td>Mixed Workload</td><td>duration_sec (detik)</td><td class="num">2,2499</td><td class="num">1,8869</td><td class="num">1,5623</td><td class="num">2,4408</td><td class="num">0,8748</td><td class="num">2,7615</td><td class="num">0,6068</td><td class="num">5,8668</td></tr>
  </tbody>
</table>

<h2 class="sub">4.2 Hasil Eksplorasi dan Visualisasi Data (Pertemuan 13)</h2>
<p>Histogram dan <em>scatter plot</em> menunjukkan dua profil eksekusi yang kontras: <em>CPU Intensive</em> dan <em>Memory Intensive</em> bekerja pada ~1 <em>logical core</em> (~4,9%), sedangkan <em>Mixed Workload</em> bekerja pada ~3,4 <em>logical core</em> (~16,8%). Metode IQR per workload mendeteksi <strong>7 outlier alami</strong> (termasuk 17,0142s pada <em>CPU Intensive 100M</em> dan 5,8668s pada <em>Mixed Workload 1000&times;1000</em>) akibat fluktuasi penjadwalan sistem operasi; seluruhnya sah dan dipertahankan.</p>

<div class="fig">
  <img src="{uri(FIG13 / 'fig1_distribusi_cpu_norm.png')}" alt="Histogram CPU" />
  <div class="caption">Gambar 4.1. Histogram distribusi <code>cpu_percent_norm</code> per jenis workload.</div>
</div>
<div class="fig">
  <img src="{uri(FIG13 / 'fig4_boxplot_outlier.png')}" alt="Boxplot Outlier" />
  <div class="caption">Gambar 4.2. Boxplot penyebaran dan identifikasi 7 outlier metode IQR per jenis workload.</div>
</div>
<div class="fig">
  <img src="{uri(FIG13 / 'fig7_input_vs_duration_per_workload.png')}" alt="Input vs Duration" />
  <div class="caption">Gambar 4.3. Hubungan ukuran input terhadap waktu pemrosesan pada masing-masing workload.</div>
</div>

<h2 class="sub">4.3 Distribusi Probabilitas, Estimasi Parameter, Simulasi, dan Uji Hipotesis (Pertemuan 14)</h2>
<ul>
  <li><strong>Distribusi Probabilitas:</strong> <code>cpu_percent_norm</code> pada <em>Memory Intensive</em> konsisten Normal (Shapiro–Wilk <em>W</em> = 0,9712; <em>p</em> = 0,3933), sedangkan <em>CPU Intensive</em> (<em>p</em> = 0,0034) dan <em>Mixed Workload</em> (<em>p</em> = 0,0190) menyimpang di ekor kiri. Uji KS Eksponensial (<em>parametric bootstrap</em> 2.000 iterasi, koreksi (<em>b</em>+1)/(<em>B</em>+1)) menolak Eksponensial pada seluruh variabel kontinu (<em>p</em><sub>boot</sub> = 0,0005).</li>
  <li><strong>Estimasi Parameter &amp; Simulasi Monte Carlo (<em>N</em> = 10.000):</strong> Peluang simulasi melampaui P90 empiris pada beban puncak adalah 11,92% (<em>Memory 32M</em>, teori 12,56%) dan 14,55% (<em>Mixed 1000&times;1000</em>, teori 14,75%), sedangkan <em>CPU Intensive 100M</em> menghasilkan 42,70% karena ketidakcocokan asumsi Normal (ditarik nilai ekstrem 17,0142s) sehingga tidak andal sebagai estimasi probabilitas operasional.</li>
  <li><strong>Pengujian Hipotesis (&alpha; = 0,05):</strong> Uji asumsi normalitas residual (Shapiro–Wilk <em>p</em> &le; 0,0028) dan homogenitas varians (Levene <em>Mixed</em> <em>p</em> = 1,23 &times; 10<sup>-8</sup>) gagal, sehingga digunakan <strong>Kruskal–Wallis</strong>. Ketiga workload menolak H<sub>0</sub> (<em>H</em> = 36,5854; <em>p</em><sub>Holm</sub> = 1,69 &times; 10<sup>-7</sup>; nilai <em>H</em> identik karena nol tumpang-tindih peringkat antar-4 ukuran input) dan seluruh 18 pasangan <em>post-hoc</em> Mann–Whitney U (Holm) signifikan (<em>p</em><sub>adj</sub> = 0,0011).</li>
</ul>

<table>
  <thead>
    <tr>
      <th>Kelompok Estimasi / Uji</th><th>Variabel</th><th class="num"><em>n</em></th><th class="num">&mu;&#770; / Mean</th><th class="num">&sigma;&#770;<sub>MLE</sub></th><th class="num">Std. Sampel</th><th>CI 95% Mean</th><th class="num">Sim. P(&gt;P90)</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>CPU Intensive</td><td>cpu_percent_norm</td><td class="num">40</td><td class="num">4,9645</td><td class="num">0,0608</td><td class="num">0,0616</td><td>[4,9448 ; 4,9841]</td><td class="num">0,1522</td></tr>
    <tr><td>Memory Intensive</td><td>cpu_percent_norm</td><td class="num">40</td><td class="num">4,9126</td><td class="num">0,1210</td><td class="num">0,1225</td><td>[4,8734 ; 4,9517]</td><td class="num">0,1269</td></tr>
    <tr><td>Mixed Workload</td><td>cpu_percent_norm</td><td class="num">40</td><td class="num">16,8212</td><td class="num">1,0859</td><td class="num">1,0997</td><td>[16,4694 ; 17,1729]</td><td class="num">0,1745</td></tr>
    <tr><td>CPU Intensive (100M)</td><td>duration_sec</td><td class="num">10</td><td class="num">12,0723</td><td class="num">1,6576</td><td class="num">1,7472</td><td>[10,8224 ; 13,3222]</td><td class="num">0,4270*</td></tr>
    <tr><td>Memory Intensive (32M)</td><td>duration_sec</td><td class="num">10</td><td class="num">2,3156</td><td class="num">0,0739</td><td class="num">0,0779</td><td>[2,2599 ; 2,3713]</td><td class="num">0,1192</td></tr>
    <tr><td>Mixed Workload (1000)</td><td>duration_sec</td><td class="num">10</td><td class="num">4,6448</td><td class="num">0,7468</td><td class="num">0,7872</td><td>[4,0817 ; 5,2080]</td><td class="num">0,1455</td></tr>
  </tbody>
</table>

<div class="fig fig-lg">
  <img src="{uri(FIG14 / 'fig9_simulasi_probabilitas_p14.png')}" alt="Simulasi Monte Carlo" />
  <div class="caption">Gambar 4.4. Perbandingan histogram empiris, simulasi Monte Carlo (N = 10.000), dan PDF Normal teoretis SciPy.</div>
</div>

<h2 class="sub">4.4 Korelasi Pearson dan Regresi Linear Sederhana (Pertemuan 15)</h2>

<table style="font-size: 7.7pt;">
  <thead>
    <tr>
      <th>Kelompok</th><th>Model (<em>X &rarr; Y</em>)</th><th class="num">Pearson <em>r</em></th><th class="num"><em>p</em>-value</th><th class="num">Spearman &rho;</th><th>Persamaan Regresi</th><th class="num"><em>R</em><sup>2</sup></th><th class="num">RMSE</th><th>Diagnostik Residual</th>
    </tr>
  </thead>
  <tbody>
    <tr><td class="nowrap">Gabungan (<em>N</em>=120)</td><td class="nowrap">CPU &rarr; Durasi</td><td class="num">-0,2731</td><td class="num">0,0025</td><td class="num">-0,0605</td><td class="nowrap">Y = 5,1721 - 0,1669X</td><td class="num">0,0746</td><td class="num">3,3137</td><td>Non-normal &amp; hetero.</td></tr>
    <tr><td class="nowrap">Gabungan (<em>N</em>=120)</td><td class="nowrap">RAM &rarr; Durasi</td><td class="num">-0,3923</td><td class="num">9,36e-06</td><td class="num">-0,5472</td><td class="nowrap">Y = 4,7076 - 0,0174X</td><td class="num">0,1539</td><td class="num">3,1685</td><td>Non-normal &amp; hetero.</td></tr>
    <tr><td class="nowrap">CPU Intensive</td><td class="nowrap">CPU &rarr; Durasi</td><td class="num">0,1694</td><td class="num">0,2961</td><td class="num">-0,0300</td><td class="nowrap">Y = -41,2578 + 9,7915X</td><td class="num">0,0287</td><td class="num">3,4629</td><td>Tidak signifikan</td></tr>
    <tr><td class="nowrap">CPU Intensive</td><td class="nowrap">RAM &rarr; Durasi</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td>Tidak dibangun (var=0)</td><td class="num">—</td><td class="num">—</td><td>RAM konstan 0,0078 MiB</td></tr>
    <tr><td class="nowrap">Memory Intensive</td><td class="nowrap">CPU &rarr; Durasi</td><td class="num">-0,1128</td><td class="num">0,4881</td><td class="num">-0,1447</td><td class="nowrap">Y = 4,3971 - 0,5980X</td><td class="num">0,0127</td><td class="num">0,6370</td><td>Tidak signifikan</td></tr>
    <tr><td class="nowrap"><strong>Memory Intensive</strong></td><td class="nowrap"><strong>RAM &rarr; Durasi</strong></td><td class="num"><strong>0,9956</strong></td><td class="num"><strong>9,88e-41</strong></td><td class="num"><strong>0,9474</strong></td><td class="nowrap"><strong>Y = 0,0349 + 0,0093X</strong></td><td class="num"><strong>0,9913</strong></td><td class="num"><strong>0,0599</strong></td><td>Sangat kuat (<em>p</em><sub>SW</sub>=0,0048)</td></tr>
    <tr><td class="nowrap">Mixed Workload</td><td class="nowrap">CPU &rarr; Durasi</td><td class="num">0,5899</td><td class="num">6,19e-05</td><td class="num">0,6749</td><td class="nowrap">Y = -11,8454 + 0,8380X</td><td class="num">0,3479</td><td class="num">1,2457</td><td>Non-normal &amp; hetero.</td></tr>
    <tr><td class="nowrap"><strong>Mixed Workload</strong></td><td class="nowrap"><strong>RAM &rarr; Durasi</strong></td><td class="num"><strong>0,9259</strong></td><td class="num"><strong>1,19e-17</strong></td><td class="num"><strong>0,9435</strong></td><td class="nowrap">Y = -1,0840 + 0,1386X</td><td class="num"><strong>0,8573</strong></td><td class="num">0,5827</td><td>Melengkung &amp; hetero.</td></tr>
  </tbody>
</table>

<div class="fig">
  <img src="{uri(FIG15 / 'fig10_regresi_cpu_vs_duration_p15.png')}" alt="Regresi CPU" />
  <div class="caption">Gambar 4.5. Garis regresi linear sederhana Model 1 (CPU ternormalisasi terhadap durasi).</div>
</div>
<div class="fig">
  <img src="{uri(FIG15 / 'fig11_regresi_ram_vs_duration_p15.png')}" alt="Regresi RAM" />
  <div class="caption">Gambar 4.6. Garis regresi linear sederhana Model 2 (peningkatan RAM terhadap durasi).</div>
</div>
<div class="fig">
  <img src="{uri(FIG15 / 'fig12_residual_diagnostik_p15.png')}" alt="Diagnostik Residual" />
  <div class="caption">Gambar 4.7. Plot diagnostik residual terhadap nilai prediksi pada empat model utama.</div>
</div>

<h2 class="sub">4.5 Pembahasan Menyeluruh dan Interpretasi Parameter (<em>X</em>, <em>Y</em>, <em>a</em>, <em>b</em>, <em>R</em><sup>2</sup>)</h2>
<p>Penggabungan tiga beban kerja (<em>N</em> = 120) memicu <em>Simpson's paradox</em> (Kievit et al., 2013): slope regresi menjadi negatif semu (<em>b</em> = -0,1669 detik/% dan <em>b</em> = -0,0174 detik/MiB) karena mencampur <em>CPU Intensive</em> yang lambat namun ber-RAM konstan 0,0078 MiB dengan <em>Memory Intensive</em> yang cepat namun ber-RAM besar. Pada analisis per workload, interpretasi parameter menunjukkan makna nyata:</p>
<ul>
  <li><strong>Memory Intensive (Model 2):</strong> <em>Y</em> = 0,0349 + 0,0093<em>X</em><sub>2</sub>. Konstanta <em>a</em> = 0,0349 detik adalah estimasi waktu dasar teoretis saat <em>X</em><sub>2</sub> = 0, sedangkan koefisien <em>b</em> = 0,0093 berarti setiap kenaikan 1 MiB RAM menambah durasi sebesar 0,0093 detik (~0,93 detik per 100 MiB). Koefisien determinasi <em>R</em><sup>2</sup> = 0,9913 membuktikan 99,13% variasi durasi dijelaskan secara linear oleh RAM.</li>
  <li><strong>Mixed Workload:</strong> Kenaikan 1 MiB RAM berasosiasi dengan kenaikan durasi 0,1386 detik (<em>R</em><sup>2</sup> = 0,8573) dan kenaikan 1% CPU berasosiasi dengan kenaikan 0,8380 detik (<em>R</em><sup>2</sup> = 0,3479). Intercept negatif pada kedua model hanyalah ekstrapolasi luar domain, sedangkan lengkungan residual pada Gambar 4.7 terjadi karena kompleksitas waktu perkalian matriks <em>O</em>(<em>N</em><sup>3</sup>) melampaui pertumbuhan kebutuhan memori <em>O</em>(<em>N</em><sup>2</sup>).</li>
  <li><strong>CPU Intensive:</strong> CPU jenuh pada ~1 <em>logical core</em> sehingga variasi persentase CPU tidak signifikan memprediksi durasi (<em>p</em> = 0,2961); durasi sepenuhnya didorong oleh jumlah iterasi dengan RAM konstan 0,0078 MiB.</li>
</ul>

<h1 class="sec">BAB V — KESIMPULAN DAN SARAN</h1>
<ol>
  <li><strong>Karakteristik Sumber Daya:</strong> <em>CPU Intensive</em> (4,9645%) dan <em>Memory Intensive</em> (4,9126%) bekerja pada ~1 core; <em>Mixed Workload</em> memanfaatkan 4 <em>thread</em> BLAS (16,8212%). Peningkatan RAM konstan pada <em>CPU Intensive</em> (0,0078 MiB) dan berklaster hingga 244,1641 MiB pada <em>Memory Intensive</em>.</li>
  <li><strong>Pengaruh Ukuran Input:</strong> Ukuran input memengaruhi waktu pemrosesan secara sangat signifikan di ketiga workload (Kruskal–Wallis <em>H</em> = 36,5854; <em>p</em><sub>Holm</sub> = 1,69 &times; 10<sup>-7</sup>).</li>
  <li><strong>Hubungan CPU &amp; RAM terhadap Durasi:</strong> Sangat bergantung pada tipe workload. Peningkatan RAM adalah prediktor linear sangat kuat pada <em>Memory Intensive</em> (<em>R</em><sup>2</sup> = 0,9913) dan berasosiasi kuat namun non-linear pada <em>Mixed Workload</em> (<em>R</em><sup>2</sup> = 0,8573).</li>
  <li><strong>Keterbatasan &amp; Saran:</strong> Keterbatasan mencakup pengujian pada satu perangkat lokal, varians RAM nol pada beban skalar, dan non-linearitas matriks. Penelitian lanjutan disarankan menguji regresi polinomial untuk operasi matriks serta memvariasikan jumlah <em>thread</em> pada beban CPU.</li>
</ol>

<h1 class="sec">DAFTAR PUSTAKA</h1>
<div class="refs">
  <p>1. Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. <em>Nature</em>, 585, 357–362. https://doi.org/10.1038/s41586-020-2649-2</p>
  <p>2. Kievit, R. A., Frankenhuis, W. E., Waldorp, L. J., &amp; Borsboom, D. (2013). Simpson's paradox in psychological science: a practical guide. <em>Frontiers in Psychology</em>, 4, 513. https://doi.org/10.3389/fpsyg.2013.00513</p>
  <p>3. McKinney, W. (2010). Data structures for statistical computing in Python. <em>Proceedings of the 9th Python in Science Conference (SciPy 2010)</em>, 56–61. https://doi.org/10.25080/Majora-92bf1922-00a</p>
  <p>4. Montgomery, D. C., &amp; Runger, G. C. (2014). <em>Applied Statistics and Probability for Engineers</em> (6th ed.). John Wiley &amp; Sons.</p>
  <p>5. Rodola, G. (t.t.). <em>psutil: Cross-platform lib for process and system monitoring in Python</em>. https://psutil.readthedocs.io/</p>
  <p>6. Stoico, V., Dragomir, A. C., &amp; Lago, P. (2025). An Empirical Study on the Performance and Energy Usage of Compiled Python Code. <em>Proceedings of EASE 2025</em>. https://doi.org/10.48550/arXiv.2505.02346</p>
  <p>7. Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. <em>Nature Methods</em>, 17, 261–272. https://doi.org/10.1038/s41592-019-0686-2</p>
  <p>8. Walpole, R. E., Myers, R. H., Myers, S. L., &amp; Ye, K. (2012). <em>Probability &amp; Statistics for Engineers &amp; Scientists</em> (9th ed.). Pearson.</p>
</div>

</body>
</html>
"""
    HTML_TMP.write_text(html_content, encoding="utf-8")
    try:
        cmd = [
            str(edge_exe),
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={PDF_OUT.resolve()}",
            HTML_TMP.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0 or not PDF_OUT.exists():
            raise RuntimeError(f"Edge PDF export failed (code={res.returncode}): {res.stderr}")
    finally:
        HTML_TMP.unlink(missing_ok=True)
    print(f"Complete Report PDF saved to: {PDF_OUT}")


def main() -> None:
    build_article_docx()
    build_complete_report_pdf()


if __name__ == "__main__":
    main()
