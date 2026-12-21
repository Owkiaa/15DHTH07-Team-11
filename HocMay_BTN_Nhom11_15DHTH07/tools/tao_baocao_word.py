"""
Sinh Báo cáo Bài tập nhóm N04 (steel-plates-fault) theo chuẩn mẫu Word HUIT
và tự động cập nhật Mục lục, Danh mục hình ảnh, Danh mục bảng rồi xuất ra PDF.
Nhóm 11 - Lớp 15DHTH07 - HK1 2026-2027.
"""

import os
import re
import sys
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import docx
from docx.shared import Inches, Pt
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_DOCX = Path(r"d:\Học Máy\HocMay_GD1_Nhom11_15DHTH07\BaoCao_GD1_HR08_ASE.docx")
OUT_DOCX = ROOT_DIR / "BaoCao_BTN_N04_Nhom11.docx"
OUT_PDF = ROOT_DIR / "baocao.pdf"
OUT_PDF_ALT = ROOT_DIR / "BaoCao_BTN_N04_Nhom11.pdf"

RES_DIR = ROOT_DIR / "ma_nguon" / "ket_qua"
IMG_DIR = ROOT_DIR / "ma_nguon" / "hinh_anh"


def set_cell_margins(cell, top=55, bottom=55, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = tcPr.find(qn("w:tcMar"))
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = tcMar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tcMar.append(node)
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")


def set_cell_borders_and_bg(cell, fill_hex=None):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is not None:
        tcPr.remove(borders)
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        "</w:tcBorders>"
    )
    tcPr.append(borders)
    vAlign = tcPr.find(qn("w:vAlign"))
    if vAlign is None:
        vAlign = OxmlElement("w:vAlign")
        vAlign.set(qn("w:val"), "center")
        tcPr.append(vAlign)
    if fill_hex:
        shd = tcPr.find(qn("w:shd"))
        if shd is not None:
            tcPr.remove(shd)
        tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>'))


def add_rich_runs(p, text, base_size_half_pt=None, base_bold=False, base_italic=False):
    """Phân tích **đậm**, *nghiêng*, `mã` thành các Word run chuẩn."""
    tokens = re.split(r"(\*\*.*?\*\*|\*[^*]+?\*|`[^`]+?`)", text)
    for tok in tokens:
        if not tok:
            continue
        r = p.add_run()
        rPr = r._r.get_or_add_rPr()
        if base_size_half_pt is not None:
            sz = OxmlElement("w:sz")
            sz.set(qn("w:val"), str(base_size_half_pt))
            szCs = OxmlElement("w:szCs")
            szCs.set(qn("w:val"), str(base_size_half_pt))
            rPr.extend([sz, szCs])

        if tok.startswith("**") and tok.endswith("**"):
            r.text = tok[2:-2].replace("`", "")
            r.bold = True
            if base_italic:
                r.italic = True
        elif tok.startswith("*") and tok.endswith("*"):
            r.text = tok[1:-1].replace("`", "")
            r.italic = True
            if base_bold:
                r.bold = True
        elif tok.startswith("`") and tok.endswith("`"):
            r.text = tok[1:-1]
            rFonts = OxmlElement("w:rFonts")
            for a in ["w:ascii", "w:eastAsia", "w:hAnsi", "w:cs"]:
                rFonts.set(qn(a), "Consolas")
            rPr.append(rFonts)
            sz_val = str(min(22, base_size_half_pt)) if base_size_half_pt else "22"
            for tag in ["w:sz", "w:szCs"]:
                el = rPr.find(qn(tag))
                if el is None:
                    el = OxmlElement(tag)
                    rPr.append(el)
                el.set(qn("w:val"), sz_val)
            if base_bold:
                r.bold = True
        else:
            r.text = tok
            if base_bold:
                r.bold = True
            if base_italic:
                r.italic = True


