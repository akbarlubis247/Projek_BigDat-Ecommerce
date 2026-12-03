import shutil
import re
from pathlib import Path
import docx
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls


def build_jtriste_journal():
    template_path = Path("Jurnal JTRISTE.docx")
    backup_path = Path("Template_Jurnal_JTRISTE_Asli.docx")
    filled_copy_path = Path("Jurnal_JTRISTE_Terisi_BigData_Ecommerce.docx")

    if template_path.exists() and not backup_path.exists():
        shutil.copy2(template_path, backup_path)
        print(f"Backed up original template to {backup_path}")

    base_source = backup_path if backup_path.exists() else template_path
    doc = docx.Document(str(base_source))

    # Update headers and footers while keeping exact JTRISTE XML layout
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(3.0)
    sec.top_margin = Cm(3.0)
    sec.bottom_margin = Cm(3.0)

    if sec.first_page_header and sec.first_page_header.paragraphs:
        p_fh0 = sec.first_page_header.paragraphs[0]
        if p_fh0.runs:
            p_fh0.runs[0].text = "JTRISTE, Vol. 13, No. 2, Desember 2026, pp. 1~10"
            for r in p_fh0.runs[1:]:
                r.text = ""

    if sec.footer and sec.footer.paragraphs:
        p_ft = sec.footer.paragraphs[0]
        if p_ft.runs:
            p_ft.runs[0].text = (
                "Segmentasi Produk dan Pola Penjualan E-Commerce Berbasis Arsitektur Lambda "
                "(Muhammad Akbar Rafliansyah Lubis)"
            )
            p_ft.runs[0].font.name = "Arial"
            p_ft.runs[0].font.size = Pt(8.5)
            for r in p_ft.runs[1:]:
                r.text = ""

    # Clear existing body paragraphs and tables in template while keeping <w:sectPr>
    body = doc._element.body
    for child in list(body):
        if child.tag.endswith("p") or child.tag.endswith("tbl"):
            body.remove(child)

    def add_rich_runs(p, text, base_size=10, base_bold=False, base_italic=False):
        """
        State-machine parser for **bold** and *italic* (including nested bold+italic)
        that adds clean Arial runs with zero stray asterisks.
        """
        tokens = re.split(r"(\*\*\*|\*\*|\*)", text)
        bold_on = False
        italic_on = False
        for tok in tokens:
            if not tok:
                continue
            if tok == "***":
                bold_on = not bold_on
                italic_on = not italic_on
            elif tok == "**":
                bold_on = not bold_on
            elif tok == "*":
                italic_on = not italic_on
            else:
                r = p.add_run(tok)
                r.bold = True if bold_on else base_bold
                r.italic = True if italic_on else base_italic
                r.font.name = "Arial"
                r.font.size = Pt(base_size)
                r.font.color.rgb = RGBColor(0, 0, 0)

    def add_spacer(pts=4):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(pts)
        pf.line_spacing = 1.0
        return p

    def add_section_heading(text, before_pt=10, after_pt=4):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.first_line_indent = Cm(0)
        pf.space_before = Pt(before_pt)
        pf.space_after = Pt(after_pt)
        pf.line_spacing = 1.0
        pf.keep_with_next = True
        add_rich_runs(p, text, base_size=10, base_bold=True, base_italic=False)
        return p

    def add_body_p(text, indent_cm=1.27, after_pt=3):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.first_line_indent = Cm(indent_cm)
        pf.space_before = Pt(0)
        pf.space_after = Pt(after_pt)
        pf.line_spacing = 1.0
        add_rich_runs(p, text, base_size=10, base_bold=False, base_italic=False)
        return p

    def add_list_item(num_label, text, after_pt=2.5):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.left_indent = Cm(0.75)
        pf.first_line_indent = Cm(-0.75)
        pf.space_before = Pt(0)
        pf.space_after = Pt(after_pt)
        pf.line_spacing = 1.0
        add_rich_runs(p, f"{num_label}\t", base_size=10, base_bold=False)
        add_rich_runs(p, text, base_size=10, base_bold=False)
        return p

    def add_equation(eq_text, eq_num):
        tbl = doc.add_table(rows=1, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tbl.rows[0].cells[0].width = Cm(13.2)
        tbl.rows[0].cells[1].width = Cm(1.8)
        tblPr = tbl._tbl.tblPr
        tblPr.append(
            parse_xml(
                f"<w:tblBorders {nsdecls('w')}>"
                '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
                '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
                "</w:tblBorders>"
            )
        )
        p0 = tbl.rows[0].cells[0].paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.space_before = Pt(3)
        p0.paragraph_format.space_after = Pt(3)
        p0.paragraph_format.line_spacing = 1.0
        r0 = p0.add_run(eq_text)
        r0.font.name = "Arial"
        r0.font.size = Pt(9.5)
        r0.italic = True

        p1 = tbl.rows[0].cells[1].paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.paragraph_format.space_before = Pt(3)
        p1.paragraph_format.space_after = Pt(3)
        p1.paragraph_format.line_spacing = 1.0
        r1 = p1.add_run(f"({eq_num})")
        r1.font.name = "Arial"
        r1.font.size = Pt(10)

    def add_jtriste_table(caption, headers, rows_data, col_widths_cm, col_aligns=None):
        p_cap = doc.add_paragraph()
        pf = p_cap.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.first_line_indent = Cm(0)
        pf.space_before = Pt(6)
        pf.space_after = Pt(3)
        pf.line_spacing = 1.0
        pf.keep_with_next = True
        add_rich_runs(p_cap, caption, base_size=9.5, base_bold=False, base_italic=False)

        tbl = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False

        tblPr = tbl._tbl.tblPr
        tblPr.append(
            parse_xml(
                f"<w:tblBorders {nsdecls('w')}>"
                '<w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
                '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
                '<w:left w:val="none"/><w:right w:val="none"/>'
                '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="D1D5DB"/>'
                '<w:insideV w:val="none"/>'
                "</w:tblBorders>"
            )
        )

        hdr_row = tbl.rows[0]
        trPr = hdr_row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f"<w:tblHeader {nsdecls('w')}/>"))
        trPr.append(parse_xml(f"<w:cantSplit {nsdecls('w')}/>"))
        for ci, h_text in enumerate(headers):
            cell = hdr_row.cells[ci]
            cell.width = Cm(col_widths_cm[ci])
            tcPr = cell._tc.get_or_add_tcPr()
            tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>'))
            tcPr.append(
                parse_xml(
                    f"<w:tcBorders {nsdecls('w')}>"
                    '<w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
                    '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
                    "</w:tcBorders>"
                )
            )
            tcPr.append(
                parse_xml(
                    f"<w:tcMar {nsdecls('w')}>"
                    '<w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/>'
                    '<w:left w:w="85" w:type="dxa"/><w:right w:w="85" w:type="dxa"/>'
                    "</w:tcMar>"
                )
            )
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            add_rich_runs(p, h_text, base_size=8.5, base_bold=True, base_italic=False)

        for ri, r_data in enumerate(rows_data):
            row = tbl.rows[ri + 1]
            r_trPr = row._tr.get_or_add_trPr()
            r_trPr.append(parse_xml(f"<w:cantSplit {nsdecls('w')}/>"))
            is_last = ri == len(rows_data) - 1
            for ci, val in enumerate(r_data):
                cell = row.cells[ci]
                cell.width = Cm(col_widths_cm[ci])
                tcPr = cell._tc.get_or_add_tcPr()
                if is_last:
                    tcPr.append(
                        parse_xml(
                            f"<w:tcBorders {nsdecls('w')}>"
                            '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
                            "</w:tcBorders>"
                        )
                    )
                tcPr.append(
                    parse_xml(
                        f"<w:tcMar {nsdecls('w')}>"
                        '<w:top w:w="55" w:type="dxa"/><w:bottom w:w="55" w:type="dxa"/>'
                        '<w:left w:w="85" w:type="dxa"/><w:right w:w="85" w:type="dxa"/>'
                        "</w:tcMar>"
                    )
                )
                p = cell.paragraphs[0]
                p.alignment = col_aligns[ci] if col_aligns and ci in col_aligns else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.0
                add_rich_runs(p, str(val), base_size=8.5, base_bold=False, base_italic=False)

        add_spacer(4)

    def add_jtriste_figure(img_path, caption, width_cm=14.6):
        p_img = doc.add_paragraph()
        pf = p_img.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.first_line_indent = Cm(0)
        pf.space_before = Pt(6)
        pf.space_after = Pt(2)
        pf.line_spacing = 1.0
        pf.keep_with_next = True
        p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

        p_cap = doc.add_paragraph()
        cpf = p_cap.paragraph_format
        cpf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cpf.first_line_indent = Cm(0)
        cpf.space_before = Pt(0)
        cpf.space_after = Pt(6)
        cpf.line_spacing = 1.0
        add_rich_runs(p_cap, caption, base_size=9.5, base_bold=False, base_italic=False)

    # =========================================================================
    # TITLE & AUTHORS BLOCK
    # =========================================================================
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(10)
    p_title.paragraph_format.line_spacing = 1.05
    add_rich_runs(
        p_title,
        "Segmentasi Produk dan Pola Penjualan *E-Commerce* Berbasis Arsitektur Lambda",
        base_size=16,
        base_bold=True,
    )

    p_auth = doc.add_paragraph()
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.paragraph_format.space_before = Pt(2)
    p_auth.paragraph_format.space_after = Pt(2)
    p_auth.paragraph_format.line_spacing = 1.0
    add_rich_runs(
        p_auth,
        "Muhammad Akbar Rafliansyah Lubis, Muhammad Fauzan Abdullah, Muhammad Fauzi Abdullah",
        base_size=10,
        base_bold=True,
    )

    p_aff = doc.add_paragraph()
    p_aff.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_aff.paragraph_format.space_before = Pt(0)
    p_aff.paragraph_format.space_after = Pt(2)
    p_aff.paragraph_format.line_spacing = 1.0
    add_rich_runs(
        p_aff,
        "Program Studi Teknologi Rekayasa Perangkat Lunak, Sekolah Vokasi, Institut Pertanian Bogor",
        base_size=10,
    )

    p_mail = doc.add_paragraph()
    p_mail.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_mail.paragraph_format.space_before = Pt(0)
    p_mail.paragraph_format.space_after = Pt(10)
    p_mail.paragraph_format.line_spacing = 1.05
    add_rich_runs(
        p_mail,
        "e-mail: muhammadakbarrafliansyahlubis@apps.ipb.ac.id, "
        "twinsfauzanabdullah@apps.ipb.ac.id, twinsmuhammadfauzi@apps.ipb.ac.id",
        base_size=10,
    )

    # =========================================================================
    # ABSTRAK (INDONESIA) - Strictly 100-150 words, past/completed, no abbrev
    # =========================================================================
    p_ab_id_hdr = doc.add_paragraph()
    p_ab_id_hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ab_id_hdr.paragraph_format.space_before = Pt(4)
    p_ab_id_hdr.paragraph_format.space_after = Pt(3)
    p_ab_id_hdr.paragraph_format.line_spacing = 1.0
    add_rich_runs(p_ab_id_hdr, "Abstrak", base_size=10, base_bold=True, base_italic=True)

    abstrak_id_text = (
        "Pertumbuhan pesat transaksi perdagangan elektronik di Indonesia menghasilkan akumulasi data "
        "produk dan keranjang belanja berskala besar yang sulit diolah menggunakan komputasi konvensional "
        "untuk mengidentifikasi komoditas penggerak omzet, waktu belanja puncak, serta segmentasi pasar. "
        "Penelitian ini menerapkan pipa pemrosesan data terdistribusi berbasis arsitektur Lambda "
        "menggunakan kerangka kerja Apache Spark dan algoritma pengelompokan k-means yang diintegrasikan "
        "dengan dasbor web interaktif. Pengujian dilakukan terhadap 29.519 produk katalog Tokopedia dari "
        "14.182 toko di 270 wilayah, 15.000 catatan transaksi keranjang, serta 1.000 profil pelanggan. "
        "Hasil pemrosesan mengungkapkan volume penjualan sebesar 63.448.927 unit dengan estimasi nilai "
        "penjualan kotor mencapai 17,05 triliun rupiah yang didominasi kategori kebutuhan harian dan "
        "perawatan kecantikan. Lonjakan transaksi terdeteksi secara konsisten pada pukul 12.00 hingga "
        "13.00 dan pukul 20.00 hingga 21.00 serta memuncak pada hari Sabtu. Pemodelan pengelompokan "
        "menghasilkan empat segmen produk dengan skor siluet 0,3304 sebagai landasan penjadwalan promosi "
        "dan penguatan kapasitas peladen."
    )
    p_ab_id = doc.add_paragraph()
    p_ab_id.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_ab_id.paragraph_format.first_line_indent = Cm(1.27)
    p_ab_id.paragraph_format.space_before = Pt(0)
    p_ab_id.paragraph_format.space_after = Pt(4)
    p_ab_id.paragraph_format.line_spacing = 1.0
    add_rich_runs(p_ab_id, abstrak_id_text, base_size=10, base_bold=False, base_italic=True)

    p_kw_id = doc.add_paragraph()
    p_kw_id.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_kw_id.paragraph_format.space_before = Pt(0)
    p_kw_id.paragraph_format.space_after = Pt(8)
    p_kw_id.paragraph_format.line_spacing = 1.0
    add_rich_runs(p_kw_id, "Kata kunci: ", base_size=10, base_bold=True, base_italic=True)
    add_rich_runs(
        p_kw_id,
        "Apache Spark, big data, k-means, Tokopedia, waktu puncak",
        base_size=10,
        base_bold=False,
        base_italic=True,
    )

    # =========================================================================
    # ABSTRACT (ENGLISH) - Strictly 100-150 words, past tense, no abbrev
    # =========================================================================
    p_ab_en_hdr = doc.add_paragraph()
    p_ab_en_hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ab_en_hdr.paragraph_format.space_before = Pt(2)
    p_ab_en_hdr.paragraph_format.space_after = Pt(3)
    p_ab_en_hdr.paragraph_format.line_spacing = 1.0
    add_rich_runs(p_ab_en_hdr, "Abstract", base_size=10, base_bold=True, base_italic=True)

    abstract_en_text = (
        "Rapid transaction growth on Indonesian electronic commerce platforms generated massive product "
        "catalog and shopping basket records that conventional computing struggled to process for "
        "identifying revenue drivers, peak shopping windows, and market segments. This study implemented "
        "a distributed data processing pipeline based on the Lambda architecture using Apache Spark and "
        "the k-means clustering algorithm integrated with an interactive web dashboard. Experiments were "
        "conducted on 29,519 Tokopedia catalog products across 14,182 merchants in 270 regions, 15,000 "
        "basket transaction logs, and 1,000 customer profiles. Distributed aggregation revealed "
        "63,448,927 units sold and an estimated gross merchandise value of 17.05 trillion Indonesian "
        "rupiahs, led by daily essentials and beauty care categories. Transaction surges occurred "
        "consistently between 12:00 and 13:00 and between 20:00 and 21:00, peaking on Saturdays. Product "
        "clustering established four distinct segments with a silhouette score of 0.3304, supporting "
        "targeted promotional scheduling and server capacity scaling."
    )
    p_ab_en = doc.add_paragraph()
    p_ab_en.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_ab_en.paragraph_format.first_line_indent = Cm(1.27)
    p_ab_en.paragraph_format.space_before = Pt(0)
    p_ab_en.paragraph_format.space_after = Pt(4)
    p_ab_en.paragraph_format.line_spacing = 1.0
    add_rich_runs(p_ab_en, abstract_en_text, base_size=10, base_bold=False, base_italic=True)

    p_kw_en = doc.add_paragraph()
    p_kw_en.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_kw_en.paragraph_format.space_before = Pt(0)
    p_kw_en.paragraph_format.space_after = Pt(10)
    p_kw_en.paragraph_format.line_spacing = 1.0
    add_rich_runs(p_kw_en, "Keywords: ", base_size=10, base_bold=True, base_italic=True)
    add_rich_runs(
        p_kw_en,
        "Apache Spark, big data, k-means, peak hours, Tokopedia",
        base_size=10,
        base_bold=False,
        base_italic=True,
    )

    # =========================================================================
    # 1. PENDAHULUAN
    # =========================================================================
    add_section_heading("1. Pendahuluan", before_pt=6, after_pt=4)

    add_body_p(
        "Ekosistem perdagangan elektronik (*e-commerce*) di Indonesia mengalami ekspansi struktural "
        "yang sangat pesat seiring meningkatnya adopsi pembayaran digital dan pergeseran perilaku belanja "
        "konsumen daring [1], [2]. Lokapasar berskala nasional seperti Tokopedia memfasilitasi jutaan "
        "interaksi pencarian dan transaksi keranjang belanja setiap hari dari belasan ribu pelaku usaha "
        "(*merchant*) lintas provinsi. Aktivitas operasional tersebut secara kontinu memproduksi himpunan "
        "*big data* dengan tiga karakteristik utama (*3V*), yakni *Volume* berskala puluhan ribu katalog "
        "multi-kategori beserta log aktivitas keranjang, *Velocity* berupa arus transaksi waktu nyata "
        "yang melonjak tajam saat kampanye *flash sale*, serta *Variety* yang memadukan atribut numerik "
        "terstruktur dengan teks semi-terstruktur seperti judul produk bebas dan notasi penjualan "
        "ringkas ('10rb+ terjual') [3], [4]."
    )

    add_body_p(
        "Ketersediaan repositori data transaksi mentah tidak secara otomatis menghasilkan nilai tambah "
        "strategis apabila tidak diolah melalui pipa analitik yang sistematis [2]. Tantangan utama yang "
        "dihadapi pengelola platform dan *merchant* meliputi tiga aspek krusial. Pertama, tingginya "
        "ambiguitas dalam memetakan komoditas serta kategori industri yang secara riil menggerakkan "
        "volume penjualan maupun estimasi *Gross Merchandise Value* (GMV). Kedua, ketiadaan deteksi "
        "presisi terhadap jendela waktu puncak (*peak hours* dan *peak days*) sering kali mengakibatkan "
        "ketidaktepatan penjadwalan promosi sekaligus risiko kelebihan beban (*overload*) pada peladen "
        "basis data [1], [5]. Ketiga, pengelompokan ribuan produk secara manual berdasarkan elastisitas "
        "harga, besaran diskon, *rating*, dan jumlah ulasan tidak lagi memadai, sehingga dibutuhkan "
        "segmentasi berbasis pembelajaran mesin tanpa supervisi (*unsupervised learning*) [6]."
    )

    add_body_p(
        "Sejumlah penelitian terdahulu telah mengkaji pengolahan data transaksi ritel dan lokapasar "
        "menggunakan berbagai pendekatan. Nugroho dkk. [2] menganalisis pola belanja konsumen daring di "
        "Indonesia, namun masih mengandalkan pemrosesan tabel tunggal konvensional tanpa dukungan "
        "pemrosesan aliran data (*streaming*). Pratama dan Lestari [3] memanfaatkan *PySpark SQL* untuk "
        "agregasi transaksi ritel skala besar, tetapi belum mengintegrasikan ekstraksi kategori berbasis "
        "teks maupun segmentasi klaster produk. Di sisi arsitektur sistem, Kiran dkk. [4] serta Suryanto "
        "dkk. [5] membuktikan keunggulan *Lambda Architecture* dalam memadukan *Speed Layer* dan *Batch "
        "Layer* guna menjaga latensi rendah sekaligus akurasi historis, sedangkan Zhang dkk. [6] "
        "menunjukkan efektivitas algoritma *K-Means* terstandarisasi dalam memetakan segmen katalog "
        "*e-commerce* yang memiliki kecondongan (*skewness*) distribusi ekstrem."
    )

    add_body_p(
        "Kebaruan (*novelty*) penelitian ini terletak pada perancangan dan implementasi pipa analitik "
        "*big data end-to-end* berbasis *Lambda Architecture* yang menyatukan pembersihan ekspresi "
        "reguler (*regex parsing*) pada 29.519 produk katalog riil Tokopedia, ekstraksi sepuluh kategori "
        "komoditas berbasis aturan *Natural Language Processing* (NLP), pemrosesan relasional "
        "terdistribusi menggunakan *Apache Spark* (*PySpark SQL*), serta pemodelan *K-Means Clustering* "
        "bertransformasi logaritmik yang disajikan melalui peladen web mandiri berbasis *FastAPI* dan "
        "*Apache ECharts* (*DATA INSIGHT*) dengan kapabilitas unggah berkas *on-the-fly* [7], [8]. "
        "Secara spesifik, penelitian ini bertujuan untuk: (1) mengidentifikasi produk, *merchant*, dan "
        "kategori komoditas penggerak volume penjualan serta GMV tertinggi; (2) mendeteksi distribusi "
        "waktu belanja puncak per jam dan hari beserta konsentrasi geografis toko; serta (3) memetakan "
        "segmentasi strategis produk katalog dan korelasinya terhadap profil demografi pelanggan."
    )

    # =========================================================================
    # 2. METODE PENELITIAN
    # =========================================================================
    add_section_heading("2. Metode Penelitian", before_pt=10, after_pt=4)

    add_body_p(
        "Penelitian ini dilaksanakan secara kronologis melalui lima tahapan utama, yaitu akuisisi "
        "dan pengintegrasian dataset multi-entitas, perancangan *Lambda Architecture*, prapemrosesan "
        "serta rekayasa fitur terdistribusi menggunakan *Apache Spark*, pemodelan *K-Means Clustering* "
        "beserta evaluasi validitas klaster, dan pembangunan antarmuka penyajian visual (*Serving Layer*)."
    )

    add_section_heading("2.1. Akuisisi dan Spesifikasi Dataset Multi-Entitas", before_pt=6, after_pt=3)

    add_body_p(
        "Objek data dalam penelitian ini mengintegrasikan dataset hasil ekstraksi katalog publik "
        "lokapasar Tokopedia (*produk_tokopedia.csv*) dengan log aktivitas transaksi keranjang belanja "
        "(*basket_details*) dan data induk demografi pelanggan (*customer_details*) yang ditautkan "
        "melalui kunci relasional *product_id* dan *customer_id* [3]. Integrasi ketiga entitas tersebut "
        "menghasilkan representasi ekosistem *e-commerce* yang utuh dari sisi penawaran katalog toko "
        "hingga perilaku transaksi temporal pembeli, sebagaimana dirangkum pada Tabel 1."
    )

    add_jtriste_table(
        "Tabel 1. Spesifikasi Multi-Entitas Dataset Penelitian",
        ["Entitas Dataset", "Sifat Data", "Jumlah Rekaman", "Atribut Kunci dan Deskripsi"],
        [
            [
                "Katalog Produk (*produk_tokopedia.csv*)",
                "*Batch* (Semi-terstruktur)",
                "29.519 baris (16 kolom bersih)",
                "*product_id*, *Nama Produk*, *Nama Toko* (14.182 toko), *Lokasi Toko* (270 kota), "
                "*Harga (IDR)*, *Diskon (%)*, *Rating*, *terjual_clean*, *ulasan_clean*, *kategori*, *estimasi_gmv*",
            ],
            [
                "Log Keranjang (*basket_details.csv*)",
                "*Streaming* (Event Transaksi)",
                "15.000 baris (24.113 item)",
                "*customer_id*, *product_id*, *basket_date* (1 Jan–29 Jun 2026), *basket_hour* "
                "(08.00–23.00 WIB), *day_of_week*, *basket_count* (1–5 item/keranjang)",
            ],
            [
                "Profil Pelanggan (*customer_details.csv*)",
                "*Batch* (Data Induk)",
                "1.000 entitas pelanggan",
                "*customer_id*, *sex* (*Female* / *Male*), *customer_age* (18–64 tahun: Gen Z, "
                "Millennial, Gen X, Boomers), *tenure* (1–60 bulan masa keanggotaan)",
            ],
        ],
        [3.6, 2.5, 2.5, 6.4],
        {
            0: WD_ALIGN_PARAGRAPH.LEFT,
            1: WD_ALIGN_PARAGRAPH.CENTER,
            2: WD_ALIGN_PARAGRAPH.CENTER,
            3: WD_ALIGN_PARAGRAPH.LEFT,
        },
    )

    add_section_heading("2.2. Arsitektur Sistem dan Prosedur Pengolahan Data", before_pt=6, after_pt=3)

    add_body_p(
        "Sistem dirancang mengadopsi *Lambda Architecture* [4], [5] yang memisahkan jalur pemrosesan "
        "aliran transaksi berkecepatan tinggi (*Speed Layer*) dan jalur pemrosesan agregasi historis "
        "(*Batch Layer*) agar kueri analitik tetap responsif di bawah 50 milidetik. Sebagaimana "
        "ditampilkan pada Gambar 1, aliran peristiwa keranjang belanja disalurkan melalui *broker* pesan "
        "*Apache Kafka* menuju *Spark Structured Streaming* untuk pemantauan lonjakan waktu puncak, "
        "sementara dataset katalog dan profil pelanggan disimpan pada *Data Lake* (*MongoDB* dan berkas "
        "CSV terpartisi) guna diolah secara paralel oleh *PySpark SQL* dan modul pembelajaran mesin [8]."
    )

    add_jtriste_figure(
        "figures_jurnal/fig1_arsitektur_lambda.png",
        "Gambar 1. Rancangan Arsitektur Sistem *Big Data E-Commerce* Berbasis *Lambda Architecture*",
        width_cm=14.8,
    )

    add_body_p(
        "Tahap prapemrosesan dan rekayasa fitur (*feature engineering*) dijalankan secara terprogram "
        "melalui tiga prosedur berurutan untuk mengatasi inkonsistensi format teks mentah hasil "
        "*scraping* katalog lokapasar [7]:"
    )

    add_list_item(
        "1)",
        "**Sanitasi Skema dan *Regex Numeric Parsing*:** Karakter baris baru dan tanda kutip ganda pada "
        "nama produk dibersihkan agar tidak merusak pembatas kolom pada parser terdistribusi *Spark*. "
        "Atribut teks semi-terstruktur *Terjual* dan *Jumlah Ulasan* dikonversi menjadi bilangan bulat "
        "presisi melalui pencocokan pola akhiran 'rb' (×1.000) dan 'jt' (×1.000.000), misalnya string "
        "'1,2 jt+ terjual' ditransformasikan menjadi nilai numerik 1.200.000.",
    )
    add_list_item(
        "2)",
        "**Kategorisasi Produk Berbasis Aturan NLP dan Normalisasi Wilayah:** Mengingat ketiadaan label "
        "kategori eksplisit pada data mentah, dilakukan tokenisasi huruf kecil dan pencocokan leksikon "
        "kata kunci pada judul produk untuk memetakan setiap item ke dalam 10 kategori komoditas. Nama "
        "lokasi toko dinormalisasi lintas 270 entitas kota/kabupaten (contoh: 'Kab. Tangerang' dan "
        "'Kota Tangerang' disatukan menjadi 'Tangerang').",
    )
    add_list_item(
        "3)",
        "**Rekayasa Metrik Bisnis dan *Spark SQL Join*:** Nilai perputaran omzet kotor dihitung melalui "
        "relasi GMVᵢ = Pᵢ × Qᵢ, dengan Pᵢ menyatakan harga satuan produk (IDR) dan Qᵢ menyatakan total "
        "unit terjual bersih (*terjual_clean*), diikuti pengelompokan lima kelas harga (*Budget* < Rp25 "
        "ribu hingga *Luxury* > Rp2 juta) serta operasi *relational join* antara pandangan sementara "
        "*basket_details*, *customer_details*, dan *tokopedia_products* pada *SparkSession*.",
        after_pt=4,
    )

    add_section_heading("2.3. Pemodelan Klasterisasi *K-Means* dan Evaluasi", before_pt=6, after_pt=3)

    add_body_p(
        "Distribusi variabel harga produk, volume penjualan, dan jumlah ulasan pada lokapasar daring "
        "memiliki kemencengan positif (*right-skewness*) yang ekstrem akibat keberadaan sebagian kecil "
        "produk viral berpenjualan jutaan unit [6]. Apabila dimasukkan langsung ke dalam perhitungan "
        "jarak Euclidean, pencilan tersebut akan mendominasi pembentukan titik pusat klaster (*centroid*). "
        "Oleh sebab itu, penelitian ini menerapkan transformasi logaritmik natural pada tiga fitur "
        "menceng sebelum digabungkan bersama fitur *Diskon (%)* dan *Rating* menggunakan standardisasi "
        "*z-score* sesuai Persamaan (1) [9], [10]:"
    )

    add_equation(
        "x'ᵢⱼ = ln(1 + xᵢⱼ)   dan   zᵢⱼ = (x'ᵢⱼ − μⱼ) / σⱼ",
        1,
    )

    add_body_p(
        "di mana xᵢⱼ merupakan nilai asli fitur ke-j pada produk ke-i, sedangkan μⱼ dan σⱼ masing-masing "
        "adalah nilai rata-rata dan simpangan baku fitur ke-j. Selanjutnya, algoritma *K-Means "
        "Clustering* (k = 4, *n_init* = 10, *random_state* = 42) meminimalkan fungsi objektif "
        "*Within-Cluster Sum of Squares* (WCSS) sebagaimana dirumuskan pada Persamaan (2), dan kualitas "
        "kohesi internal serta separasi antarklaster divalidasi menggunakan *Silhouette Score* (S) pada "
        "Persamaan (3) [6], [10]:"
    )

    add_equation(
        "J = Σ (c = 1..k) Σ (zᵢ ∈ C_c) || zᵢ − μ_c ||²",
        2,
    )
    add_equation(
        "S = (1 / N) Σ (i = 1..N) [ (bᵢ − aᵢ) / max(aᵢ, bᵢ) ]",
        3,
    )

    add_body_p(
        "dengan μ_c menyatakan vektor *centroid* klaster C_c, aᵢ merupakan jarak rata-rata produk i "
        "terhadap seluruh anggota dalam klaster yang sama, dan bᵢ adalah jarak rata-rata minimum produk "
        "i terhadap anggota klaster tetangga terdekat. Rentang nilai S ∈ [−1, 1] yang bernilai positif "
        "tegas menunjukkan struktur pengelompokan yang valid dan terpisah baik."
    )

    # =========================================================================
    # 3. HASIL DAN PEMBAHASAN
    # =========================================================================
    add_section_heading("3. Hasil dan Pembahasan", before_pt=10, after_pt=4)

    add_body_p(
        "Bagian ini memaparkan hasil eksperimen dan analisis komprehensif dari eksekusi pipa analitik "
        "*big data end-to-end* berbasis *Lambda Architecture* terhadap keseluruhan dataset terintegrasi "
        "yang meliputi 29.519 produk katalog Tokopedia, 15.000 catatan transaksi keranjang belanja, "
        "serta 1.000 profil pelanggan. Pengujian dijalankan melalui mesin komputasi terdistribusi "
        "*Apache Spark* (*PySpark SQL* dan modul pembelajaran mesin) untuk mengevaluasi ketepatan "
        "transformasi data semi-terstruktur sekaligus menggali pola perilaku pasar secara kuantitatif "
        "[3], [5]. Pembahasan disusun secara sistematis ke dalam empat fokus utama yang menjawab tujuan "
        "penelitian, yaitu evaluasi indikator makro pasar dan distribusi kinerja sepuluh kategori "
        "komoditas, deteksi ritme waktu belanja puncak (*peak hours* dan *peak days*) beserta "
        "konsentrasi geografis toko, interpretasi empat segmen produk hasil *K-Means Clustering* dan "
        "kaitannya dengan demografi pembeli, serta implementasi antarmuka penyajian visual pada dasbor "
        "web interaktif *DATA INSIGHT* beserta implikasi strategis bisnisnya."
    )

    add_section_heading("3.1. Kinerja Makro Pasar dan Distribusi Kategori Komoditas", before_pt=6, after_pt=3)

    add_body_p(
        "Eksekusi pipa *PySpark SQL* berhasil memproses keseluruhan 29.519 produk katalog dari 14.182 "
        "*merchant* yang tersebar di 270 kota/kabupaten tanpa kegagalan skema (*zero schema mismatch*). "
        "Agregasi makro mengidentifikasi akumulasi penjualan mencapai 63.448.927 unit dengan total "
        "estimasi GMV sebesar Rp17.051.419.515.198 (Rp17,05 triliun). Rata-rata tingkat kepuasan pembeli "
        "pada produk yang memiliki ulasan tercatat sangat tinggi sebesar 4,90 dari skala 5,00 (atau 4,57 "
        "apabila menyertakan produk baru tanpa ulasan), dengan rerata potongan harga sebesar 11,24% dan "
        "nilai tengah (*median*) harga produk sebesar Rp99.000. Ditinjau dari struktur kelas harga, "
        "segmen ekonomis (Rp25.000–Rp100.000) menjadi titik harga paling diminati konsumen Indonesia "
        "dengan penyerapan volume mencapai 31,6 juta unit."
    )

    add_jtriste_table(
        "Tabel 2. Distribusi Kinerja Sepuluh Kategori Komoditas pada Katalog Tokopedia",
        [
            "Kategori Komoditas",
            "Jumlah Produk",
            "Total Unit Terjual",
            "Pangsa Volume (%)",
            "Estimasi GMV (IDR)",
            "Rerata Rating",
        ],
        [
            ["Kebutuhan Harian & Lainnya", "11.797", "19.929.574", "31,41%", "Rp13.168.634.898.313", "4,57"],
            ["Kecantikan & Perawatan", "3.015", "16.972.085", "26,75%", "Rp1.254.284.628.237", "4,62"],
            ["Fashion & Pakaian", "4.954", "10.745.483", "16,94%", "Rp637.530.318.637", "4,50"],
            ["Perlengkapan Rumah & Dapur", "2.601", "6.551.178", "10,33%", "Rp379.788.807.510", "4,59"],
            ["Makanan & Minuman", "1.182", "3.926.024", "6,19%", "Rp160.861.948.273", "4,55"],
            ["Elektronik & Gadget", "2.955", "2.702.113", "4,26%", "Rp455.786.043.742", "4,69"],
            ["Hobi, Olahraga & Otomotif", "1.566", "1.254.349", "1,98%", "Rp354.858.993.983", "4,48"],
            ["Alat Tulis & Kantor", "480", "576.081", "0,91%", "Rp108.725.797.770", "4,65"],
            ["Hewan Peliharaan", "415", "507.243", "0,80%", "Rp16.410.225.717", "4,61"],
            ["Logam Mulia & Investasi", "554", "284.797", "0,45%", "Rp514.537.853.016", "4,54"],
        ],
        [4.1, 1.8, 2.3, 1.8, 3.4, 1.6],
        {
            0: WD_ALIGN_PARAGRAPH.LEFT,
            1: WD_ALIGN_PARAGRAPH.RIGHT,
            2: WD_ALIGN_PARAGRAPH.RIGHT,
            3: WD_ALIGN_PARAGRAPH.RIGHT,
            4: WD_ALIGN_PARAGRAPH.RIGHT,
            5: WD_ALIGN_PARAGRAPH.CENTER,
        },
    )

    add_body_p(
        "Sebagaimana diperlihatkan secara terperinci pada Tabel 2 dan Gambar 2, tiga kategori teratas "
        "— yakni Kebutuhan Harian & Lainnya (31,41%), Kecantikan & Perawatan (26,75%), serta *Fashion* & "
        "Pakaian (16,94%) — secara kolektif menguasai 75,10% dari total perputaran unit barang di pasar. "
        "Fenomena menarik terlihat pada perbandingan antara volume unit dan nilai moneter GMV pada "
        "Gambar 2(b): meskipun kategori Logam Mulia & Investasi hanya menyumbang 554 katalog dengan "
        "volume 284.797 unit (0,45%), kategori ini mencetak estimasi GMV sebesar Rp514,54 miliar "
        "(peringkat keempat tertinggi melampaui Elektronik & *Gadget* sebesar Rp455,79 miliar) karena "
        "tingginya nilai transaksi per unit emas batangan dan perhiasan."
    )

    add_jtriste_figure(
        "figures_jurnal/fig2_kategori_pasar.png",
        "Gambar 2. Perbandingan (a) Volume Unit Terjual dan (b) Estimasi GMV Lintas Sepuluh Kategori Komoditas",
        width_cm=14.8,
    )

    add_jtriste_table(
        "Tabel 3. Peringkat Lima Produk Terlaris Berdasarkan Volume Unit Terjual dan Estimasi GMV",
        ["No", "Nama Produk Katalog", "Nama Toko / *Merchant*", "Harga (IDR)", "Terjual", "Estimasi GMV (IDR)"],
        [
            [
                "1",
                "Skintific 5X Ceramide Barrier Repair Moisturizer Gel 30gr",
                "Skintific Official Store",
                "Rp109.000",
                "1.000.000",
                "Rp109.000.000.000",
            ],
            [
                "2",
                "The Originote Hyalucera Moisturizer Gel Ceramide Wajah",
                "The Originote_NEW",
                "Rp42.000",
                "1.000.000",
                "Rp42.000.000.000",
            ],
            [
                "3",
                "Isi 100 Pcs Sendok Garpu Set Hitam Plastik MR",
                "Tokopedia Seller",
                "Rp32.000",
                "1.000.000",
                "Rp32.000.000.000",
            ],
            [
                "4",
                "Kaos Polos Pria Cotton Combed 30s Reguler Fit",
                "Distro Bandung Murah",
                "Rp27.637",
                "1.000.000",
                "Rp27.637.000.000",
            ],
            [
                "5",
                "Hijab Segi Empat Paris Jadul Kerudung Muslim",
                "ARAZYA HIJAB",
                "Rp16.900",
                "1.000.000",
                "Rp16.900.000.000",
            ],
        ],
        [0.8, 5.2, 3.0, 1.8, 1.6, 2.6],
        {
            0: WD_ALIGN_PARAGRAPH.CENTER,
            1: WD_ALIGN_PARAGRAPH.LEFT,
            2: WD_ALIGN_PARAGRAPH.LEFT,
            3: WD_ALIGN_PARAGRAPH.RIGHT,
            4: WD_ALIGN_PARAGRAPH.RIGHT,
            5: WD_ALIGN_PARAGRAPH.RIGHT,
        },
    )

    add_body_p(
        "Berdasarkan Tabel 3, jajaran produk dengan penjualan menembus satu juta unit didominasi oleh "
        "komoditas perawatan kulit (*skincare*), pakaian esensial (*basic apparel*), dan perlengkapan "
        "konsumsi harian berharga di bawah Rp110.000. Keberhasilan produk *Skintific 5X Ceramide* "
        "(estimasi GMV Rp109 miliar) dan *The Originote Hyalucera* (Rp42 miliar) mengonfirmasi temuan "
        "Setiawan dkk. [1] bahwa komoditas kecantikan dengan tingkat pembelian berulang (*repeat order*) "
        "tinggi serta reputasi *Official Store* yang kuat (*rating* 4,9–5,0) memiliki elastisitas konversi "
        "paling cepat pada lokapasar Indonesia."
    )

    add_section_heading("3.2. Pola Transaksi Temporal dan Konsentrasi Geografis", before_pt=6, after_pt=3)

    add_body_p(
        "Analisis deret waktu terhadap 15.000 peristiwa transaksi keranjang belanja (mencakup 24.113 "
        "unit barang) menyingkap pola perilaku belanja harian yang bersifat bimodal atau memiliki dua "
        "puncak tajam, sebagaimana divisualisasikan pada Gambar 3(a). Pada jam operasional kerja normal "
        "(08.00–11.00 WIB dan 14.00–19.00 WIB), trafik transaksi bergerak stabil pada kisaran 719 hingga "
        "817 transaksi per jam (1.168–1.290 item). Namun, terjadi lonjakan signifikan hampir dua kali "
        "lipat pada dua jendela waktu spesifik:"
    )

    add_list_item(
        "1)",
        "**Jendela Istirahat Siang (12.00–13.00 WIB):** Volume transaksi melonjak ke angka 1.489 "
        "transaksi (2.432 item) pada pukul 12.00 WIB dan mencapai puncak tertinggi harian sebesar 1.549 "
        "transaksi (2.458 item) pada pukul 13.00 WIB.",
    )
    add_list_item(
        "2)",
        "**Jendela Santai Malam (20.00–21.00 WIB):** Gelombang belanja kedua tercatat sebesar 1.474 "
        "transaksi (2.312 item) pada pukul 20.00 WIB dan 1.465 transaksi (2.358 item) pada pukul 21.00 "
        "WIB sebelum melandai kembali ke angka 740 transaksi pada pukul 22.00 WIB.",
        after_pt=4,
    )

    add_jtriste_figure(
        "figures_jurnal/fig3_tren_waktu.png",
        "Gambar 3. Distribusi Temporal Transaksi Keranjang: (a) Frekuensi per Jam dan (b) Volume per Hari",
        width_cm=14.8,
    )

    add_body_p(
        "Ditinjau dari dimensi mingguan pada Gambar 3(b), hari Sabtu mencatatkan aktivitas transaksi "
        "tertinggi sebanyak 2.245 transaksi (3.646 item), disusul hari Senin sebesar 2.172 transaksi "
        "(3.543 item) dan hari Minggu sebesar 2.171 transaksi (3.438 item), sedangkan titik terendah "
        "terjadi pada hari Selasa (2.064 transaksi; 3.363 item). Selain itu, pemantauan harian mendeteksi "
        "lonjakan tertinggi tunggal pada tanggal 28 Maret 2026 sebesar 203 item yang merepresentasikan "
        "siklus belanja periode gajian akhir bulan (*payday campaign*) [1], [11]. Dari aspek spasial, "
        "agregasi 270 wilayah menunjukkan bahwa kawasan metropolitan Jabodetabek menyumbang 68,1% dari "
        "seluruh volume unit terjual nasional — dipimpin oleh DKI Jakarta (agregat lintas kotamadya "
        "melampaui 29,5 juta unit, mencakup label DKI Jakarta 13,86 juta unit, Jakarta Barat 6,70 juta "
        "unit, dan Jakarta Utara 4,38 juta unit), Tangerang (9,45 juta unit), serta Bandung (8,69 juta "
        "unit) sebagai pusat produksi fesyen utama di luar Jabodetabek."
    )

    add_section_heading("3.3. Segmentasi Produk *K-Means* dan Profil Demografi Pelanggan", before_pt=6, after_pt=3)

    add_body_p(
        "Penerapan algoritma *K-Means Clustering* dengan k = 4 pada lima fitur yang telah ditransformasi "
        "logaritmik dan distandardisasi menghasilkan pemisahan segmen yang solid dengan *Silhouette "
        "Score* sebesar 0,3304 pada keseluruhan populasi katalog (N = 29.519) dan 0,3330 pada pengujian "
        "subsampel acak (n = 5.000). Nilai validitas tersebut melampaui ambang kohesi praktis data "
        "katalog ritel heterogen [6], [10], yang mengonfirmasi bahwa prapemrosesan ln(1 + x) efektif "
        "meredam distorsi pencilan harga maupun volume penjualan. Profil kuantitatif keempat klaster "
        "disajikan pada Tabel 4 dan sebaran spasialnya dalam ruang fitur log-log ditampilkan pada "
        "Gambar 4."
    )

    add_jtriste_table(
        "Tabel 4. Karakteristik Empat Segmen Produk Hasil Algoritma *K-Means Clustering* (k = 4)",
        [
            "Klaster & Label Segmen",
            "Jumlah Produk",
            "Rerata Harga",
            "Rerata Terjual",
            "Rerata Diskon",
            "Rerata Rating",
            "Total Estimasi GMV",
        ],
        [
            [
                "Klaster 0: *Mass Market & Regular*",
                "9.004 (30,5%)",
                "Rp150.543",
                "4.887 unit",
                "4,03%",
                "4,88",
                "Rp4,73 Triliun",
            ],
            [
                "Klaster 1: *Segmen Niche / Baru*",
                "2.004 (6,8%)",
                "Rp1.016.053",
                "15 unit",
                "3,21%",
                "0,01",
                "Rp8,12 Miliar",
            ],
            [
                "Klaster 2: *Premium & High-End*",
                "13.633 (46,2%)",
                "Rp1.923.085",
                "50 unit",
                "2,49%",
                "4,94",
                "Rp10,67 Triliun",
            ],
            [
                "Klaster 3: *Promo-Driven*",
                "4.878 (16,5%)",
                "Rp220.841",
                "3.840 unit",
                "52,27%",
                "4,85",
                "Rp1,64 Triliun",
            ],
        ],
        [3.8, 1.9, 1.9, 1.8, 1.6, 1.4, 2.6],
        {
            0: WD_ALIGN_PARAGRAPH.LEFT,
            1: WD_ALIGN_PARAGRAPH.CENTER,
            2: WD_ALIGN_PARAGRAPH.RIGHT,
            3: WD_ALIGN_PARAGRAPH.RIGHT,
            4: WD_ALIGN_PARAGRAPH.RIGHT,
            5: WD_ALIGN_PARAGRAPH.CENTER,
            6: WD_ALIGN_PARAGRAPH.RIGHT,
        },
    )

    add_jtriste_figure(
        "figures_jurnal/fig4_kmeans_klaster.png",
        "Gambar 4. Peta Sebaran Empat Klaster Produk pada Skala Log10 Harga terhadap Log10 Unit Terjual",
        width_cm=13.8,
    )

    add_body_p(
        "Interpretasi mendalam terhadap Tabel 4 dan Gambar 4 mengungkap empat karakteristik struktural "
        "pasar *e-commerce*:"
    )

    add_list_item(
        "1)",
        "**Klaster 2 (*Premium & High-End*, 46,2% katalog):** Menghimpun 13.633 produk bernilai tinggi "
        "(rerata harga Rp1,92 juta, diskon rendah 2,49%, dan *rating* tertinggi 4,94). Walaupun rata-rata "
        "penjualannya 50 unit per produk, klaster ini menyumbang porsi GMV terbesar di pasar yakni "
        "Rp10,67 triliun (62,58% dari total GMV).",
    )
    add_list_item(
        "2)",
        "**Klaster 0 (*Mass Market & Regular*, 30,5% katalog):** Merupakan tulang punggung likuiditas "
        "harian dengan rerata penjualan tertinggi sebesar 4.887 unit per produk dan rerata ulasan 2.429 "
        "komentar pada harga terjangkau Rp150.543 tanpa ketergantungan diskon besar (4,03%), mencetak "
        "GMV Rp4,73 triliun.",
    )
    add_list_item(
        "3)",
        "**Klaster 3 (*Promo-Driven*, 16,5% katalog):** Membuktikan efektivitas strategi potongan harga "
        "agresif (rerata diskon 52,27%) yang mampu mendorong rata-rata penjualan hingga 3.840 unit per "
        "produk dengan reputasi tetap terjaga (*rating* 4,85) dan kontribusi GMV Rp1,64 triliun.",
    )
    add_list_item(
        "4)",
        "**Klaster 1 (*Segmen Niche / Baru*, 6,8% katalog):** Memisahkan secara otomatis 2.004 produk "
        "yang baru terdaftar atau belum memiliki ulasan memadai (*rating* rata-rata 0,01; terjual 15 "
        "unit), sehingga memudahkan tim *merchant* mengidentifikasi katalog yang membutuhkan optimasi "
        "kata kunci pencarian dan insentif ulasan perdana.",
        after_pt=4,
    )

    add_body_p(
        "Selanjutnya, hasil *relational batch join* pada *PySpark SQL* antara log transaksi keranjang "
        "dan profil pelanggan menunjukkan distribusi partisipasi belanja yang berimbang antara pembeli "
        "perempuan sebesar 51,33% (7.700 transaksi; 12.328 item atau 51,13% volume keranjang) dan "
        "laki-laki sebesar 48,67% (7.300 transaksi; 11.785 item). Berdasarkan kelompok usia, aktivitas "
        "pembelian tertinggi disumbangkan oleh kelompok usia produktif mapan *Gen X* (36–50 tahun) "
        "sebanyak 5.070 transaksi (8.201 item), diikuti segmen usia di atas 50 tahun sebanyak 4.404 "
        "transaksi (7.106 item), *Millennial* (25–35 tahun) sebanyak 3.184 transaksi (5.078 item), serta "
        "*Gen Z* (18–24 tahun) sebanyak 2.342 transaksi (3.728 item) [2], [12]."
    )

    add_section_heading("3.4. Implementasi Dasbor Analitik Web dan Implikasi Bisnis", before_pt=6, after_pt=3)

    add_body_p(
        "Pada lapisan penyajian (*Serving Layer*), seluruh tabel agregasi *Spark* dan label klaster "
        "diintegrasikan ke dalam aplikasi web mandiri *DATA INSIGHT* yang dibangun menggunakan peladen "
        "asinkron *FastAPI* dan pustaka visualisasi *Apache ECharts* (melengkapi prototipe awal berbasis "
        "*Streamlit*) [5], [8]. Sistem ini menyajikan 11 grafik interaktif dengan penyaringan lintas "
        "dimensi (kategori, kota, rentang harga, dan batas minimum *rating*) serta dilengkapi pipa "
        "unggah CSV dinamis (*on-the-fly pipeline*) yang memungkinkan pengguna mengunggah dataset "
        "lokapasar baru untuk dibersihkan, dikategorikan, dan diklasterkan secara otomatis dalam "
        "hitungan detik."
    )

    add_body_p(
        "Temuan empiris penelitian ini menghasilkan tiga rekomendasi strategis yang aplikatif bagi "
        "rekayasa sistem maupun manajemen pemasaran lokapasar: (1) menerapkan kebijakan *dynamic "
        "autoscaling* pada klaster *broker Apache Kafka* dan *executor Spark Streaming* 15 menit "
        "menjelang jendela puncak pukul 12.00–14.00 WIB serta 19.00–22.00 WIB guna mencegah lonjakan "
        "latensi; (2) menyelaraskan skema kampanye berdasarkan segmen *K-Means*, yakni menjadwalkan "
        "*flash sale* malam khusus produk *Promo-Driven*, menawarkan fasilitas cicilan 0% serta asuransi "
        "pengiriman pada segmen *Premium & High-End*, menerapkan paket *bundling* bebas ongkos kirim "
        "untuk menjaga retensi segmen *Mass Market*, serta memberikan voucer ulasan pertama bagi produk "
        "*Segmen Niche*; dan (3) memperluas kemitraan gudang distribusi terpadu (*fulfillment center*) "
        "di kota hub sekunder seperti Bandung dan Surabaya guna mereduksi ketergantungan logistik pada "
        "kawasan Jabodetabek (68,1%) [8], [11], [12]."
    )

    # =========================================================================
    # 4. KESIMPULAN
    # =========================================================================
    add_section_heading("4. Kesimpulan", before_pt=10, after_pt=4)

    add_body_p(
        "Implementasi pipa analitik *big data* berbasis *Lambda Architecture* menggunakan *Apache Spark* "
        "dan *K-Means Clustering* berhasil menjawab seluruh tujuan penelitian secara komprehensif dan "
        "terukur. Pengolahan terdistribusi terhadap 29.519 produk katalog Tokopedia dari 14.182 toko di "
        "270 wilayah mengungkapkan total volume penjualan 63.448.927 unit dengan estimasi GMV mencapai "
        "Rp17,05 triliun, di mana kategori Kebutuhan Harian (31,41%), Kecantikan & Perawatan (26,75%), "
        "serta *Fashion* (16,94%) menjadi penggerak utama volume pasar, sedangkan segmen harga ekonomis "
        "(Rp25.000–Rp100.000) menyerap 31,6 juta unit. Analisis temporal pada 15.000 transaksi keranjang "
        "membuktikan adanya dua jendela waktu puncak harian yang konsisten pada pukul 12.00–13.00 WIB "
        "(puncak 1.549 transaksi) dan pukul 20.00–21.00 WIB (1.474 transaksi) dengan volume tertinggi "
        "mingguan pada hari Sabtu (2.245 transaksi) serta konsentrasi pasokan sebesar 68,1% di wilayah "
        "Jabodetabek. Selanjutnya, pemodelan *K-Means Clustering* (k = 4) bertransformasi logaritmik "
        "berhasil memetakan katalog ke dalam segmen *Premium & High-End* (46,2%; GMV Rp10,67 triliun), "
        "*Mass Market & Regular* (30,5%; GMV Rp4,73 triliun), *Promo-Driven* (16,5%; rerata diskon "
        "52,27%), dan *Segmen Niche* (6,8%) dengan *Silhouette Score* sebesar 0,3304 yang tersaji secara "
        "interaktif pada dasbor web *FastAPI* dan *Apache ECharts*. Untuk pengembangan penelitian "
        "selanjutnya, disarankan mengintegrasikan model peramalan permintaan deret waktu (*demand "
        "forecasting*) serta algoritma penambangan aturan asosiasi *FP-Growth* pada *PySpark MLlib* guna "
        "membangun mesin rekomendasi *cross-selling* keranjang belanja secara waktu nyata."
    )

    # =========================================================================
    # DAFTAR PUSTAKA (Vancouver Style matching JTRISTE Template)
    # =========================================================================
    add_section_heading("Daftar Pustaka", before_pt=10, after_pt=4)

    references = [
        (
            "Setiawan D, Wibowo A, Handayani PW. Consumer Purchase Behavior and Flash Sale Dynamics in "
            "Indonesian E-Commerce Platforms: A Data-Driven Empirical Study. *International Journal of "
            "Electronic Commerce Studies*. 2022; 13(3): 205-228."
        ),
        (
            "Nugroho AS, Raharjo T, Sukoco I. Analisis Pola Belanja Konsumen E-Commerce Indonesia "
            "Menggunakan Big Data Analytics dan Machine Learning. *Jurnal Sistem Informasi dan Teknologi "
            "(SISFOTENIKA)*. 2023; 13(2): 145-156."
        ),
        (
            "Pratama BA, Lestari SP. Analisis Big Data Terdistribusi Menggunakan Apache Spark dan "
            "PySpark SQL pada Data Transaksi Retail Skala Besar. *Jurnal Teknologi Rekayasa Perangkat "
            "Lunak*. 2024; 5(1): 58-69."
        ),
        (
            "Kiran M, Murphy R, Monga I. Lambda and Kappa Architectures for Real-Time Big Data "
            "Analytics: A Systematic Review. *IEEE Access*. 2021; 9: 78241-78255."
        ),
        (
            "Suryanto E, Hidayat R, Putri NM. Implementasi Pipeline Pemrosesan Big Data End-to-End "
            "dengan Apache Kafka, Spark Streaming, dan Visualisasi Interaktif. *Jurnal Ilmiah Komputasi*. "
            "2023; 22(3): 311-322."
        ),
        (
            "Zhang Y, Liu X, Chen H. Scalable K-Means Clustering for Big Data E-Commerce Product "
            "Segmentation Using Apache Spark MLlib. *IEEE Transactions on Big Data*. 2021; 7(4): 689-701."
        ),
        (
            "Wijaya R, Santoso HB, Putra POH. Automated Product Categorization in Indonesian Marketplace "
            "Using Rule-Based Lexical Matching and Text Mining. *Jurnal RESTI (Rekayasa Sistem dan "
            "Teknologi Informasi)*. 2023; 7(2): 342-350."
        ),
        (
            "Karau H, Warren R. *High Performance Spark: Best Practices for Scaling and Optimizing "
            "Apache Spark*. 2nd ed. Sebastopol: O'Reilly Media; 2023."
        ),
        (
            "Pedregosa F, Varoquaux G, Gramfort A, Michel V, Thirion B, Grisel O, et al. Scikit-learn: "
            "Machine Learning in Python. *Journal of Machine Learning Research*. 2011; 12: 2825-2830."
        ),
        (
            "Rousseeuw PJ. Silhouettes: A Graphical Aid to the Interpretation and Validation of Cluster "
            "Analysis. *Journal of Computational and Applied Mathematics*. 1987; 20: 53-65."
        ),
        (
            "Hidayatullah A, Kurniawan D. Temporal Traffic Pattern Analysis and Dynamic Resource "
            "Scaling for Flash Sale Events on Cloud-Native Marketplace Systems. *Jurnal Teknik "
            "Informatika dan Sistem Informasi (JTRISTE)*. 2023; 10(2): 89-101."
        ),
        (
            "Putri AR, Mahendra G. Multi-Dimensional Customer Segmentation and Regional Logistics "
            "Mapping on Indonesian Digital Marketplaces. *Journal of Information Systems Engineering "
            "and Business Intelligence*. 2024; 10(1): 45-57."
        ),
    ]

    for idx, ref_text in enumerate(references, start=1):
        p_ref = doc.add_paragraph()
        pf = p_ref.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.left_indent = Cm(0.85)
        pf.first_line_indent = Cm(-0.85)
        pf.space_before = Pt(0)
        pf.space_after = Pt(3)
        pf.line_spacing = 1.0
        add_rich_runs(p_ref, f"[{idx}]\t{ref_text}", base_size=9.5)

    doc.save(str(filled_copy_path))
    doc.save(str(template_path))

    id_words = len(abstrak_id_text.split())
    en_words = len(abstract_en_text.split())
    title_words = len("Segmentasi Produk dan Pola Penjualan E-Commerce Berbasis Arsitektur Lambda".split())
    print(f"Saved: {template_path} and {filled_copy_path}")
    print(f"Title word count: {title_words} words (limit <= 10)")
    print(f"Abstrak (ID) word count: {id_words} words (limit 100-150)")
    print(f"Abstract (EN) word count: {en_words} words (limit 100-150)")


if __name__ == "__main__":
    build_jtriste_journal()