class HUITReportBuilder:
    """Bộ dựng báo cáo Word theo chuẩn mẫu Khoa CNTT - HUIT."""

    def __init__(self, template_path: Path, topic_cover: str, report_type: str, footer_topic: str):
        self.doc = docx.Document(str(template_path))
        self.body = self.doc._body._body
        self.seq_counters = {"Bảng": 0, "Hình": 0}
        self._prepare_template(topic_cover, report_type, footer_topic)

    def _prepare_template(self, topic_cover: str, report_type: str, footer_topic: str):
        # Cập nhật Trang bìa (P5: Đề tài, P6: Loại báo cáo)
        for idx, txt, sz_hp in [
            (5, topic_cover, "28"),
            (6, report_type, None),
        ]:
            p_el = self.body[idx]
            for child in list(p_el):
                if child.tag != qn("w:pPr"):
                    p_el.remove(child)
            r = OxmlElement("w:r")
            rPr = OxmlElement("w:rPr")
            rPr.append(OxmlElement("w:b"))
            rPr.append(OxmlElement("w:bCs"))
            if sz_hp:
                s1 = OxmlElement("w:sz")
                s1.set(qn("w:val"), sz_hp)
                s2 = OxmlElement("w:szCs")
                s2.set(qn("w:val"), sz_hp)
                rPr.extend([s1, s2])
            t = OxmlElement("w:t")
            t.text = txt
            r.extend([rPr, t])
            p_el.append(r)

        # Cập nhật Footer Section 2 (giữ nguyên thẻ <w:tab/> và trường PAGE, chỉ thay text trong <w:t>)
        sec2_footer = self.doc.sections[2].footer
        for p in sec2_footer.paragraphs:
            for r in p.runs:
                for t_el in r._r.findall(qn("w:t")):
                    if t_el.text and "Đề tài" in t_el.text:
                        t_el.text = f"Đề tài - {footer_topic}"

        # Xóa toàn bộ nội dung Section 2 mẫu (giữ lại body[0..30] và body[-1] là sectPr cuối)
        children = list(self.body)
        for child in children[31:-1]:
            self.body.remove(child)

    def update_intro(self, paragraphs_text: list):
        """Thay thế nội dung LỜI MỞ ĐẦU ngay trước body[30] (ngắt Section 1->2)."""
        # Tìm vị trí sect break Section 1 (tức pPr có sectPr ngay sau LỜI MỞ ĐẦU)
        sect1_p = None
        intro_idx = None
        for idx, ch in enumerate(list(self.body)):
            if ch.tag == qn("w:p") and "".join(ch.xpath(".//w:t/text()")).strip() == "LỜI MỞ ĐẦU":
                intro_idx = idx
            if intro_idx is not None and idx > intro_idx and ch.xpath("./w:pPr/w:sectPr"):
                sect1_p = ch
                break
        # Xóa các đoạn cũ giữa intro_idx và sect1_p
        children = list(self.body)
        for ch in children[intro_idx + 1 : children.index(sect1_p)]:
            self.body.remove(ch)

        for txt in paragraphs_text:
            p_new = OxmlElement("w:p")
            pPr = OxmlElement("w:pPr")
            ind = OxmlElement("w:ind")
            ind.set(qn("w:firstLine"), "720")
            pPr.append(ind)
            p_new.append(pPr)
            sect1_p.addprevious(p_new)
            p_obj = docx.text.paragraph.Paragraph(p_new, self.doc._body)
            add_rich_runs(p_obj, txt)

    def populate_existing_table(self, body_idx: int, rows_data: list, col_widths=None, aligns=None, font_hp="21"):
        """Điền dữ liệu mới vào bảng có sẵn ở phần đầu (Bảng phân công / Từ viết tắt)."""
        tbl_el = self.body[body_idx]
        tbl = docx.table.Table(tbl_el, self.doc._body)
        if col_widths:
            grid = tbl_el.find(qn("w:tblGrid"))
            if grid is not None:
                grid_cols = grid.findall(qn("w:gridCol"))
                for gc, w in zip(grid_cols, col_widths):
                    gc.set(qn("w:w"), str(w))
        # Giữ hàng 0 (header), xóa các hàng cũ còn lại và tái tạo theo rows_data[1:]
        while len(tbl.rows) > 1:
            tbl_el.remove(tbl.rows[-1]._tr)

        for ri, row_vals in enumerate(rows_data):
            if ri == 0:
                tr = tbl.rows[0]._tr
                for ci, val in enumerate(row_vals):
                    cell = tbl.rows[0].cells[ci]
                    if col_widths:
                        tcPr = cell._tc.get_or_add_tcPr()
                        tcW = tcPr.find(qn("w:tcW"))
                        if tcW is None:
                            tcW = OxmlElement("w:tcW")
                            tcPr.append(tcW)
                        tcW.set(qn("w:w"), str(col_widths[ci]))
                        tcW.set(qn("w:type"), "dxa")
                    p = cell.paragraphs[0]
                    p.text = ""
                    add_rich_runs(p, val, base_size_half_pt=int(font_hp), base_bold=True)
            else:
                row = tbl.add_row()
                trPr = row._tr.get_or_add_trPr()
                trPr.append(OxmlElement("w:cantSplit"))
                jc = OxmlElement("w:jc")
                jc.set(qn("w:val"), "center")
                trPr.append(jc)
                for ci, val in enumerate(row_vals):
                    cell = row.cells[ci]
                    set_cell_borders_and_bg(cell)
                    set_cell_margins(cell, top=55, bottom=55, left=85, right=85)
                    if col_widths:
                        tcPr = cell._tc.get_or_add_tcPr()
                        tcW = OxmlElement("w:tcW")
                        tcW.set(qn("w:w"), str(col_widths[ci]))
                        tcW.set(qn("w:type"), "dxa")
                        tcPr.append(tcW)
                    p = cell.paragraphs[0]
                    p.text = ""
                    pPr = p._p.get_or_add_pPr()
                    sp = OxmlElement("w:spacing")
                    sp.set(qn("w:line"), "252")
                    sp.set(qn("w:lineRule"), "auto")
                    pPr.append(sp)
                    al = OxmlElement("w:jc")
                    al.set(qn("w:val"), aligns[ci] if aligns else "left")
                    pPr.append(al)
                    lines = str(val).split("\n")
                    for li, line in enumerate(lines):
                        if li > 0:
                            p = cell.add_paragraph()
                            p._p.get_or_add_pPr().append(parse_xml(f'<w:spacing {nsdecls("w")} w:line="252" w:lineRule="auto"/>'))
                            p._p.get_or_add_pPr().append(parse_xml(f'<w:jc {nsdecls("w")} w:val="{aligns[ci] if aligns else "left"}"/>'))
                        add_rich_runs(p, line, base_size_half_pt=int(font_hp))

    def add_chapter(self, title: str, numbered=True, page_break=True):
        p = self.doc.add_paragraph(style="Heading 1")
        pPr = p._p.get_or_add_pPr()
        if page_break:
            pPr.append(OxmlElement("w:pageBreakBefore"))
        if numbered:
            pPr.append(parse_xml(f'<w:numPr {nsdecls("w")}><w:ilvl w:val="0"/><w:numId w:val="2"/></w:numPr>'))
        pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
        p.add_run(title)
        return p

    def add_h2(self, title: str):
        p = self.doc.add_paragraph(style="Heading 2")
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:numPr {nsdecls("w")}><w:ilvl w:val="1"/><w:numId w:val="2"/></w:numPr>'))
        p.add_run(title)
        return p

    def add_h3(self, title: str):
        p = self.doc.add_paragraph(style="Heading 3")
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:numPr {nsdecls("w")}><w:ilvl w:val="2"/><w:numId w:val="2"/></w:numPr>'))
        p.add_run(title)
        return p

    def add_para(self, text: str, indent=True, space_after=None, align="both", keep_next=False):
        p = self.doc.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        if indent:
            pPr.append(parse_xml(f'<w:ind {nsdecls("w")} w:firstLine="720"/>'))
        if keep_next:
            pPr.append(OxmlElement("w:keepNext"))
        if space_after is not None:
            pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:after="{space_after}"/>'))
        if align != "both":
            pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="{align}"/>'))
        add_rich_runs(p, text)
        return p

    def add_bullet(self, text: str):
        p = self.doc.add_paragraph(style="List Paragraph")
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:numPr {nsdecls("w")}><w:ilvl w:val="0"/><w:numId w:val="3"/></w:numPr>'))
        add_rich_runs(p, text)
        return p

    def add_formula(self, formula_text: str):
        p = self.doc.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
        pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="80" w:after="80"/>'))
        r = p.add_run(formula_text)
        r.bold = True
        r.italic = True
        return p

    def add_caption(self, seq_name: str, text: str, keep_next=False):
        self.seq_counters[seq_name] += 1
        num_val = str(self.seq_counters[seq_name])
        p = self.doc.add_paragraph(style="Caption")
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
        if keep_next:
            pPr.append(OxmlElement("w:keepNext"))
            pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="120" w:after="100"/>'))
        else:
            pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="60" w:after="120"/>'))

        def make_run(t_text, bold=False, italic=True):
            r = p.add_run(t_text)
            r.bold = bold
            r.italic = italic
            return r

        make_run(f"{seq_name} ", bold=True, italic=True)
        for elem_xml in [
            f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="begin"/></w:r>',
            f'<w:r {nsdecls("w")}><w:instrText>SEQ {seq_name}</w:instrText></w:r>',
            f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="separate"/></w:r>',
            f'<w:r {nsdecls("w")}><w:rPr><w:b/><w:i/><w:noProof/></w:rPr><w:t>{num_val}</w:t></w:r>',
            f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="end"/></w:r>',
        ]:
            p._p.append(parse_xml(elem_xml))
        make_run(f": {text}", bold=True, italic=True)
        return p

    def add_table(self, caption: str, headers: list, rows: list, col_widths: list, aligns=None, font_hp=20):
        self.add_caption("Bảng", caption, keep_next=True)
        tbl = self.doc.add_table(rows=1 + len(rows), cols=len(headers))
        tbl_el = tbl._tbl
        tblPr = tbl_el.tblPr
        # Đặt tblPr chuẩn
        for child in list(tblPr):
            tblPr.remove(child)
        tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="9072" w:type="dxa"/>'))
        tblPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
        tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))

        tblGrid = tbl_el.tblGrid
        for gc, w in zip(tblGrid.findall(qn("w:gridCol")), col_widths):
            gc.set(qn("w:w"), str(w))

        # Hàng tiêu đề
        hdr_row = tbl.rows[0]
        hdr_trPr = hdr_row._tr.get_or_add_trPr()
        hdr_trPr.append(OxmlElement("w:tblHeader"))
        hdr_trPr.append(OxmlElement("w:cantSplit"))
        hdr_trPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
        for ci, h_txt in enumerate(headers):
            cell = hdr_row.cells[ci]
            cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{col_widths[ci]}" w:type="dxa"/>'))
            set_cell_borders_and_bg(cell, fill_hex="D9D9D9")
            set_cell_margins(cell, top=55, bottom=55, left=55, right=55)
            p = cell.paragraphs[0]
            p.text = ""
            pPr = p._p.get_or_add_pPr()
            pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:line="240" w:lineRule="auto"/>'))
            pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
            add_rich_runs(p, h_txt, base_size_half_pt=font_hp, base_bold=True)

        # Các hàng dữ liệu
        for ri, row_vals in enumerate(rows):
            row = tbl.rows[ri + 1]
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
            trPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
            for ci, val in enumerate(row_vals):
                cell = row.cells[ci]
                cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{col_widths[ci]}" w:type="dxa"/>'))
                set_cell_borders_and_bg(cell)
                set_cell_margins(cell, top=45, bottom=45, left=55, right=55)
                p = cell.paragraphs[0]
                p.text = ""
                al = aligns[ci] if aligns else "left"
                pPr = p._p.get_or_add_pPr()
                pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:line="240" w:lineRule="auto"/>'))
                pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="{al}"/>'))
                add_rich_runs(p, str(val), base_size_half_pt=font_hp)
        return tbl

    def add_image(self, img_path: Path, caption: str, width_in=5.3):
        p = self.doc.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        pPr.append(OxmlElement("w:keepNext"))
        pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="100" w:after="40" w:line="240" w:lineRule="auto"/>'))
        pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
        r = p.add_run()
        r.add_picture(str(img_path), width=Inches(width_in))
        self.add_caption("Hình", caption, keep_next=False)

    def save(self, out_docx: Path):
        self.doc.save(str(out_docx))


def export_pdf_via_word(docx_path: Path, pdf_paths: list):
    ps_script = f'''
Get-Process WINWORD -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $word.Documents.Open("{docx_path}")
$doc.Fields.Update() | Out-Null
foreach ($toc in $doc.TablesOfContents) {{ $toc.Update() }}
foreach ($tof in $doc.TablesOfFigures) {{ $tof.Update() }}
$doc.Save()
'''
    for pdf in pdf_paths:
        ps_script += f'$doc.ExportAsFixedFormat("{pdf}", 17)\n'
    ps_script += '$doc.Close()\n$word.Quit()\n'
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True)


def build_btn_report():
    inv_df = pd.read_csv(RES_DIR / "A_bang_kiem_ke_27_cot.csv")
    dist_df = pd.read_csv(RES_DIR / "A_phan_bo_7_lop.csv")
    anova_df = pd.read_csv(RES_DIR / "A_xep_hang_ANOVA_F.csv")
    corr_df = pd.read_csv(RES_DIR / "B_cac_cap_tuong_quan_tren_09.csv")
    cv_df = pd.read_csv(RES_DIR / "B_bang_so_sanh_cac_mo_hinh_cv5.csv")
    clust_df = pd.read_csv(RES_DIR / "B_danh_gia_gom_cum.csv")
    f1_df = pd.read_csv(RES_DIR / "B_so_sanh_f1_recall_7_lop.csv")
    ct_df = pd.read_csv(RES_DIR / "B_doi_chieu_cum_va_nhan_that.csv")

    rb = HUITReportBuilder(
        TEMPLATE_DOCX,
        topic_cover="Đề tài: Phân loại bảy loại khuyết tật trên tấm thép (N04)",
        report_type="Báo cáo bài tập nhóm",
        footer_topic="N04",
    )

    # 1. Cập nhật Bảng phân công nhiệm vụ (body[18])
    assign_rows = [
        ["STT", "MSSV / Họ và tên", "Chi tiết công việc cụ thể", "Mức độ hoàn thành", "Ghi chú"],
        [
            "1",
            "2001240204\nNguyễn Công Khoa\n(Nhóm trưởng)",
            "Điều phối tiến độ và lập khung dự án.\nChạy ANOVA F-test, vẽ Scatter 2D bắt buộc.\nLập trình 4 mô hình phân lớp Stratified 5-Fold CV.\nTrả lời Câu hỏi 1 (mất cân bằng lớp) và chủ trì biên tập báo cáo.",
            "Hoàn thành",
            "Đúng tiến độ",
        ],
        [
            "2",
            "2001240423\nNguyễn Minh Tâm",
            "Lập bảng kiểm kê chất lượng 27 đặc trưng.\nVẽ Hist+KDE diện tích, Boxplot độ dày, Stacked Bar mác thép.\nVẽ Validation Curve, thực nghiệm gom cụm đối chiếu nhãn thật (ARI/NMI, PCA 2D), trả lời Câu hỏi 2 và đóng gói mã nguồn.",
            "Hoàn thành",
            "Đúng tiến độ",
        ],
        [
            "3",
            "2033211322\nTạ Nguyễn Nhật Tiến",
            "Khảo sát phân bố 7 lớp (Bar Chart), vẽ Violin Plot Orientation_Index.\nTính ma trận tương quan lọc cặp |r| > 0.90.\nKhảo sát Elbow, Silhouette, Davies-Bouldin (k = 2..10).\nTổng hợp 4 tài liệu chuyên ngành (Phần C) và rà soát số liệu.",
            "Hoàn thành",
            "Đúng tiến độ",
        ],
    ]
    rb.populate_existing_table(18, assign_rows, col_widths=[600, 2000, 4072, 1200, 1200], aligns=["center", "center", "left", "center", "center"], font_hp="20")

    # 2. Cập nhật Danh mục từ viết tắt (body[24])
    abbr_rows = [
        ["Viết tắt", "Ý nghĩa"],
        ["ANOVA", "Analysis of Variance: Phân tích phương sai một nhân tố (F-test)"],
        ["ARI / NMI", "Adjusted Rand Index / Normalized Mutual Information: Chỉ số tương đồng giữa cụm và nhãn thật"],
        ["CV", "Cross-Validation: Kiểm định chéo phân tầng (Stratified 5-Fold CV)"],
        ["DB Index", "Davies-Bouldin Index: Chỉ số đánh giá chất lượng gom cụm nội tại (càng nhỏ càng tốt)"],
        ["EDA", "Exploratory Data Analysis: Khám phá và trực quan hóa dữ liệu"],
        ["IQR", "Interquartile Range: Khoảng tứ phân vị dùng để phát hiện giá trị ngoại lai"],
        ["k-NN", "k-Nearest Neighbors: Thuật toán k láng giềng gần nhất"],
        ["KDE", "Kernel Density Estimation: Ước lượng hàm mật độ xác suất liên tục"],
        ["PCA", "Principal Component Analysis: Phân tích thành phần chính giảm chiều dữ liệu"],
        ["RBF", "Radial Basis Function: Nhân hàm cơ sở bán kính dùng trong SVM phi tuyến"],
        ["RF / SVM", "Random Forest (Rừng ngẫu nhiên) / Support Vector Machine (Máy véc-tơ hỗ trợ)"],
        ["WCSS", "Within-Cluster Sum of Squares: Tổng bình phương khoảng cách nội cụm (Inertia)"],
    ]
    rb.populate_existing_table(24, abbr_rows, col_widths=[1900, 7172], aligns=["center", "left"], font_hp="21")

    # 3. Lời mở đầu
    rb.update_intro([
        "Trong dây chuyền sản xuất thép tấm công nghiệp, việc tự động phát hiện và phân loại chính xác các khuyết tật bề mặt ngay từ ảnh cảm biến quang học đóng vai trò quyết định đến chất lượng đầu ra và chi phí vận hành. Bài tập nhóm mã đề tài **N04** sử dụng bộ dữ liệu chuẩn **steel-plates-fault** (version 3 trên OpenML, 1.941 mẫu tấm thép với 27 đặc trưng kỹ thuật và 7 loại khuyết tật) nhằm khảo sát bài toán phân lớp đa lớp mất cân bằng kết hợp đánh giá cấu trúc gom cụm không giám sát.",
        "Báo cáo được tổ chức thành năm chương bám sát năm phần yêu cầu của đề bài (**Phần A đến Phần E**). Chương 1 trình bày quy trình thu thập, kiểm kê chất lượng 27 thuộc tính và trực quan hóa 6 biểu đồ EDA khác loại kèm xếp hạng ANOVA F-test. Chương 2 trình bày tiền xử lý chống rò rỉ dữ liệu (`Pipeline`), phân tích tương quan, kiểm định chéo phân tầng 5 phần cho 4 họ thuật toán phân lớp, đường cong kiểm chứng (`Validation Curve`) và khảo sát 2 thuật toán gom cụm. Chương 3 giải quyết trực diện hai câu hỏi nghiên cứu trọng tâm về mất cân bằng lớp (`Macro F1` vs `Micro F1`) và mức độ tách/chồng lấn cụm. Chương 4 tổng hợp bốn tài liệu chuyên ngành và ma trận vận dụng, còn Chương 5 trình bày tổ chức làm việc nhóm, đánh giá chéo và khai báo sử dụng công cụ AI.",
    ])

    # =========================================================================
    # CHƯƠNG 1: THU THẬP VÀ KHÁM PHÁ DỮ LIỆU (PHẦN A)
    # =========================================================================
    rb.add_chapter("THU THẬP VÀ KHÁM PHÁ DỮ LIỆU")

    rb.add_h2("Nguồn gốc bộ dữ liệu và đối chiếu kích thước")
    rb.add_para(
        "Bộ dữ liệu `steel-plates-fault` được thu thập và công bố bởi Trung tâm Nghiên cứu Khoa học Truyền thông Semeion (Semeion Research Center of Sciences of Communication, Roma, Ý) phối hợp cùng các nhà máy cán thép châu Âu (Buscema và cộng sự, 2010). Mục tiêu nguyên bản của nghiên cứu là phát triển các bộ phân lớp tự động nhận diện khuyết tật bề mặt tấm thép từ ảnh quét quang học trên băng chuyền."
    )
    rb.add_para(
        "Khi tải trực tiếp bằng lệnh `fetch_openml('steel-plates-fault', version=3, as_frame=True, parser='auto')`, ma trận đặc trưng thu được có kích thước chính xác **1.941 dòng × 27 cột đặc trưng số** cùng biến mục tiêu gồm **7 lớp khuyết tật**, khớp hoàn toàn với thông số phân công của đề tài **N04** (`1.941 × 27`, 7 lớp). Lưu ý về cấu trúc: phiên bản 1 ban đầu biểu diễn 7 loại lỗi bằng 7 cột nhị phân One-Hot, còn phiên bản `version=3` quy chuẩn hóa thành ma trận 27 đặc trưng và cột nhãn đa lớp duy nhất."
    )

    rb.add_h2("Ý nghĩa vật lý của 27 đặc trưng kỹ thuật và 7 loại lỗi")
    rb.add_para("Dựa trên mô tả chuẩn của bộ dữ liệu (`d.DESCR`), 27 đặc trưng kỹ thuật được phân chia thành năm nhóm chức năng chính:")
    rb.add_bullet("**Nhóm tọa độ không gian (4 cột):** `X_Minimum`, `X_Maximum` (pixel theo chiều ngang dải thép, 0–1.705) và `Y_Minimum`, `Y_Maximum` (vị trí dọc theo chiều dài cuộn thép, 6.712–12.987.692).")
    rb.add_bullet("**Nhóm kích thước và chu vi (3 cột):** `Pixels_Areas` (tổng diện tích vùng lỗi tính bằng số điểm ảnh), `X_Perimeter` và `Y_Perimeter` (chu vi chiếu lên trục X và trục Y).")
    rb.add_bullet("**Nhóm cường độ độ sáng quang học (4 cột):** `Sum_of_Luminosity` (tổng độ sáng vùng lỗi), `Minimum_of_Luminosity`, `Maximum_of_Luminosity` và chỉ số độ sáng tương đối `Luminosity_Index`.")
    rb.add_bullet("**Nhóm thông số dây chuyền và vật liệu (4 cột):** `Length_of_Conveyer` (chiều dài băng chuyền), hai biến chỉ báo nhị phân mác thép `TypeOfSteel_A300`, `TypeOfSteel_A400`, và độ dày tấm thép `Steel_Plate_Thickness` (mm, từ 40 đến 300 mm).")
    rb.add_bullet("**Nhóm chỉ số hình dạng và biến đổi phi tuyến (12 cột):** gồm `Edges_Index`, `Empty_Index`, `Square_Index`, `Outside_X_Index`, `Edges_X_Index`, `Edges_Y_Index`, `Outside_Global_Index`, chỉ số định hướng `Orientation_Index = (ΔY − ΔX) / (ΔY + ΔX)` nằm trong đoạn `[−1, 1]`, cùng 4 đặc trưng biến đổi phi tuyến (`LogOfAreas`, `Log_X_Index`, `Log_Y_Index`, `SigmoidOfAreas`).")

    rb.add_para("Bảy nhãn lớp khuyết tật bao gồm: `Other_Faults` (các lỗi khác không điển hình), `Bumps` (vết phồng rộp do bọt khí), `K_Scratch` (vết cào dọc kéo dài theo chiều cán), `Z_Scratch` (vết cào hình chữ Z), `Pastry` (tạp chất xỉ bột kim loại cán dính), `Stains` (vết ố dầu loang màu) và `Dirtiness` (vết bám bụi bẩn quy mô nhỏ).")

    rb.add_h2("Bảng kiểm kê chất lượng 27 cột đặc trưng")
    rb.add_para("Toàn bộ 27 cột đều có kiểu số thực `float64`, **0 ô khuyết (0,0%)** và **0 bản ghi trùng lặp**. Tuy nhiên, thang đo biến thiên rất rộng: `Y_Minimum` đạt trung bình `1,65 × 10⁶` với độ lệch chuẩn `1,77 × 10⁶`, trong khi `Outside_X_Index` có trung bình chỉ `0,0334`. Bảng 1 trình bày đầy đủ thông số kiểm kê của 27 thuộc tính.")

    def fmt_num(v):
        av = abs(v)
        if av >= 10000:
            return f"{v:.2e}"
        if av >= 10:
            return f"{v:.1f}"
        return f"{v:.3f}"

    inv_headers = ["STT", "Tên đặc trưng", "Khuyết", "Unique", "Min", "Max", "Mean", "Median", "Std"]
    inv_rows = []
    for _, r in inv_df.iterrows():
        inv_rows.append([
            str(int(r["STT"])),
            f"**{r['Ten_cot']}**",
            "0",
            str(int(r["So_gia_tri_khac_nhau"])),
            fmt_num(r["Min"]),
            fmt_num(r["Max"]),
            fmt_num(r["Mean"]),
            fmt_num(r["Median"]),
            fmt_num(r["Std"]),
        ])
    rb.add_table(
        "Kiểm kê chất lượng dữ liệu 27 đặc trưng bộ Steel Plates Faults (1.941 mẫu)",
        inv_headers,
        inv_rows,
        col_widths=[450, 2000, 750, 720, 1000, 1050, 1050, 1000, 1052],
        aligns=["center", "left", "center", "center", "right", "right", "right", "right", "right"],
        font_hp=17,
    )

    rb.add_h2("Phân tích mất cân bằng 7 lớp và bộ biểu đồ EDA")
    rb.add_para("Ba lớp phổ biến (`Other_Faults` 34,67%, `Bumps` 20,71%, `K_Scratch` 20,14%) chiếm tới **75,52%** tổng số mẫu, trong khi `Stains` (72 mẫu, 3,71%) và `Dirtiness` (55 mẫu, 2,83%) ít hơn lớp đa số trên **12 lần**. Bảng 2 và Hình 1 tóm tắt mức độ mất cân bằng này.")

    dist_headers = ["STT", "Loại khuyết tật", "Số lượng mẫu", "Tỉ lệ (%)", "Mức độ phân bố"]
    dist_notes = {
        "Other_Faults": "Lớp đa số lớn nhất",
        "Bumps": "Lớp phổ biến thứ hai",
        "K_Scratch": "Vết cào dọc (rất đặc trưng)",
        "Z_Scratch": "Lớp trung bình (100% thép A400)",
        "Pastry": "Lớp hiếm (dễ nhầm sang Bumps)",
        "Stains": "Lớp hiếm (độ sáng riêng biệt)",
        "Dirtiness": "Lớp cực hiếm (ít mẫu nhất)",
    }
    dist_rows = []
    for i, r in enumerate(dist_df.itertuples(), start=1):
        fname = getattr(r, "Fault_Type", r[1]) if "Fault_Type" in dist_df.columns else r[1]
        cnt = int(getattr(r, "So_luong_mau", r[2]))
        pct = float(r[3]) if hasattr(r, "__len__") else float(r._3)
        dist_rows.append([str(i), f"**{fname}**", str(cnt), f"{pct:.2f}%", dist_notes.get(fname, "")])
    rb.add_table(
        "Số lượng mẫu và tỉ lệ phân bố 7 loại khuyết tật tấm thép",
        dist_headers,
        dist_rows,
        col_widths=[550, 1800, 1250, 1150, 4322],
        aligns=["center", "left", "center", "center", "left"],
        font_hp=20,
    )

    rb.add_image(IMG_DIR / "Hinh_01_BarChart_PhanBoLop.png", "Biểu đồ cột phân bố số lượng và tỉ lệ 7 loại khuyết tật", width_in=4.7)
    rb.add_para("**Nhận xét Hình 1:** Sự chênh lệch 12,2 lần giữa `Other_Faults` (673 mẫu) và `Dirtiness` (55 mẫu) đòi hỏi quy trình phải chia dữ liệu theo phân tầng (Stratified) và dùng chỉ số `Macro F1` thay vì chỉ nhìn `Accuracy`.")

    rb.add_image(IMG_DIR / "Hinh_02_HistKDE_DienTich.png", "Phân bố diện tích vùng lỗi trước và sau biến đổi log10 (Histogram & KDE)", width_in=5.2)
    rb.add_para("**Nhận xét Hình 2:** Biến gốc `Pixels_Areas` bị lệch phải cực đoan (đuôi kéo tới 152.655 pixel); sau khi biến đổi `log₁₀(Pixels_Areas)` thành `LogOfAreas`, phân bố trở về dạng cân đối gần chuẩn giúp ổn định khoảng cách cho SVM và k-NN.")

    rb.add_image(IMG_DIR / "Hinh_03_Boxplot_DoDayThep.png", "Biểu đồ hộp phân bố độ dày tấm thép (mm) theo 7 loại khuyết tật", width_in=4.9)
    rb.add_para("**Nhận xét Hình 3:** Khuyết tật `Pastry` xuất hiện nhiều trên tấm thép dày (trung vị khoảng 80 mm, ngoại lai tới 300 mm), còn `K_Scratch` và `Z_Scratch` tập trung chủ yếu ở dải thép mỏng (40–70 mm).")

    rb.add_image(IMG_DIR / "Hinh_04_ViolinPlot_Orientation.png", "Biểu đồ đàn vĩ cầm phân bố chỉ số định hướng Orientation_Index theo 7 lớp", width_in=4.9)
    rb.add_para("**Nhận xét Hình 4:** Với công thức `Orientation_Index = (ΔY − ΔX) / (ΔY + ΔX)` thuộc `[−1, 1]`, lỗi `K_Scratch` có phân bố dồn sát cận trên (`+0,8` đến `+1,0`), tách biệt rõ về hình học so với `Bumps` hay `Stains` quanh `0,0`.")

    rb.add_image(IMG_DIR / "Hinh_05_StackedBar_MacThep.png", "Biểu đồ cột chồng 100% tỉ lệ mác thép A300 và A400 theo từng loại lỗi", width_in=4.8)
    rb.add_para("**Nhận xét Hình 5:** 100% mẫu `Z_Scratch` và gần 90% mẫu `K_Scratch` xảy ra trên mác thép `A400`, trong khi `Dirtiness` và `Pastry` phổ biến hơn trên thép `A300`, chứng tỏ hai biến mác thép mang tín hiệu phân lớp mạnh.")

    rb.add_h2("Xếp hạng ANOVA F-test và Biểu đồ phân tán 2D (Bắt buộc)")
    rb.add_para("Nhóm tính kiểm định phương sai đơn biến ANOVA F-test trên toàn bộ 27 đặc trưng để có căn cứ định lượng chọn cặp đặc trưng cho biểu đồ phân tán 2D. Bảng 3 liệt kê Top 5 đặc trưng cao nhất cùng vị trí thứ 11 của `Orientation_Index`.")

    anova_notes = {
        "Log_X_Index": "Kích thước bề rộng vùng lỗi theo logarit (đứng đầu F-test)",
        "LogOfAreas": "Tổng diện tích vùng lỗi (logarit, tương quan rất cao với Log_X_Index)",
        "Edges_Y_Index": "Chỉ số góc cạnh biên theo phương dọc",
        "Outside_X_Index": "Tỉ lệ vượt biên theo trục ngang",
        "Sum_of_Luminosity": "Tổng cường độ sáng toàn vùng lỗi",
        "Orientation_Index": "Chỉ số định hướng hình học độc lập với kích thước (Hạng 11)",
    }
    anova_pick = pd.concat([anova_df.head(5), anova_df[anova_df["Dac_trung"] == "Orientation_Index"]])
    anova_rows = []
    for _, r in anova_pick.iterrows():
        rank = int(anova_df.index[anova_df["Dac_trung"] == r["Dac_trung"]][0]) + 1
        p_str = "0.00e+00" if r["p_value"] == 0 else f"{r['p_value']:.2e}"
        anova_rows.append([str(rank), f"**{r['Dac_trung']}**", f"{r['ANOVA_F_Score']:.2f}", p_str, anova_notes.get(r["Dac_trung"], "")])
    rb.add_table(
        "Xếp hạng đặc trưng theo kiểm định ANOVA F-test (Top 5 và Orientation_Index)",
        ["Hạng", "Tên đặc trưng", "ANOVA F", "p-value", "Ý nghĩa kỹ thuật"],
        anova_rows,
        col_widths=[600, 1950, 1000, 1150, 4372],
        aligns=["center", "left", "center", "center", "left"],
        font_hp=19,
    )

    rb.add_image(IMG_DIR / "Hinh_06_Scatter2D_PhanTachLop.png", "Biểu đồ phân tán 2D giữa Log_X_Index và Orientation_Index tô theo 7 lớp (Bắt buộc)", width_in=5.1)
    rb.add_para("**Căn cứ chọn và nhận xét Hình 6:** Thay vì ghép hai biến kích thước cùng nhóm (`Log_X_Index` đứng hạng 1, `F = 445,95` với `LogOfAreas` hạng 2 vốn cộng tuyến với nhau), nhóm chọn `Log_X_Index` (`F = 445,95`) kết hợp cùng `Orientation_Index` (`F = 124,92`, đại diện hình học độc lập) để hai trục không trùng thông tin. Trên mặt phẳng 2D, `K_Scratch` tách hẳn lên vùng góc trên-phải (`Orientation > 0,7`), `Stains` dồn ở góc dưới-trái, nhưng `Bumps`, `Pastry` và `Other_Faults` vẫn chồng lấn mạnh ở vùng giữa, đòi hỏi bộ phân lớp phi tuyến trong không gian 27 chiều.")

    # =========================================================================
    # CHƯƠNG 2: TIỀN XỬ LÝ, TƯƠNG QUAN VÀ MÔ HÌNH HÓA (PHẦN B)
    # =========================================================================
    rb.add_chapter("TIỀN XỬ LÝ, PHÂN TÍCH TƯƠNG QUAN VÀ MÔ HÌNH HÓA")

    rb.add_h2("Tiền xử lý dữ liệu và nguyên tắc chống rò rỉ")
    rb.add_bullet("**Ô khuyết và trùng lặp:** Bằng 0 trên toàn tập (`1.941 × 27`), giữ nguyên 100% số mẫu.")
    rb.add_bullet("**Xử lý ngoại lai và thang đo:** Thay vì cắt bỏ các tấm thép có khuyết tật diện tích cực lớn (vốn là mẫu thật của lớp lỗi nặng), nhóm giữ nguyên và bọc `StandardScaler()` bên trong `Pipeline` cho các mô hình nhạy cảm khoảng cách (`SVM`, `k-NN`, `Logistic Regression`) để thống kê `mean`/`std` chỉ được ước lượng trên phần tập huấn luyện (`X_train`) của từng fold, triệt tiêu rò rỉ dữ liệu.")
    rb.add_bullet("**Mã hóa nhãn:** Dùng `LabelEncoder` chuyển 7 chuỗi tên lớp thành số nguyên `0..6`.")

    rb.add_h2("Ma trận tương quan Pearson và đa cộng tuyến")
    rb.add_para("Nhóm tính hệ số tương quan tuyến tính Pearson `r` giữa toàn bộ `27 × 26 / 2 = 351` cặp thuộc tính và lọc ra **7 cặp có `|r| > 0,90`** (Bảng 4, Hình 7).")

    corr_explain = {
        ("Y_Minimum", "Y_Maximum"): "Điểm đầu và cuối dọc băng chuyền dài tới 10⁷ pixel nên chênh lệch kích thước vết lỗi gần như bằng 0",
        ("TypeOfSteel_A300", "TypeOfSteel_A400"): "Hai biến chỉ báo bù nhau hoàn toàn (chọn A300 thì không phải A400)",
        ("X_Minimum", "X_Maximum"): "Tọa độ bắt đầu và kết thúc ngang tấm thép cùng di chuyển theo vị trí vết lỗi",
        ("Pixels_Areas", "Sum_of_Luminosity"): "Tổng độ sáng tăng tuyến tính theo số điểm ảnh của vùng khuyết tật",
        ("Pixels_Areas", "X_Perimeter"): "Chu vi hình chiếu ngang tăng đồng biến với diện tích vùng lỗi",
        ("X_Perimeter", "Sum_of_Luminosity"): "Quan hệ bắc cầu qua kích thước diện tích giữa chu vi và tổng độ sáng",
        ("X_Perimeter", "Y_Perimeter"): "Chu vi hai phương ngang – dọc đồng thời mở rộng theo cỡ khuyết tật",
    }
    corr_rows = []
    for i, r in enumerate(corr_df.itertuples(), start=1):
        d1, d2, hr = r.Dac_trung_1, r.Dac_trung_2, r.He_so_r
        corr_rows.append([str(i), f"**{d1}**", f"**{d2}**", f"{hr:+.4f}", corr_explain.get((d1, d2), "")])
    rb.add_table(
        "Danh sách 7 cặp thuộc tính có hệ số tương quan |r| > 0,90",
        ["STT", "Đặc trưng 1", "Đặc trưng 2", "Hệ số r", "Giải thích bản chất"],
        corr_rows,
        col_widths=[480, 1750, 1980, 920, 3942],
        aligns=["center", "left", "left", "center", "left"],
        font_hp=19,
    )

    rb.add_image(IMG_DIR / "Hinh_07_Correlation_Heatmap.png", "Ma trận tương quan Pearson giữa 27 đặc trưng kỹ thuật tấm thép", width_in=4.8)
    rb.add_para("**Nhận xét Hình 7:** Hiện tượng cộng tuyến hoàn hảo (`r = ±1,0000`) giữa `Y_Minimum`–`Y_Maximum` và `TypeOfSteel_A300`–`TypeOfSteel_A400` khiến mô hình tuyến tính (`Logistic Regression`) khó tách trọng số ổn định, trong khi `Random Forest` và `SVM (RBF)` kháng đa cộng tuyến tốt hơn.")

    rb.add_h2("Đánh giá 4 thuật toán phân lớp qua Stratified 5-Fold CV")
    rb.add_para("Nhóm thử nghiệm 4 thuật toán thuộc 4 họ khác nhau (`Ensemble Bagging`, `Kernel SVM`, `Instance-based k-NN` và `Linear Logistic Regression`), áp dụng đúng `Pipeline(StandardScaler -> Classifier)` và `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`. Kết quả trung bình ± độ lệch chuẩn trình bày ở Bảng 5 và Hình 8.")

    fam_map = {
        "Random Forest": "Ensemble Bagging",
        "SVM (RBF Kernel)": "Kernel-based",
        "k-Nearest Neighbors (k=5)": "Instance-based",
        "Logistic Regression": "Linear Model",
    }
    cv_rows = []
    for _, r in cv_df.iterrows():
        alg = r["Thuat_toan"]
        cv_rows.append([
            fam_map.get(alg, ""),
            f"**{alg}**",
            r["Accuracy"],
            r["Macro_F1"],
            r["Micro_F1"],
            r["Thoi_gian_fit_s"],
        ])
    rb.add_table(
        "Tổng hợp hiệu năng 4 mô hình phân lớp khác họ qua Stratified 5-Fold CV (Pipeline chuẩn)",
        ["Họ mô hình", "Mô hình", "Accuracy", "Macro F1", "Micro F1", "Fit time (s)"],
        cv_rows,
        col_widths=[1350, 1822, 1450, 1450, 1450, 1550],
        aligns=["left", "left", "center", "center", "center", "center"],
        font_hp=18,
    )

    rb.add_image(IMG_DIR / "Hinh_08_SoSanh_HieuNang_PhanLop.png", "So sánh Accuracy, Micro F1 và Macro F1 của 4 họ mô hình qua 5-Fold CV", width_in=4.8)
    rb.add_para("**Nhận xét Bảng 5 và Hình 8:** `SVM (RBF Kernel)` đạt hiệu năng cao nhất (**Accuracy 0,7692 ± 0,0221**, **Macro F1 0,7876 ± 0,0256**), theo rất sát là `Random Forest` (**Accuracy 0,7651 ± 0,0054**, **Macro F1 0,7843 ± 0,0132**) với độ ổn định giữa các fold cao nhất (`std = 0,0054` cho Accuracy). Cả hai đều vượt xa ranh giới tuyến tính của `Logistic Regression` (**Macro F1 0,7157 ± 0,0197**), khẳng định cấu trúc dữ liệu là phi tuyến.")

    rb.add_h2("Đường cong kiểm chứng (Validation Curve) theo độ sâu cây Random Forest")
    rb.add_image(IMG_DIR / "Hinh_09_Validation_Curve_RF.png", "Đường cong kiểm chứng (Validation Curve) theo max_depth của Random Forest", width_in=4.9)
    rb.add_para(
        "**Phân tích Bias–Variance trên Hình 9:** Trong vùng dưới khớp (`max_depth ≤ 6`), cây quá nông nên điểm `Train Macro F1` chỉ đạt `0,3394–0,7467` và `Validation Macro F1` đạt `0,3354–0,6673` (độ chệch cao). Từ vùng `max_depth = 12–16`, điểm kiểm chứng đạt vùng tối ưu (`0,7843 ± 0,0132` tại `depth=12` và đỉnh `0,7975 ± 0,0048` tại `depth=16`). Khi `max_depth ≥ 20`, điểm huấn luyện chạm mức tuyệt đối `1,0000` (100% ghi nhớ dữ liệu train) trong khi điểm kiểm chứng giảm nhẹ về `0,7929–0,7933`, biểu hiện rõ hiện tượng quá khớp (High Variance)."
    )

    rb.add_h2("Khảo sát hai thuật toán gom cụm K-Means và Hierarchical (Ward)")
    rb.add_para("Nhóm khảo sát hai thuật toán gom cụm khác nguyên lý (`K-Means` phân hoạch theo tâm cụm và `Agglomerative Hierarchical` liên kết Ward) từ `k = 2` đến `10` trên không gian chuẩn hóa `StandardScaler`, đồng thời tính chỉ số trung bình ± độ lệch chuẩn qua 5 fold (fit scaler riêng từng fold) bên cạnh giá trị trên toàn tập (Bảng 6, Hình 10).")

    clust_rows = []
    for _, r in clust_df.iterrows():
        clust_rows.append([
            f"k = {int(r['So_cum_k'])}",
            f"{r['KMeans_Inertia']:,.1f}",
            f"{r['KMeans_Silhouette']:.4f} ({r['KMeans_Silhouette_CV5']})",
            f"{r['KMeans_DB_CV5']}",
            f"{r['Hierarchical_Silhouette']:.4f} ({r['Hierarchical_Silhouette_CV5']})",
            f"{r['Hierarchical_DB_CV5']}",
        ])
    rb.add_table(
        "Chỉ số nội tại gom cụm k = 2..10 trên toàn tập và qua 5-Fold CV (trung bình ± độ lệch chuẩn)",
        ["k", "K-Means Inertia", "KM Silhouette (Toàn tập / CV5)", "KM DB Index (CV5)", "Hier Silhouette (Toàn tập / CV5)", "Hier DB Index (CV5)"],
        clust_rows,
        col_widths=[600, 1250, 2100, 1500, 2122, 1500],
        aligns=["center", "right", "center", "center", "center", "center"],
        font_hp=17,
    )

    rb.add_image(IMG_DIR / "Hinh_10_Clustering_Elbow_Silhouette.png", "Khảo sát số cụm tối ưu bằng biểu đồ Elbow và Silhouette Score", width_in=4.7)
    rb.add_para("**Biện luận chọn số cụm (Hình 10):** Đường cong Elbow không tạo góc gãy sắc nét (uốn nhẹ quanh `k = 4–6`), còn `Silhouette Score` đạt cực đại tại **k = 2** (`0,3032` cho K-Means; `0,3075 ± 0,0144` qua CV5), phản ánh cấu trúc tách đôi tự nhiên mạnh nhất theo 2 mác thép `A300` và `A400`. Tại `k = 7` (bằng số loại khuyết tật thật), Silhouette rớt xuống `0,1969` (`0,2033 ± 0,0054` CV5), báo hiệu các lớp lỗi không tạo thành 7 cụm rời rạc.")

    # =========================================================================
    # CHƯƠNG 3: GIẢI QUYẾT HAI CÂU HỎI NGHIÊN CỨU CỦA ĐỀ TÀI N04
    # =========================================================================
    rb.add_chapter("GIẢI QUYẾT HAI CÂU HỎI NGHIÊN CỨU CỦA ĐỀ TÀI N04")

    rb.add_h2("Câu hỏi 1: Mất cân bằng lớp và so sánh Macro F1 với Micro F1")
    rb.add_para(
        "Đề bài đặt câu hỏi: *“Bảy loại khuyết tật rất lệch nhau về số lượng. Mô hình có bỏ quên hẳn các lớp hiếm không? So sánh F1 vĩ mô với F1 vi mô và giải thích vì sao hai con số lệch nhau.”* Để trả lời định lượng, nhóm đối chiếu `Recall` và `F1` từng lớp thu được từ dự đoán chéo `5-Fold CV` của `Random Forest` chuẩn (`class_weight=None`) và bản có cân bằng trọng số (`class_weight='balanced'`) (Bảng 7, Hình 11)."
    )

    f1_rows = []
    for _, r in f1_df.iterrows():
        cls = r["Lop_khuyet_tat"]
        f1_rows.append([
            f"**{cls}**",
            str(int(r["So_mau_thuc_te"])),
            f"{r['Recall_RF_Chuan']:.4f}",
            f"{r['F1_RF_Chuan']:.4f}",
            f"{r['Recall_RF_Balanced']:.4f}",
            f"{r['F1_RF_Balanced']:.4f}",
        ])
    rb.add_table(
        "So sánh Recall và F1 từng lớp giữa Random Forest chuẩn và Random Forest Balanced",
        ["Lớp khuyết tật", "Số mẫu", "Recall (RF Chuẩn)", "F1 (RF Chuẩn)", "Recall (RF Balanced)", "F1 (RF Balanced)"],
        f1_rows,
        col_widths=[1800, 950, 1550, 1550, 1650, 1572],
        aligns=["left", "center", "center", "center", "center", "center"],
        font_hp=19,
    )

    rb.add_image(IMG_DIR / "Hinh_11_Confusion_Matrix_RF.png", "Ma trận nhầm lẫn (Confusion Matrix) của Random Forest qua 5-Fold CV", width_in=4.5)
    rb.add_para("**Kết luận cho Câu hỏi 1:**", keep_next=True)
    rb.add_bullet("**Mô hình chuẩn KHÔNG bỏ quên hẳn các lớp hiếm**, nhưng làm tụt Recall nghiêm trọng ở lớp hiếm có đặc trưng giao thoa: lớp hiếm `Pastry` (158 mẫu) chỉ đạt **Recall = 0,4747** (bị đoán nhầm phần lớn sang `Other_Faults` và `Bumps`), `Dirtiness` (55 mẫu) đạt `0,7455`, trong khi lớp hiếm `Stains` (72 mẫu) vẫn đạt `0,9028` nhờ cường độ sáng đặc trưng.")
    rb.add_bullet("**Giải thích sự lệch giữa Macro F1 và Micro F1:** Trong phân lớp đa lớp đơn nhãn, `Micro F1` cộng dồn tổng số dự đoán đúng/sai toàn cục nên trùng với `Accuracy` (**0,7651**) và bị kéo bởi 3 lớp đa số (chiếm 75,5% số mẫu). Ngược lại, `Macro F1 = (1/7) ∑ F1,ᵢ` chia đều trọng số `1/7` cho cả lớp 55 mẫu lẫn 673 mẫu. Ở `Random Forest` chuẩn, dù `Pastry` bị kéo xuống `0,5682`, các lớp dễ như `K_Scratch` (`0,9649`) và `Stains` (`0,9220`) đạt F1 rất cao nên kéo trung bình không trọng số `Macro F1` (**0,7843**) nhỉnh hơn `Micro F1` (**0,7651**), trong khi `Other_Faults` chiếm 34,7% dữ liệu chỉ đạt F1 `0,7130` kéo `Micro F1` xuống thấp.")
    rb.add_bullet("**Hiệu quả cân bằng lớp:** Bật `class_weight='balanced'` nâng `Recall` của `Pastry` từ **47,47% lên 77,22%** (+29,75 điểm %), của `Dirtiness` từ **74,55% lên 85,45%** và nâng `Macro F1` tổng thể (tính gộp toàn bộ 1.941 dự đoán out-of-fold qua `cross_val_predict`) từ `0,7850` (tương ứng trung bình 5-fold `0,7843 ± 0,0132` ở Bảng 5) lên `0,8005` (đánh đổi bằng việc `Recall` của lớp đa số `Other_Faults` giảm từ `0,7623` xuống `0,5854`).")

    rb.add_h2("Câu hỏi 2: Các loại khuyết tật có tự tách thành cụm riêng không?")
    rb.add_para(
        "Nhóm chạy `K-Means` không giám sát với `k = 7` cụm (tương ứng 7 lớp, hoàn toàn ẩn nhãn trong lúc gom cụm), rồi lập ma trận chéo đối chiếu giữa 7 cụm thu được và 7 nhãn thực tế (Bảng 8, Hình 12)."
    )

    ct_cols = list(ct_df.columns)
    ct_headers = ["Cụm KM"] + [c.replace("_", " ") for c in ct_cols[1:]] + ["Tổng"]
    ct_rows = []
    for _, r in ct_df.iterrows():
        vals = [int(r[c]) for c in ct_cols[1:]]
        ct_rows.append([f"Cụm {int(r[ct_cols[0]])}"] + [str(v) for v in vals] + [str(sum(vals))])
    rb.add_table(
        "Ma trận chéo đối chiếu 7 cụm K-Means với 7 nhãn khuyết tật thực tế (N = 1.941)",
        ct_headers,
        ct_rows,
        col_widths=[1000, 950, 1000, 1050, 1250, 900, 900, 1100, 922],
        aligns=["left"] + ["center"] * 8,
        font_hp=17,
    )

    rb.add_image(IMG_DIR / "Hinh_12_PCA2D_Clusters_vs_TrueLabels.png", "Đối chiếu không gian 2D PCA giữa Nhãn thực tế (trái) và Cụm K-Means k=7 (phải)", width_in=5.3)
    rb.add_para("**Kết luận cho Câu hỏi 2:**", keep_next=True)
    rb.add_bullet("**Chỉ số tương đồng định lượng rất thấp:** `ARI = 0,1611` và `NMI = 0,3018` trên thang `[0, 1]`. Điều này chứng minh các loại khuyết tật **KHÔNG TỰ TÁCH THÀNH 7 CỤM RIÊNG BIỆT** mà chồng lấn nặng nề trong không gian đặc trưng không giám sát.")
    rb.add_bullet("**Chi tiết chồng lấn và ngoại lệ cục bộ:** Cụm 4 trộn lẫn `254 Bumps`, `216 Other_Faults`, `104 Z_Scratch` và `32 Pastry`; Cụm 6 trộn lẫn `207 Other_Faults`, `109 Pastry`, `76 Z_Scratch` và `44 Dirtiness`; riêng Cụm 5 chỉ chứa đúng 1 mẫu dị biệt của `K_Scratch`. Duy nhất hai lớp có cấu trúc vật lý quá đặc thù là `K_Scratch` (tập trung `325/391` mẫu vào Cụm 2 và Cụm 3) và `Stains` (`71/72` mẫu nằm trong Cụm 0, dù vẫn lẫn với `Other_Faults`). Do đó, trong thực tế sản xuất bắt buộc phải dùng học có giám sát phi tuyến (`SVM RBF` hoặc `Random Forest`) thay cho gom cụm thuần túy.")

    # =========================================================================
    # CHƯƠNG 4: TỰ HỌC VÀ VẬN DỤNG TÀI LIỆU CHUYÊN NGÀNH (PHẦN C)
    # =========================================================================
    rb.add_chapter("TỰ HỌC VÀ VẬN DỤNG TÀI LIỆU CHUYÊN NGÀNH")

    rb.add_para("Nhóm chủ động tìm đọc và vận dụng bốn tài liệu học thuật cốt lõi (ba công trình quốc tế tiếng Anh và một giáo trình tiếng Việt) để làm nền tảng cho mọi quyết định kỹ thuật xuyên suốt bài làm:")
    rb.add_bullet("[1] **Buscema, M., Terzi, S., & Tastle, W. (2010).** *A New Meta-Classifier.* IEEE NAFIPS 2010, DOI: 10.1109/NAFIPS.2010.5548298 — tài liệu gốc công bố bộ dữ liệu tấm thép Semeion.")
    rb.add_bullet("[2] **Pedregosa, F. và cộng sự (2011).** *Scikit-learn: Machine Learning in Python.* JMLR 12, tr. 2825–2830 — cơ sở triển khai `Pipeline`, `StratifiedKFold`, `validation_curve` chống rò rỉ.")
    rb.add_bullet("[3] **He, H., & Garcia, E. A. (2009).** *Learning from Imbalanced Data.* IEEE TKDE 21(9), DOI: 10.1109/TKDE.2008.239 — cơ sở phân biệt `Macro F1` vs `Micro F1` và trọng số phạt lớp `class_weight='balanced'`.")
    rb.add_bullet("[4] **Vũ Hữu Tiệp (2020).** *Machine Learning cơ bản.* NXB Thông tin và Truyền thông — tài liệu lý thuyết nền tảng về khoảng cách Euclidean, K-Means, gom cụm phân cấp và chuẩn hóa dữ liệu.")

    ref_rows = [
        ["1", "Buscema et al. (2010)\n(IEEE NAFIPS)", "Hiểu xuất xứ Semeion, bản chất vật lý của 27 đặc trưng cảm biến và 7 loại lỗi cán thép", "Chương 1 (Mục 1.1 & 1.2)"],
        ["2", "Pedregosa et al. (2011)\n(JMLR)", "Quy trình Pipeline chống rò rỉ dữ liệu, Stratified 5-Fold CV và Validation Curve", "Chương 2 (Mục 2.1, 2.3, 2.4)"],
        ["3", "He & Garcia (2009)\n(IEEE TKDE)", "Đánh giá phân lớp mất cân bằng, phân biệt Macro/Micro F1 và kỹ thuật cân bằng trọng số", "Chương 3 (Mục 3.1 – Câu hỏi 1)"],
        ["4", "Vũ Hữu Tiệp (2020)\n(ML Cơ bản)", "Toán học gom cụm K-Means, liên kết Ward và chỉ số Silhouette / Davies-Bouldin", "Chương 2 (Mục 2.5) & Chương 3 (Mục 3.2)"],
    ]
    rb.add_table(
        "Ma trận vận dụng bốn tài liệu chuyên ngành vào các phần báo cáo",
        ["STT", "Tài liệu", "Nội dung tiếp thu cốt lõi", "Áp dụng trong báo cáo"],
        ref_rows,
        col_widths=[550, 2000, 4422, 2100],
        aligns=["center", "left", "left", "center"],
        font_hp=19,
    )

    # =========================================================================
    # CHƯƠNG 5: TỔ CHỨC LÀM VIỆC NHÓM, KẾT LUẬN VÀ KHAI BÁO AI (PHẦN E)
    # =========================================================================
    rb.add_chapter("TỔ CHỨC LÀM VIỆC NHÓM, KẾT LUẬN VÀ KHAI BÁO CÔNG CỤ AI")

    rb.add_h2("Tóm tắt quá trình họp nhóm và phối hợp")
    rb.add_para("Nhóm 11 duy trì họp định kỳ qua 3 buổi chính thức (lưu chi tiết kèm biên bản trong tệp `bien_ban_hop.pdf` và bảng tiến độ `phan_cong.xlsx`):")
    rb.add_bullet("**Buổi 1 (22/09/2026):** Khởi động đề tài `N04`, tải dữ liệu OpenML v3, phân công chi tiết kiểm kê và 6 biểu đồ EDA.")
    rb.add_bullet("**Buổi 2 (10/10/2026):** Nghiệm thu Phần A, thống nhất kiến trúc `Pipeline` chuẩn hóa dữ liệu không rò rỉ, phân lớp 4 họ mô hình và gom cụm.")
    rb.add_bullet("**Buổi 3 (12/11/2026):** Nghiệm thu toàn bộ số liệu Phần B, đối chiếu hai câu hỏi nghiên cứu, thực hiện đánh giá chéo nội bộ và hoàn thiện báo cáo.")

    rb.add_h2("Tổng hợp bàn giao nhiệm vụ, quy trình đánh giá chéo kín và tự thuật")
    peer_rows = [
        ["1", "**Nguyễn Công Khoa**", "2001240204", "Nhóm trưởng", "Khung mã nguồn, ANOVA & Scatter 2D, 4 mô hình CV5, Câu hỏi 1", "Nộp kín riêng"],
        ["2", "**Nguyễn Minh Tâm**", "2001240423", "Thành viên", "Kiểm kê 27 cột, 3 biểu đồ EDA, Validation Curve, Câu hỏi 2, đóng gói", "Nộp kín riêng"],
        ["3", "**Tạ Nguyễn Nhật Tiến**", "2033211322", "Thành viên", "Bar Chart 7 lớp, Violin Plot, tương quan |r|>0.90, gom cụm, Phần C", "Nộp kín riêng"],
    ]
    rb.add_table(
        "Tổng hợp sản phẩm bàn giao và trạng thái phiếu đánh giá chéo kín của Nhóm 11",
        ["STT", "Họ và tên", "MSSV", "Vai trò", "Hạng mục bàn giao chính", "Đánh giá chéo"],
        peer_rows,
        col_widths=[500, 1850, 1150, 1050, 3222, 1300],
        aligns=["center", "left", "center", "center", "left", "center"],
        font_hp=18,
    )
    rb.add_para("*Lưu ý bảo mật đánh giá chéo:* Theo quy định tại đề bài Bài tập nhóm (mục Phần E), điểm đánh giá chéo và hệ số đóng góp cá nhân (`0,70–1,10`) được từng thành viên tự điền và **nộp kín riêng trực tiếp cho giảng viên**, không công khai trong báo cáo và không đóng gói vào tệp nén chung của nhóm.")

    rb.add_h3("Nguyễn Công Khoa (2001240204)")
    rb.add_para("Mình phụ trách điều phối chung, tính kiểm định ANOVA F-test, vẽ biểu đồ Scatter 2D và lập trình đánh giá 4 họ mô hình phân lớp qua Stratified 5-Fold CV cũng như phân tích mất cân bằng lớp. Khó khăn lớn nhất là đảm bảo các mô hình khoảng cách chuẩn hóa đúng trong `Pipeline` để không rò rỉ dữ liệu và xử lý độ lệch lớp `Pastry`. Qua bài tập nhóm, mình rèn luyện được kỹ năng phản biện thực nghiệm dựa trên trung bình và độ lệch chuẩn thay vì chỉ nhìn một con số Accuracy đơn lẻ.")

    rb.add_h3("Nguyễn Minh Tâm (2001240423)")
    rb.add_para("Mình đảm nhận bảng kiểm kê 27 đặc trưng, bộ biểu đồ EDA (Histogram/KDE, Boxplot, Stacked Bar), đường cong kiểm chứng Validation Curve, thí nghiệm gom cụm K-Means `k=7` đối chiếu nhãn thật và đóng gói toàn bộ mã nguồn cùng hệ thống báo cáo. Thử thách lớn nhất là đồng bộ chính xác từng con số từ CSV thực nghiệm vào báo cáo và khắc phục lỗi rò rỉ scaler ban đầu. Mình học được tầm quan trọng của tính tái lập 100% từ script Python độc lập.")

    rb.add_h3("Tạ Nguyễn Nhật Tiến (2033211322)")
    rb.add_para("Mình phụ trách phân tích phân bố 7 lớp khuyết tật, trực quan hóa Violin Plot `Orientation_Index`, tính ma trận tương quan lọc cặp `|r| > 0,90`, khảo sát Elbow/Silhouette/Davies-Bouldin `k = 2..10` và tổng hợp bốn tài liệu chuyên ngành. Khó khăn gặp phải là lý giải vì sao `K-Means` đạt Silhouette cao nhất tại `k = 2` dù dữ liệu có 7 lớp lỗi. Qua đó mình hiểu sâu hơn sự khác biệt giữa cấu trúc hình học không gian và nhãn ngữ nghĩa nghiệp vụ.")

    rb.add_h2("Khai báo sử dụng công cụ AI và Kết luận chung")
    rb.add_para(
        "**Khai báo sử dụng AI:** Nhóm có sử dụng công cụ AI (Google Gemini, Claude) để hỗ trợ gợi ý cấu trúc script vẽ biểu đồ `matplotlib`/`seaborn`, rà soát lỗi chuẩn hóa trong `Pipeline`, chuẩn hóa bố cục văn bản Word theo mẫu HUIT và kiểm tra chéo tính nhất quán của số liệu. Toàn bộ mã nguồn (`phan_A_kham_pha.py`, `phan_B_mo_hinh.py`), kết quả đo lường từ `fetch_openml('steel-plates-fault', version=3)` và phần biện luận khoa học đều do các thành viên trực tiếp chạy, kiểm chứng và chịu hoàn toàn trách nhiệm giải thích."
    )
    rb.add_para(
        "**Kết luận chung:** Thực nghiệm trên 1.941 tấm thép khẳng định các mô hình phi tuyến (`SVM RBF` với Macro F1 **0,7876 ± 0,0256** và `Random Forest` với Macro F1 **0,7843 ± 0,0132**) vượt trội so với mô hình tuyến tính (`0,7157 ± 0,0197`). Khi áp dụng `class_weight='balanced'`, khả năng nhận diện lớp hiếm `Pastry` tăng vọt từ `47,47%` lên `77,22%`. Ngược lại, gom cụm không giám sát cho `ARI = 0,1611`, chứng minh 7 loại khuyết tật chồng lấn mạnh và bắt buộc phải dùng học có giám sát để phân loại."
    )

    # =========================================================================
    # TÀI LIỆU THAM KHẢO
    # =========================================================================
    rb.add_chapter("TÀI LIỆU THAM KHẢO", numbered=False)
    for ref in [
        "[1] M. Buscema, S. Terzi, W. Tastle, \"A New Meta-Classifier\", Proceedings of NAFIPS 2010 (IEEE), Toronto, Canada, 2010, tr. 1–7, DOI: 10.1109/NAFIPS.2010.5548298.",
        "[2] F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python\", Journal of Machine Learning Research (JMLR), Vol. 12, 2011, tr. 2825–2830.",
        "[3] H. He, E. A. Garcia, \"Learning from Imbalanced Data\", IEEE Transactions on Knowledge and Data Engineering (TKDE), Vol. 21, No. 9, 2009, tr. 1263–1284.",
        "[4] Vũ Hữu Tiệp, Machine Learning cơ bản, Nhà xuất bản Thông tin và Truyền thông, Hà Nội, 2020.",
        "[5] OpenML Dataset Repository, \"steel-plates-fault (version 3)\", https://www.openml.org/d/1504.",
    ]:
        rb.add_para(ref, indent=False, space_after="80", align="left")

    rb.save(OUT_DOCX)
    print(f"Đã lưu báo cáo Word: {OUT_DOCX}")


def export_only():
    export_pdf_via_word(OUT_DOCX, [OUT_PDF, OUT_PDF_ALT])
    print(f"Đã xuất báo cáo PDF thành công: {OUT_PDF} và {OUT_PDF_ALT}")


if __name__ == "__main__":
    if "--pdf-only" in sys.argv:
        export_only()
    elif "--docx-only" in sys.argv:
        build_btn_report()
    else:
        build_btn_report()
        export_only()
