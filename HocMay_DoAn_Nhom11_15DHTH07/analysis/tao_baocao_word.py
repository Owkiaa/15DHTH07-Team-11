"""
Sinh Báo cáo Đồ án cuối môn DA-04 (Phát hiện bệnh thận mạn CKD) theo chuẩn mẫu Word HUIT,
cập nhật Mục lục, Danh mục hình ảnh, Danh mục bảng tự động và xuất ra PDF.
Nhóm 11 - Lớp 15DHTH07 - HK1 2026-2027.
"""

import re
import shutil
import sys
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import docx
from docx.shared import Inches
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from data.nap import nap_va_lam_sach_so_bo
from experiments.cau_hinh import COT_HANG_MUC, COT_MUC_TIEU, RESULTS_DIR, FIGURES_DIR

TEMPLATE_DOCX = Path(r"d:\Học Máy\HocMay_GD1_Nhom11_15DHTH07\BaoCao_GD1_HR08_ASE.docx")
DOCS_DIR = ROOT_DIR / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)
OUT_DOCX = ROOT_DIR / "BaoCao_DoAn_DA04_Nhom11.docx"
OUT_PDF = ROOT_DIR / "baocao.pdf"


def set_cell_margins(cell, top=50, bottom=50, left=70, right=70):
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
    tcPr.append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        "</w:tcBorders>"
    ))
    if tcPr.find(qn("w:vAlign")) is None:
        tcPr.append(parse_xml(f'<w:vAlign {nsdecls("w")} w:val="center"/>'))
    if fill_hex:
        shd = tcPr.find(qn("w:shd"))
        if shd is not None:
            tcPr.remove(shd)
        tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>'))


def add_rich_runs(p, text, base_size_half_pt=None, base_bold=False, base_italic=False):
    tokens = re.split(r"(\*\*.*?\*\*|\*[^*]+?\*|`[^`]+?`)", text)
    for tok in tokens:
        if not tok:
            continue
        r = p.add_run()
        rPr = r._r.get_or_add_rPr()
        if base_size_half_pt is not None:
            for tag in ["w:sz", "w:szCs"]:
                el = OxmlElement(tag)
                el.set(qn("w:val"), str(base_size_half_pt))
                rPr.append(el)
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
    """Bộ dựng báo cáo Word chuẩn mẫu Khoa CNTT - HUIT."""

    def __init__(self, template_path: Path, topic_cover: str, report_type: str, footer_topic: str):
        self.doc = docx.Document(str(template_path))
        self.body = self.doc._body._body
        self.seq_counters = {"Bảng": 0, "Hình": 0}
        self._prepare_template(topic_cover, report_type, footer_topic)

    def _prepare_template(self, topic_cover: str, report_type: str, footer_topic: str):
        for idx, txt, sz_hp in [(5, topic_cover, "28"), (6, report_type, None)]:
            p_el = self.body[idx]
            for child in list(p_el):
                if child.tag != qn("w:pPr"):
                    p_el.remove(child)
            r = OxmlElement("w:r")
            rPr = OxmlElement("w:rPr")
            rPr.append(OxmlElement("w:b"))
            rPr.append(OxmlElement("w:bCs"))
            if sz_hp:
                rPr.append(parse_xml(f'<w:sz {nsdecls("w")} w:val="{sz_hp}"/>'))
                rPr.append(parse_xml(f'<w:szCs {nsdecls("w")} w:val="{sz_hp}"/>'))
            t = OxmlElement("w:t")
            t.text = txt
            r.extend([rPr, t])
            p_el.append(r)

        sec2_footer = self.doc.sections[2].footer
        for p in sec2_footer.paragraphs:
            for r in p.runs:
                for t_el in r._r.findall(qn("w:t")):
                    if t_el.text and "Đề tài" in t_el.text:
                        t_el.text = f"Đề tài - {footer_topic}"

        children = list(self.body)
        for child in children[31:-1]:
            self.body.remove(child)

    def update_intro(self, paragraphs_text: list):
        sect1_p = None
        intro_idx = None
        for idx, ch in enumerate(list(self.body)):
            if ch.tag == qn("w:p") and "".join(ch.xpath(".//w:t/text()")).strip() == "LỜI MỞ ĐẦU":
                intro_idx = idx
            if intro_idx is not None and idx > intro_idx and ch.xpath("./w:pPr/w:sectPr"):
                sect1_p = ch
                break
        children = list(self.body)
        for ch in children[intro_idx + 1 : children.index(sect1_p)]:
            self.body.remove(ch)
        for txt in paragraphs_text:
            p_new = OxmlElement("w:p")
            p_new.append(parse_xml(f'<w:pPr {nsdecls("w")}><w:ind w:firstLine="720"/></w:pPr>'))
            sect1_p.addprevious(p_new)
            add_rich_runs(docx.text.paragraph.Paragraph(p_new, self.doc._body), txt)

    def populate_existing_table(self, body_idx: int, rows_data: list, col_widths=None, aligns=None, font_hp="20"):
        tbl_el = self.body[body_idx]
        tbl = docx.table.Table(tbl_el, self.doc._body)
        if col_widths:
            grid = tbl_el.find(qn("w:tblGrid"))
            if grid is not None:
                for gc, w in zip(grid.findall(qn("w:gridCol")), col_widths):
                    gc.set(qn("w:w"), str(w))
        while len(tbl.rows) > 1:
            tbl_el.remove(tbl.rows[-1]._tr)
        for ri, row_vals in enumerate(rows_data):
            if ri == 0:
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
                trPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
                for ci, val in enumerate(row_vals):
                    cell = row.cells[ci]
                    set_cell_borders_and_bg(cell)
                    set_cell_margins(cell, top=50, bottom=50, left=80, right=80)
                    if col_widths:
                        tcPr = cell._tc.get_or_add_tcPr()
                        tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{col_widths[ci]}" w:type="dxa"/>'))
                    p = cell.paragraphs[0]
                    p.text = ""
                    al = aligns[ci] if aligns else "left"
                    p._p.get_or_add_pPr().append(parse_xml(f'<w:spacing {nsdecls("w")} w:line="252" w:lineRule="auto"/>'))
                    p._p.get_or_add_pPr().append(parse_xml(f'<w:jc {nsdecls("w")} w:val="{al}"/>'))
                    lines = str(val).split("\n")
                    for li, line in enumerate(lines):
                        if li > 0:
                            p = cell.add_paragraph()
                            p._p.get_or_add_pPr().append(parse_xml(f'<w:spacing {nsdecls("w")} w:line="252" w:lineRule="auto"/>'))
                            p._p.get_or_add_pPr().append(parse_xml(f'<w:jc {nsdecls("w")} w:val="{al}"/>'))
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
        p._p.get_or_add_pPr().append(parse_xml(f'<w:numPr {nsdecls("w")}><w:ilvl w:val="1"/><w:numId w:val="2"/></w:numPr>'))
        p.add_run(title)
        return p

    def add_h3(self, title: str):
        p = self.doc.add_paragraph(style="Heading 3")
        p._p.get_or_add_pPr().append(parse_xml(f'<w:numPr {nsdecls("w")}><w:ilvl w:val="2"/><w:numId w:val="2"/></w:numPr>'))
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
        p._p.get_or_add_pPr().append(parse_xml(f'<w:numPr {nsdecls("w")}><w:ilvl w:val="0"/><w:numId w:val="3"/></w:numPr>'))
        add_rich_runs(p, text)
        return p

    def add_formula(self, formula_text: str):
        p = self.doc.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
        pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="60" w:after="60"/>'))
        r = p.add_run(formula_text)
        r.bold = True
        r.italic = True
        return p

    def add_code_block(self, code_lines: list):
        for i, line in enumerate(code_lines):
            p = self.doc.add_paragraph()
            pPr = p._p.get_or_add_pPr()
            pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F2F2F2"/>'))
            after_attr = ' w:after="100"' if i == len(code_lines) - 1 else ' w:after="0"'
            pPr.append(parse_xml(f'<w:spacing {nsdecls("w")}{after_attr} w:line="240" w:lineRule="auto"/>'))
            pPr.append(parse_xml(f'<w:ind {nsdecls("w")} w:left="240" w:right="240"/>'))
            pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="left"/>'))
            r = p.add_run(line if line else " ")
            rPr = r._r.get_or_add_rPr()
            rPr.append(parse_xml(
                f'<w:rFonts {nsdecls("w")} w:ascii="Consolas" w:eastAsia="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>'
            ))
            rPr.append(parse_xml(f'<w:sz {nsdecls("w")} w:val="18"/>'))
            rPr.append(parse_xml(f'<w:szCs {nsdecls("w")} w:val="18"/>'))

    def add_caption(self, seq_name: str, text: str, keep_next=False):
        self.seq_counters[seq_name] += 1
        num_val = str(self.seq_counters[seq_name])
        p = self.doc.add_paragraph(style="Caption")
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
        if keep_next:
            pPr.append(OxmlElement("w:keepNext"))
            pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="100" w:after="80"/>'))
        else:
            pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="50" w:after="100"/>'))

        def make_run(t_text, bold=True, italic=True):
            r = p.add_run(t_text)
            r.bold = bold
            r.italic = italic

        make_run(f"{seq_name} ")
        for elem_xml in [
            f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="begin"/></w:r>',
            f'<w:r {nsdecls("w")}><w:instrText>SEQ {seq_name}</w:instrText></w:r>',
            f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="separate"/></w:r>',
            f'<w:r {nsdecls("w")}><w:rPr><w:b/><w:i/><w:noProof/></w:rPr><w:t>{num_val}</w:t></w:r>',
            f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="end"/></w:r>',
        ]:
            p._p.append(parse_xml(elem_xml))
        make_run(f": {text}")
        return p

    def add_table(self, caption: str, headers: list, rows: list, col_widths: list, aligns=None, font_hp=19):
        self.add_caption("Bảng", caption, keep_next=True)
        tbl = self.doc.add_table(rows=1 + len(rows), cols=len(headers))
        tbl_el = tbl._tbl
        tblPr = tbl_el.tblPr
        for child in list(tblPr):
            tblPr.remove(child)
        tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="9072" w:type="dxa"/>'))
        tblPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
        tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
        for gc, w in zip(tbl_el.tblGrid.findall(qn("w:gridCol")), col_widths):
            gc.set(qn("w:w"), str(w))

        hdr_row = tbl.rows[0]
        hdr_trPr = hdr_row._tr.get_or_add_trPr()
        hdr_trPr.append(OxmlElement("w:tblHeader"))
        hdr_trPr.append(OxmlElement("w:cantSplit"))
        hdr_trPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
        for ci, h_txt in enumerate(headers):
            cell = hdr_row.cells[ci]
            cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{col_widths[ci]}" w:type="dxa"/>'))
            set_cell_borders_and_bg(cell, fill_hex="D9D9D9")
            set_cell_margins(cell, top=50, bottom=50, left=55, right=55)
            p = cell.paragraphs[0]
            p.text = ""
            pPr = p._p.get_or_add_pPr()
            pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:line="240" w:lineRule="auto"/>'))
            pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
            add_rich_runs(p, h_txt, base_size_half_pt=font_hp, base_bold=True)

        for ri, row_vals in enumerate(rows):
            row = tbl.rows[ri + 1]
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
            trPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
            for ci, val in enumerate(row_vals):
                cell = row.cells[ci]
                cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{col_widths[ci]}" w:type="dxa"/>'))
                set_cell_borders_and_bg(cell)
                set_cell_margins(cell, top=42, bottom=42, left=55, right=55)
                p = cell.paragraphs[0]
                p.text = ""
                al = aligns[ci] if aligns else "left"
                pPr = p._p.get_or_add_pPr()
                pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:line="240" w:lineRule="auto"/>'))
                pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="{al}"/>'))
                add_rich_runs(p, str(val), base_size_half_pt=font_hp)
        return tbl

    def add_image(self, img_path: Path, caption: str, width_in=4.7):
        p = self.doc.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        pPr.append(OxmlElement("w:keepNext"))
        pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="80" w:after="30" w:line="240" w:lineRule="auto"/>'))
        pPr.append(parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>'))
        p.add_run().add_picture(str(img_path), width=Inches(width_in))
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


def build_doan_report():
    df_raw = nap_va_lam_sach_so_bo()
    df_3n = pd.read_csv(RESULTS_DIR / "ba_nhanh_quet_k.csv")
    df_gc = pd.read_csv(RESULTS_DIR / "goc_chinh_3_nhanh.csv")
    df_var = pd.read_csv(RESULTS_DIR / "phuong_sai_tich_luy.csv")
    df_xt = pd.read_csv(RESULTS_DIR / "xoa_them_o.csv")
    df_col = pd.read_csv(RESULTS_DIR / "sai_so_theo_cot.csv")
    df_mr = pd.read_csv(RESULTS_DIR / "mo_rong_3_co_che.csv")
    df_bl = pd.read_csv(RESULTS_DIR / "so_sanh_baselines.csv")
    df_cm = pd.read_csv(RESULTS_DIR / "tong_hop_ma_tran_nham_lan.csv")
    df_cl = pd.read_csv(RESULTS_DIR / "gom_cum_va_khuyet.csv")

    rb = HUITReportBuilder(
        TEMPLATE_DOCX,
        topic_cover="Đề tài: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn (DA-04)",
        report_type="Báo cáo đồ án kết thúc học phần",
        footer_topic="DA-04",
    )

    # 1. Cập nhật Bảng phân công nhiệm vụ
    assign_rows = [
        ["STT", "MSSV / Họ và tên", "Chi tiết công việc cụ thể", "Tỷ lệ đóng góp", "Ghi chú"],
        [
            "1",
            "2001240204\nNguyễn Công Khoa\n(Nhóm trưởng)",
            "Điều phối tiến độ và thiết kế kiến trúc hệ thống.\nTự cài đặt Bộ điền khuyết (Median/KNN Z-score/Iterative/MI) & kNN bằng NumPy.\nThiết lập pipeline chống rò rỉ dữ liệu và 7 bài kiểm thử tự động.\nPhụ trách Chương 3, 4 và biên tập báo cáo.",
            "34%\n(Hoàn thành tốt)",
            "Hoàn thành",
        ],
        [
            "2",
            "2001240423\nNguyễn Minh Tâm",
            "Kiểm kê 1.012 ô khuyết và phân tích khám phá dữ liệu (EDA).\nTự cài đặt PCA qua SVD và hàm đo Góc chính (goc_chinh).\nThực hiện 50 lượt CV (5×10), 8 Baselines & mở rộng MCAR/MAR/MNAR.\nPhụ trách Backend FastAPI & Giao diện Web 6 màn hình chuẩn WCAG AA.",
            "34%\n(Hoàn thành tốt)",
            "Hoàn thành",
        ],
        [
            "3",
            "2033211322\nTạ Nguyễn Nhật Tiến",
            "Tính toán ví dụ minh họa bằng tay và gom cụm K-Means (MNAR).\nChạy kiểm định Wilcoxon ghép cặp (n=50) & phân tích sai số từng cột.\nVẽ 15 biểu đồ báo cáo và Wireframe Web App (kham_pha.py, ve_hinh.py).\nBiên soạn slide bảo vệ, biên bản họp nhóm và kiểm thử giao diện.",
            "32%\n(Hoàn thành tốt)",
            "Hoàn thành",
        ],
    ]
    rb.populate_existing_table(18, assign_rows, col_widths=[600, 2000, 4172, 1150, 1150], aligns=["center", "center", "left", "center", "center"], font_hp="20")

    # 2. Danh mục từ viết tắt
    abbr_rows = [
        ["Viết tắt", "Ý nghĩa"],
        ["ARI / AUC", "Adjusted Rand Index / Area Under ROC Curve"],
        ["CKD", "Chronic Kidney Disease: Bệnh thận mạn"],
        ["CV", "Cross-Validation: Kiểm định chéo phân tầng lặp (5-Fold × 10 = 50 lượt)"],
        ["EDA", "Exploratory Data Analysis: Khám phá và trực quan hóa dữ liệu"],
        ["k-NN / KNN", "k-Nearest Neighbors: Thuật toán k láng giềng gần nhất"],
        ["MCAR / MAR / MNAR", "Missing Completely At Random / Missing At Random / Missing Not At Random"],
        ["MI / MICE", "Multiple Imputation (M=5) / Điền khuyết hồi quy lặp"],
        ["NRMSE", "Normalized Root Mean Squared Error (chuẩn hóa theo σ từng cột)"],
        ["PCA", "Principal Component Analysis: Phân tích thành phần chính"],
        ["SVD", "Singular Value Decomposition: Phân rã giá trị kỳ dị"],
        ["WCAG AA", "Web Content Accessibility Guidelines (Tỉ lệ tương phản chữ ≥ 4,5:1)"],
    ]
    rb.populate_existing_table(24, abbr_rows, col_widths=[2100, 6972], aligns=["center", "left"], font_hp="21")

    # 3. Lời mở đầu
    rb.update_intro([
        "Trong thực hành xét nghiệm y khoa, hồ sơ bệnh án điện tử hiếm khi đầy đủ toàn bộ các chỉ số sinh hóa do khác biệt về chỉ định lâm sàng, chi phí hoặc tình trạng cấp cứu của bệnh nhân. Bộ dữ liệu bệnh thận mạn **Chronic Kidney Disease (UCI ID 336)** với 400 bệnh nhân và 24 đặc trưng chứa tới **1.012 ô khuyết (10,54%)**, đặt ra bài toán phương pháp luận cốt lõi của Chuẩn đầu ra **CLO1**: *khi dữ liệu khuyết nhiều ô, các chiến lược điền khuyết khác nhau làm xoay hệ trục thành phần chính (PCA) bao nhiêu độ, và độ xoay đó ảnh hưởng ra sao tới hiệu năng phân lớp k-Nearest Neighbors (kNN)?*",
        "Đề tài **DA-04** giải quyết trọn vẹn bài toán trên bằng cách tự cài đặt 100% từ thư viện NumPy các thuật toán lõi (`KNNClassifierTuViet`, `BoDienKhuyetLangGieng` theo khoảng cách `nan-Euclidean`, `BoDienKhuyetTrungViMot`, `PCATuViet` qua SVD và hàm đo Góc chính `goc_chinh`), tuân thủ quy trình chống rò rỉ dữ liệu, đối chứng trên dữ liệu chân lý gốc và xây dựng ứng dụng Web FastAPI 6 màn hình chạy ngoại tuyến.",
    ])

    # =========================================================================
    # CHƯƠNG 1: TỔNG QUAN BÀI TOÁN VÀ CÂU HỎI NGHIÊN CỨU
    # =========================================================================
    rb.add_chapter("TỔNG QUAN BÀI TOÁN VÀ CÂU HỎI NGHIÊN CỨU")

    rb.add_h2("Bối cảnh lâm sàng và bài toán dữ liệu khuyết trên không gian PCA")
    rb.add_para(
        "Bệnh thận mạn (Chronic Kidney Disease – CKD) là tình trạng suy giảm dần chức năng lọc cầu thận không hồi phục, thường tiến triển âm thầm ở giai đoạn đầu trước khi dẫn đến suy thận giai đoạn cuối. Sàng lọc sớm dựa trên kết quả xét nghiệm máu (Hemoglobin `hemo`, Creatinine huyết thanh `sc`, Ure máu `bu`, Hồng cầu `rc`) và xét nghiệm nước tiểu (Tỉ trọng `sg`, Albumin `al`, Hồng cầu `rbc`) giúp can thiệp điều trị kịp thời."
    )
    rb.add_para(
        "Tuy nhiên, phép phân tích thành phần chính (PCA) đòi hỏi ma trận đầu vào hoàn chỉnh không chứa giá trị `NaN`. Trên bộ dữ liệu 400 × 24 có 1.012 ô khuyết (chỉ 158/400 dòng đầy đủ cả 24 cột), mọi chiến lược xử lý khuyết (Bỏ dòng khuyết, Điền trung vị/mốt, Điền theo láng giềng KNN) đều trực tiếp làm biến đổi ma trận hiệp phương sai mẫu trước bước phân rã SVD, từ đó làm xoay hệ trục chính trong không gian 24 chiều."
    )

    rb.add_h2("Năm câu hỏi nghiên cứu trọng tâm của đề tài DA-04")
    rb.add_bullet("**Câu hỏi (a) – Độ lệch hình học:** Hai hệ trục thành phần chính thu được từ ba cách điền khuyết (*Bỏ dòng khuyết*, *Điền trung vị/mốt*, *Điền láng giềng KNN*) lệch nhau bao nhiêu độ khi đo bằng góc chính (Principal Angles)?")
    rb.add_bullet("**Câu hỏi (b) – Tính bền vững hiệu năng:** Độ lệch của các hệ trục chính đó có làm đổi kết quả phân lớp của `kNN` hay không?")
    rb.add_bullet("**Câu hỏi (c) – Vai trò của giảm chiều PCA:** Giảm chiều trước bằng `PCA` có giúp bộ phân lớp `kNN` dự đoán tốt hơn so với giữ nguyên 24 chiều gốc hay không, và tại giá trị số chiều `k` nào?")
    rb.add_bullet("**Câu hỏi (d) – Bản chất cơ chế khuyết (MNAR):** Các dòng khuyết nhiều ô (≥ 5 ô) có rơi nhiều vào một nhóm bệnh lý hay cụm cụ thể nào không?")
    rb.add_bullet("**Câu hỏi (e) – Thứ tự xử lý phương pháp luận:** Nên điền khuyết trước rồi mới giảm chiều PCA, hay chỉ giảm chiều trên các cột đầy đủ trước rồi mới điền? Cách nào đúng hơn và vì sao?")

    # =========================================================================
    # CHƯƠNG 2: KIỂM KÊ TRUNG THỰC VÀ KHÁM PHÁ DỮ LIỆU (EDA)
    # =========================================================================
    rb.add_chapter("KIỂM KÊ TRUNG THỰC VÀ KHÁM PHÁ DỮ LIỆU (EDA)")

    rb.add_h2("Nguồn gốc dữ liệu và kiểm kê chất lượng 24 đặc trưng")
    rb.add_para(
        "Bộ dữ liệu Chronic Kidney Disease (UCI ID 336, thu thập tại Bệnh viện Apollo, Ấn Độ) gồm **400 bệnh nhân**, **24 đặc trưng xét nghiệm** (11 cột số liên tục, 13 cột hạng mục/nhị phân) và cột nhãn mục tiêu `classification` gồm **250 ca mắc bệnh (`ckd`, 62,5%)** và **150 ca không bệnh (`notckd`, 37,5%)**. Tập lệnh `data/nap.py` thực hiện chuẩn hóa các chuỗi bẩn như `\\t?`, `\\tno`, `ckd\\t`, loại bỏ cột `id` (mã thứ tự) để tránh học vẹt, kiểm tra trùng lặp (0 bản ghi trùng) và kiểm kê chính xác **1.012 ô khuyết** (10,54% tổng số 9.600 ô đặc trưng)."
    )

    meanings = {
        "age": ("Tuổi bệnh nhân (năm)", "Số thực"),
        "bp": ("Huyết áp tâm trương (mmHg)", "Số thực"),
        "sg": ("Tỉ trọng nước tiểu", "Thứ tự"),
        "al": ("Mức Albumin niệu (0–5)", "Thứ tự"),
        "su": ("Mức đường niệu (0–5)", "Thứ tự"),
        "rbc": ("Hồng cầu niệu (normal/abnormal)", "Nhị phân"),
        "pc": ("Bạch cầu niệu (normal/abnormal)", "Nhị phân"),
        "pcc": ("Cụm bạch cầu (present/not)", "Nhị phân"),
        "ba": ("Vi khuẩn niệu (present/not)", "Nhị phân"),
        "bgr": ("Đường huyết ngẫu nhiên (mg/dL)", "Số thực"),
        "bu": ("Ure máu (mg/dL)", "Số thực"),
        "sc": ("Creatinine huyết thanh (mg/dL)", "Số thực"),
        "sod": ("Natri huyết (mEq/L)", "Số thực"),
        "pot": ("Kali huyết (mEq/L)", "Số thực"),
        "hemo": ("Nồng độ Hemoglobin (g/dL)", "Số thực"),
        "pcv": ("Thể tích khối hồng cầu (%)", "Số thực"),
        "wc": ("Số lượng bạch cầu (cells/mm³)", "Số thực"),
        "rc": ("Số lượng hồng cầu (triệu/mm³)", "Số thực"),
        "htn": ("Tăng huyết áp (yes/no)", "Nhị phân"),
        "dm": ("Đái tháo đường (yes/no)", "Nhị phân"),
        "cad": ("Bệnh động mạch vành (yes/no)", "Nhị phân"),
        "appet": ("Chán ăn / khẩu vị (good/poor)", "Nhị phân"),
        "pe": ("Phù ngoại biên (yes/no)", "Nhị phân"),
        "ane": ("Thiếu máu (yes/no)", "Nhị phân"),
    }
    feat_cols = [c for c in df_raw.columns if c != COT_MUC_TIEU]
    inv_rows = []
    for i, c in enumerate(feat_cols, 1):
        miss = int(df_raw[c].isna().sum())
        pct = miss / len(df_raw) * 100
        m_desc, kieu = meanings.get(c, ("", "Số/Hạng mục"))
        inv_rows.append([str(i), f"**{c}**", m_desc, kieu, str(miss), f"{pct:.1f}%"])
    inv_rows.append(["—", "**Tổng 24 đặc trưng**", "Độ phủ trung bình: 89,46%", "11 số + 13 HM", "**1.012**", "**10.54%**"])

    rb.add_table(
        "Kiểm kê trung thực số lượng và tỉ lệ ô khuyết trên 24 đặc trưng (400 bệnh nhân)",
        ["STT", "Thuộc tính", "Ý nghĩa lâm sàng", "Nhóm biến", "Ô khuyết", "Tỉ lệ khuyết"],
        inv_rows,
        col_widths=[500, 1250, 3822, 1200, 1100, 1200],
        aligns=["center", "left", "left", "center", "center", "center"],
        font_hp=17,
    )

    rb.add_h2("Bộ bảy biểu đồ khám phá dữ liệu lâm sàng (EDA)")
    rb.add_image(FIGURES_DIR / "01_ban_do_o_khuyet.png", "Bản đồ ma trận ô khuyết 400 bệnh nhân × 24 thuộc tính (tổng 1.012 ô khuyết)", width_in=4.8)
    rb.add_para("**Nhận xét Hình 1 & Hình 2:** Nếu loại bỏ toàn bộ dòng có ô khuyết, tập dữ liệu tụt từ 400 xuống chỉ còn **158 dòng hoàn chỉnh** (mất 60,5% mẫu). Ba cột thiếu nhiều nhất là `rbc` (152 ô, 38,0%), `rc` (131 ô, 32,8%) và `wc` (106 ô, 26,5%).")
    rb.add_image(FIGURES_DIR / "02_so_o_khuyet_theo_cot.png", "Số lượng và tỉ lệ ô khuyết theo từng thuộc tính (tính trên 400 bệnh nhân)", width_in=4.8)

    rb.add_image(FIGURES_DIR / "03_phan_bo_hemo_sg_theo_nhan.png", "Phân bố Hemoglobin (trái) và Tỉ trọng nước tiểu sg (phải) tách theo nhãn ckd/notckd", width_in=5.0)
    rb.add_para("**Nhận xét Hình 3:** Bệnh nhân `notckd` có nồng độ `hemo` tập trung cao trên 13 g/dL và `sg` ở mức `1,020–1,025`, trong khi nhóm `ckd` bị thiếu máu (`hemo < 12 g/dL`) và suy giảm cô đặc nước tiểu (`sg ≤ 1,015`).")

    rb.add_image(FIGURES_DIR / "04_tuong_quan_11_cot_so.png", "Ma trận tương quan Pearson của 11 thuộc tính đo lường số liên tục", width_in=4.4)
    rb.add_para("**Nhận xét Hình 4 & Hình 5:** Các chỉ số hồng cầu tương quan thuận mạnh (`hemo`–`pcv`: `r = 0,90`, `hemo`–`rc`: `r = 0,80`, `pcv`–`rc`: `r = 0,79`), trong khi bệnh nhân có tiền sử `htn`, `dm` hoặc `appet = poor` ghi nhận tỉ lệ mắc CKD vượt trên 85%.")
    rb.add_image(FIGURES_DIR / "05_ti_le_benh_theo_hang_muc.png", "Tỉ lệ mắc bệnh thận mạn theo 6 biến hạng mục y khoa tiêu biểu", width_in=4.9)

    rb.add_image(FIGURES_DIR / "06_phan_tan_hemo_vs_sc.png", "Biểu đồ phân tán giữa Hemoglobin và Serum Creatinine (thang log)", width_in=4.5)
    rb.add_para("**Nhận xét Hình 6 & Hình 7:** Cặp `hemo` và `sc` (thang log) phân tách hai nhóm gần như triệt để. Đáng chú ý ở Hình 7, trong số **96 bệnh nhân khuyết từ 5 ô trở lên**, tỉ lệ mắc `ckd` chiếm áp đảo (**90/96 = 93,8%**).")
    rb.add_image(FIGURES_DIR / "07_phan_bo_so_o_khuyet_moi_benh_nhan.png", "Phân bố số lượng ô khuyết trên mỗi bệnh nhân theo nhãn chẩn đoán", width_in=4.6)

    # =========================================================================
    # CHƯƠNG 3: CƠ SỞ TOÁN HỌC VÀ THUẬT TOÁN TỰ VIẾT BẰNG NUMPY
    # =========================================================================
    rb.add_chapter("CƠ SỞ TOÁN HỌC VÀ THUẬT TOÁN TỰ PHÁT TRIỂN (NUMPY)")

    rb.add_h2("Thuật toán phân lớp kNN vector hóa theo lô (models/knn.py)")
    rb.add_para(
        "Lớp `KNNClassifierTuViet` tự cài đặt 100% bằng NumPy, hỗ trợ hai chế độ bầu chọn (`uniform` và trọng số nghịch đảo khoảng cách `w = 1 / max(d, 10⁻¹⁰)`). Để tránh vòng lặp lồng nhau, khoảng cách Euclid giữa ma trận kiểm tra `X (M × p)` và tập huấn luyện `X_train (N × p)` được tính đồng thời qua khai triển tích vô hướng ma trận:"
    )
    rb.add_formula("D²(X, X_train) = ||u||² + ||v||² − 2 · X · X_trainᵀ")
    rb.add_code_block([
        "u2 = np.sum(X**2, axis=1, keepdims=True)",
        "v2 = np.sum(self.X_train_**2, axis=1, keepdims=True).T",
        "D2 = np.maximum(u2 + v2 - 2.0 * (X @ self.X_train_.T), 0.0)",
    ])

    rb.add_h2("Bộ điền khuyết Z-score KNN, Điền lặp và Điền đa lần (data/dien_khuyet.py)")
    rb.add_para(
        "`BoDienKhuyetLangGieng` tách biệt chặt chẽ `fit(X_train)` và `transform(X)`. Do biến bạch cầu (`wc`) có miền giá trị 2.200–26.400 lớn hơn gấp nghìn lần tỉ trọng nước tiểu (`sg` ≈ 1,02), tùy chọn `chuan_hoa=True` chuẩn hóa Z-score từ `X_train` trước khi tính khoảng cách `nan-Euclidean`, tránh sai số thang đo và vẫn trả về đúng đơn vị lâm sàng:"
    )
    rb.add_formula("d_nan(u, v) = √[ (p / p_chung) · ∑ (ũⱼ − ṽⱼ)² ]   với ũⱼ = (uⱼ − μ_train,j) / σ_train,j")
    rb.add_para("Với cột số, giá trị điền là trung bình `k` láng giềng có mặt thuộc tính đó; với cột hạng mục (`cot_hang_muc_indices`), sử dụng bầu đa số (mode). Ngoài ra, nhóm tự cài đặt `BoDienKhuyetLap` (hồi quy Ridge dạng đóng `w = (XᵀX + αI)⁻¹Xᵀy` cho biến số và hồi quy Logistic L2 cho biến nhị phân) cùng `BoDienKhuyetDaLan` (`M = 5` lần tạo mẫu ngẫu nhiên kết hợp công thức gộp Rubin tính phương sai trong và giữa các lần điền) cho phần mở rộng chiều sâu.")

    rb.add_h2("Giảm chiều PCA qua SVD và Phép đo Góc chính (models/giam_chieu.py)")
    rb.add_para(
        "`PCATuViet` trừ vector trung bình `μ` của tập huấn luyện rồi phân rã giá trị kỳ dị trực tiếp `X_c = U · Σ · Vᵀ`. `k` hàng đầu của `Vᵀ` chính là `k` véc-tơ trục chính trực chuẩn với phương sai giải thích `λᵢ = σᵢ² / (N − 1)`."
    )
    rb.add_para(
        "Để đo độ xoay giữa hai không gian con `k` chiều tạo bởi hai ma trận cơ sở trực chuẩn `V₁, V₂ ∈ R^(k × p)` (thu được từ hai nhánh điền khuyết), nhóm sử dụng định lý đại số tuyến tính về Góc chính (Golub & Van Loan, 2013): các giá trị kỳ dị `sᵢ` của ma trận tương giao `V₁ · V₂ᵀ` chính là cosin của `k` góc chính `θ₁ ≤ ... ≤ θₖ`:"
    )
    rb.add_formula("s = svd(V₁ · V₂ᵀ),   θ_max = max( arccos( clip(s, −1, 1) ) ) · 180° / π")

    rb.add_h2("Ví dụ minh họa tính toán bằng tay (Ma trận mẫu 5 × 3)")
    rb.add_para("Xét 5 bệnh nhân giả lập với 3 chỉ số `[age, bp, hemo]` gồm 2 ô khuyết: BN1 `[40, 80, 15]`, BN2 `[60, 70, 13]`, BN3 `[50, 90, 14]`, BN4 `[?, 80, 11]`, BN5 `[45, ?, 12]`. Ta tính vector trung bình `μ` và ma trận hiệp phương sai mẫu `3 × 3` (`S = (1/(N−1))·X_cᵀX_c`, trùng khớp `np.cov(..., ddof=1)` và `PCATuViet`) cho cả ba cách xử lý:")
    rb.add_bullet("**Cách 1 (Bỏ dòng khuyết, `N = 3`):** Chỉ giữ BN1..BN3; vector trung bình `μ₁ = [50,0; 80,0; 14,0]`.")
    rb.add_bullet("**Cách 2 (Điền trung vị, `N = 5`):** `median(age) = 47,5` (điền cho BN4), `median(bp) = 80,0` (điền cho BN5); vector trung bình `μ₂ = [48,5; 80,0; 13,0]`.")
    rb.add_bullet("**Cách 3 (Điền KNN `k = 2` bằng `nan-Euclidean`, `N = 5`):** Với BN4 `[?, 80, 11]`, khoảng cách tới BN5 (`hemo` chung) là `√[(3/1)·(11−12)²] = √3 ≈ 1,73`, tới BN1 (`bp, hemo` chung) là `√[(3/2)·(0² + (−4)²)] = √24 ≈ 4,90`, tới BN2 là `√156 ≈ 12,49` và BN3 là `√163,5 ≈ 12,79` → chọn 2 láng giềng BN5 & BN1 cho `age_BN4 = (45 + 40)/2 = 42,5`. Tương tự với BN5 `[45, ?, 12]`, hai láng giềng gần nhất là BN4 (`√3 ≈ 1,73`, `bp = 80`) và BN3 (`√[(3/2)·((−5)² + (−2)²)] = √43,5 ≈ 6,60`, `bp = 90`) → `bp_BN5 = (80 + 90)/2 = 85,0`. Vector trung bình `μ₃ = [47,5; 81,0; 13,0]` (khớp tuyệt đối `KNNImputer(n_neighbors=2)`).")
    rb.add_table(
        "Đối chiếu vector trung bình và ma trận hiệp phương sai mẫu 3 × 3 giữa 3 phương pháp trên mẫu 5 × 3",
        ["Phương pháp", "Vector trung bình μ", "Hàng age (Var, Cov_bp, Cov_hemo)", "Hàng bp (Cov_age, Var, Cov_hemo)", "Hàng hemo (Cov_age, Cov_bp, Var)"],
        [
            ["**1. Bỏ dòng (`N=3`)**", "`[50,0; 80,0; 14,0]`", "`[100,0; −50,0; −10,0]`", "`[−50,0; 100,0; 5,0]`", "`[−10,0; 5,0; 1,0]`"],
            ["**2. Trung vị (`N=5`)**", "`[48,5; 80,0; 13,0]`", "`[55,0; −25,0; −2,5]`", "`[−25,0; 50,0; 2,5]`", "`[−2,5; 2,5; 2,5]`"],
            ["**3. KNN `k=2` (`N=5`)**", "`[47,5; 81,0; 13,0]`", "`[62,5; −28,13; 0,0]`", "`[−28,13; 55,0; 1,25]`", "`[0,0; 1,25; 2,5]`"],
        ],
        col_widths=[1650, 1650, 1924, 1924, 1924],
        aligns=["left", "center", "center", "center", "center"],
        font_hp=16,
    )
    rb.add_para("**Điểm khác biệt cốt lõi giữa ba ma trận hiệp phương sai:** (1) Trên đường chéo chính, điền hằng số trung vị làm phương sai `Var(age)` và `Var(bp)` bị co hẹp mạnh nhất (`100,0 → 55,0` và `100,0 → 50,0`), trong khi KNN bảo toàn tốt hơn (`62,5` và `55,0`); ngược lại bỏ dòng làm `Var(hemo)` sụt còn `1,0` do loại mất 2 ca thiếu máu BN4–BN5 (`2,5` ở Cách 2–3). (2) Trên các phần tử ngoài đường chéo, hiệp phương sai `Cov(age, hemo)` thay đổi từ `−10,0` (Bỏ dòng) sang `−2,5` (Trung vị) và về `0,0` (KNN), còn `Cov(bp, hemo)` đổi từ `5,0 → 2,5 → 1,25`. Vì PCA lấy các véc-tơ riêng của chính ma trận hiệp phương sai (tương đương SVD trên ma trận đã quy tâm), sự sai khác này trực tiếp làm xoay hệ trục chính giữa ba nhánh.")

    rb.add_h2("Kết quả kiểm thử tự động 7 bài test đối chiếu với Scikit-Learn")
    rb.add_para("Nhóm chạy tập lệnh kiểm thử `tests/test_thuat_toan.py` (kết quả **7/7 test PASSED**). Bảng 3 tóm tắt kết quả xác thực toán học.")
    rb.add_table(
        "Tổng hợp 7 bài kiểm thử đơn vị trong tests/test_thuat_toan.py",
        ["Bài test", "Nội dung kiểm chứng", "Ngưỡng sai số / Tiêu chí", "Kết quả"],
        [
            ["`test_knn_khop_sklearn`", "So khớp `KNNClassifierTuViet` (`uniform` & `distance`) với `KNeighborsClassifier`", "Trùng nhãn 100%, lệch xác suất `< 10⁻⁷`", "**PASSED**"],
            ["`test_knn_imputer_khop_sklearn`", "So khớp `BoDienKhuyetLangGieng` (`chuan_hoa=False`) với `KNNImputer`", "Sai lệch tối đa `0,00e+00 < 10⁻⁶`", "**PASSED**"],
            ["`test_pca_khop_sklearn`", "So khớp `PCATuViet` (phương sai & tọa độ chiếu trị tuyệt đối) với `PCA`", "Tỉ lệ PS `< 10⁻⁸`, tọa độ `< 10⁻⁷`", "**PASSED**"],
            ["`test_goc_chinh_chuan`", "Kiểm tra `goc_chinh`: trùng nhau (`0°`), trực giao (`90°`), QR ngẫu nhiên `[0°, 90°]`", "Sai lệch `< 10⁻⁵` độ", "**PASSED**"],
            ["`test_khong_ro_ri_du_lieu`", "Chứng minh `transform(X_test)` không làm thay đổi thống kê đã `fit` từ `X_train`", "Trùng vector trung vị gốc 100%", "**PASSED**"],
            ["`test_knn_imputer_chuan_hoa`", "Chứng minh `chuan_hoa=True` chống chi phối của biến `wc` và khớp pipeline chuẩn hóa", "Sai lệch `2,32e-16 < 10⁻⁶`", "**PASSED**"],
            ["`test_dien_khuyet_lap_va_da_lan`", "Kiểm chứng `BoDienKhuyetLap` (RMSE = 0,1461) & `BoDienKhuyetDaLan` + Rubin (`bet_std > 0`)", "RMSE thấp & tái lập theo seed", "**PASSED**"],
        ],
        col_widths=[2550, 3522, 1950, 1050],
        aligns=["left", "left", "center", "center"],
        font_hp=17,
    )

    # =========================================================================
    # CHƯƠNG 4: THIẾT KẾ THỰC NGHIỆM VÀ QUY TRÌNH CHỐNG RÒ RỈ
    # =========================================================================
    rb.add_chapter("THIẾT KẾ THỰC NGHIỆM VÀ QUY TRÌNH CHỐNG RÒ RỈ DỮ LIỆU")

    rb.add_h2("Quy ước vàng chia trước – biến đổi sau trên 50 lượt CV")
    rb.add_para(
        "Để triệt tiêu rò rỉ dữ liệu và đảm bảo lực thống kê, tập 400 × 24 được chia bằng `RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=20262027)` tạo ra **50 lượt đánh giá độc lập**. Trong từng lượt, bộ điền khuyết (`imputer.fit`), `StandardScaler.fit` và `PCATuViet.fit` chỉ học tham số trên `X_train`, rồi gọi `.transform()` lên `X_test`."
    )

    rb.add_h2("Ba nhánh xử lý khuyết, 8 cấu hình Baseline và Mở rộng chiều sâu")
    rb.add_bullet("**Nhánh 1 (`drop`):** Loại bỏ toàn bộ dòng có `NaN` trong từng tập train/test (còn 158/400 ca).")
    rb.add_bullet("**Nhánh 2 (`median`):** Điền trung vị cho 11 cột số và mode cho 13 cột hạng mục.")
    rb.add_bullet("**Nhánh 3 (`knn`):** Điền khuyết bằng `BoDienKhuyetLangGieng(k=5, chuan_hoa=True)` (Z-score), chuẩn hóa `StandardScaler` và chiếu `PCATuViet(n_components=k)` với 11 mốc `k ∈ {2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 24}`.")
    rb.add_bullet("**Tám mô hình Baseline & Cô lập Hemoglobin:** Gồm Majority (`luôn ckd`), `kNN` Median 24D, `sklearn.impute.KNNImputer + KNeighborsClassifier` 24D, `kNN` tự viết điền KNN Z-score 24D, `kNN` tự viết + `PCA(k=5)`, `DecisionTreeClassifier` (Gini), mô hình *bỏ `hemo`* (23 cột) và *chỉ dùng `hemo`* (1 cột). Kèm kiểm định Wilcoxon ghép cặp (`n = 50`).")
    rb.add_bullet("**Hướng chiều sâu:** So sánh 4 bộ điền khuyết (`Median`, `KNN Z-score`, `Iterative Ridge/Logistic`, `Multiple Imputation M=5 + Rubin`) dưới cả 3 cơ chế khuyết **MCAR, MAR và MNAR** (tỉ lệ xóa 5%–20%), đo bằng **Normalized RMSE (σ)** và góc lệch PCA.")

    # =========================================================================
    # CHƯƠNG 5: KẾT QUẢ THỰC NGHIỆM VÀ TRẢ LỜI CÁC CÂU HỎI NGHIÊN CỨU
    # =========================================================================
    rb.add_chapter("KẾT QUẢ THỰC NGHIỆM VÀ TRẢ LỜI CÂU HỎI NGHIÊN CỨU")

    rb.add_h2("Hiệu năng 3 nhánh theo số chiều k (PCA) và phương sai tích lũy")
    pivot_rows = []
    k_list = sorted(df_3n["k_pca"].unique())
    for k in k_list:
        sub = df_3n[df_3n["k_pca"] == k].set_index("nhanh")
        pivot_rows.append([
            f"k = {k}" if k < 24 else "k = 24 (Gốc)",
            f"{sub.loc['drop', 'f1_mean']:.4f} ± {sub.loc['drop', 'f1_std']:.4f}",
            f"{sub.loc['median', 'f1_mean']:.4f} ± {sub.loc['median', 'f1_std']:.4f}",
            f"{sub.loc['knn', 'f1_mean']:.4f} ± {sub.loc['knn', 'f1_std']:.4f}",
            f"{sub.loc['knn', 'accuracy_mean']*100:.2f}% ± {sub.loc['knn', 'accuracy_std']*100:.2f}%",
        ])
    rb.add_table(
        "Hiệu năng phân lớp kNN (k=5) của 3 nhánh xử lý khuyết qua Stratified 5-Fold CV theo số chiều k",
        ["Số chiều PCA", "Nhánh Drop (F1)", "Nhánh Median (F1)", "Nhánh KNN (F1)", "Nhánh KNN (Accuracy)"],
        pivot_rows,
        col_widths=[1400, 1900, 1900, 1900, 1972],
        aligns=["center", "center", "center", "center", "center"],
        font_hp=18,
    )

    rb.add_image(FIGURES_DIR / "08_do_chinh_xac_f1_theo_k_3_nhanh.png", "Đường cong hiệu năng F1 (trái) và Accuracy (phải) trên 50 lượt CV của 3 nhánh theo số chiều k", width_in=4.9)
    rb.add_image(FIGURES_DIR / "14_phuong_sai_tich_luy_scree.png", "Biểu đồ phương sai giải thích và phương sai tích lũy Scree Plot (10 thành phần đầu)", width_in=4.4)

    sub_k5 = df_3n[df_3n["k_pca"] == 5].set_index("nhanh")
    sub_k24 = df_3n[df_3n["k_pca"] == 24].set_index("nhanh")
    cum5 = float(df_var.iloc[4]["phuong_sai_tich_luy"]) * 100.0
    rb.add_para(
        f"**Nhận xét (n = 50 lượt):** Ở `k = 5` (tích lũy **{cum5:.2f}%** phương sai với `PC1 = {df_var.iloc[0]['phuong_sai_giai_thich']*100:.2f}%`), nhánh `KNN + PCA(5)` đạt **F1 = {sub_k5.loc['knn', 'f1_mean']:.4f} ± {sub_k5.loc['knn', 'f1_std']:.4f}** (`Accuracy {sub_k5.loc['knn', 'accuracy_mean']*100:.2f}%`), vượt rõ mức 24 chiều gốc (**F1 = {sub_k24.loc['knn', 'f1_mean']:.4f} ± {sub_k24.loc['knn', 'f1_std']:.4f}**, `Accuracy {sub_k24.loc['knn', 'accuracy_mean']*100:.2f}%`). Ở nhánh `drop`, từ `k = 8` trở lên F1 giảm sâu xuống `0,9522` và `0,9187` do thiếu mẫu (chỉ 158 ca) khiến phân lớp trong không gian nhiều chiều bị thưa dần."
    )

    rb.add_h2("Đo góc chính giữa ba hệ trục PCA")
    gc_rows = [
        [f"k = {int(r['k'])}", f"{r['goc_drop_median']:.2f}°", f"{r['goc_drop_knn']:.2f}°", f"{r['goc_median_knn']:.2f}°"]
        for _, r in df_gc.iterrows()
    ]
    rb.add_table(
        "Góc chính lớn nhất (độ) giữa 3 hệ trục PCA theo số chiều k = 1..10",
        ["Số chiều k", "Drop vs Median", "Drop vs KNN", "Median vs KNN"],
        gc_rows,
        col_widths=[1800, 2424, 2424, 2424],
        aligns=["center", "center", "center", "center"],
        font_hp=18,
    )

    rb.add_image(FIGURES_DIR / "09_goc_chinh_theo_k.png", "Sự gia tăng góc chính lớn nhất giữa 3 hệ trục PCA theo số chiều k", width_in=4.4)
    rb.add_image(FIGURES_DIR / "12_pca_3_he_truc_chong_nhau.png", "Đối chiếu 3 hệ trục PCA chồng nhau và phân tách lớp trên mặt phẳng 2D", width_in=4.9)

    rb.add_h2("Thí nghiệm đối chứng chân lý gốc (Xóa thêm 5%–20% × 10 lặp, Normalized RMSE)")
    top_nrmse = df_col.sort_values("nrmse_xoa_20pct", ascending=False).head(3)
    top_ang = df_col.sort_values("goc_lech_truc_khi_xoa_rieng_20pct", ascending=False).head(3)
    rb.add_para(
        "Nhóm lấy 158 bệnh nhân hoàn chỉnh làm chân lý gốc, lặp **10 lần** xóa ngẫu nhiên `5%`, `10%`, `15%`, `20%` ô rồi điền bằng `BoDienKhuyetLangGieng(k=5, chuan_hoa=True)` và đo **Normalized RMSE (σ)** (chuẩn hóa theo độ lệch chuẩn từng cột để cộng hợp công bằng giữa `wc` và `pot`) cùng góc lệch PCA `k=5`. Khi phân tích từng cột ở mức xóa `20%` (`sai_so_theo_cot.csv`), các cột có sai số NRMSE cao nhất là "
        + ", ".join(f"`{r['thuoc_tinh']}` ({r['nrmse_xoa_20pct']:.2f} σ)" for _, r in top_nrmse.iterrows())
        + ", trong khi các cột làm xoay trục PCA mạnh nhất là "
        + ", ".join(f"`{r['thuoc_tinh']}` ({r['goc_lech_truc_khi_xoa_rieng_20pct']:.2f}°)" for _, r in top_ang.iterrows())
        + "."
    )

    xt_rows = []
    for _, r in df_xt.iterrows():
        std_g = "0.00°" if pd.isna(r["goc_lech_std"]) else f"{r['goc_lech_std']:.2f}°"
        rmse_s = f"{r['rmse_cot_so']:.4f}" + ("" if pd.isna(r["rmse_std"]) else f" ± {r['rmse_std']:.4f}")
        hm_s = f"{r['ti_le_sai_hang_muc_pct']:.2f}%" + ("" if pd.isna(r["sai_hm_std"]) else f" ± {r['sai_hm_std']:.2f}%")
        xt_rows.append([
            f"{int(round(r['ti_le_xoa']*100))}%",
            f"{r['goc_lech_truc_chinh_do']:.2f}° ± {std_g}",
            rmse_s,
            hm_s,
        ])
    rb.add_table(
        "Kết quả thí nghiệm đối chứng chân lý gốc khi xóa ngẫu nhiên 5%–20% ô (PCA k=5, lặp 10 lần)",
        ["Tỉ lệ xóa", "Góc lệch trục chính (độ)", "Normalized RMSE (đơn vị σ)", "Tỉ lệ sai hạng mục (%)"],
        xt_rows,
        col_widths=[1400, 2600, 2572, 2500],
        aligns=["center", "center", "center", "center"],
        font_hp=18,
    )
    rb.add_image(FIGURES_DIR / "10_goc_lech_khi_xoa_them_o.png", "Góc lệch hệ trục PCA và Normalized RMSE theo tỉ lệ ô xóa thêm", width_in=4.5)

    rb.add_h2("So sánh 8 cấu hình Baseline, Ma trận nhầm lẫn và Kiểm định Wilcoxon (n = 50)")
    bl_rows = []
    for _, r in df_bl.iterrows():
        bl_rows.append([
            r["mo_hinh"],
            f"{r['accuracy_mean']*100:.2f}% ± {r['accuracy_std']*100:.2f}%",
            f"{r['f1_mean']:.4f} ± {r['f1_std']:.4f}",
            f"{r['recall_mean']:.4f}",
            f"{r['precision_mean']:.4f}",
            f"{r['p_value_wilcoxon']:.2e}",
        ])
    rb.add_table(
        "So sánh hiệu năng 8 mô hình đối chiếu, cô lập Hemoglobin và kiểm định Wilcoxon (n = 50 lượt)",
        ["Cấu hình mô hình", "Accuracy", "F1-Score", "Recall", "Precision", "p-value (vs 24D)"],
        bl_rows,
        col_widths=[2772, 1450, 1450, 1050, 1050, 1300],
        aligns=["left", "center", "center", "center", "center", "center"],
        font_hp=17,
    )
    rb.add_image(FIGURES_DIR / "11_so_sanh_baselines_bar.png", "Biểu đồ cột so sánh 8 Baseline và đối chứng cô lập Hemoglobin (50 lượt CV)", width_in=4.7)

    cm_pca = df_cm[df_cm["mo_hinh"].str.contains("PCA", na=False)].iloc[0]
    cm_raw = df_cm[df_cm["mo_hinh"].str.contains("Điền KNN, 24", na=False)].iloc[0]
    rb.add_para(
        f"**Nhận xét Bảng 7 & Hình 13:** Nhờ `n = 50` lượt CV, kiểm định Wilcoxon ghép cặp đạt đầy đủ lực thống kê: `kNN tự viết + PCA(k=5)` (**F1 = 0,9834 ± 0,0127**, Acc **97,97%**) vượt `kNN tự viết 24D` (`F1 = 0,9662`) với **`p = 3,54 × 10⁻⁷ < 0,001`** và vượt `Sklearn KNNImputer + KNeighbors` (`F1 = 0,9688`). Trên tổng 4.000 lượt đánh giá out-of-fold (10 lần lặp × 400 mẫu), `kNN + PCA(5)` giữ **0 ca dương tính giả (`FP = {int(cm_pca['fp_tong_50_lan'])}`)** và giảm phân nửa số ca bỏ sót bệnh từ `FN = {int(cm_raw['fn_tong_50_lan'])}` (`{cm_raw['fn_tb_10_repeats']:.1f}` ca/lần lặp) xuống chỉ còn `FN = {int(cm_pca['fn_tong_50_lan'])}` (`{cm_pca['fn_tb_10_repeats']:.1f}` ca/lần lặp). Thử nghiệm cô lập Hemoglobin cũng khẳng định `hemo` là đặc trưng mạnh nhất (`F1 = 0,9042` khi đứng một mình)."
    )

    rb.add_h2("Gom cụm K-Means và phân tích bệnh nhân khuyết ≥ 5 ô (MNAR)")
    n_tot = len(df_cl)
    kh_df = df_cl[df_cl["khuyet_nhieu"]]
    n_kh = len(kh_df)
    n_kh_ckd = int((kh_df["nhan_that"] == 1).sum())
    n_kh_not = int((kh_df["nhan_that"] == 0).sum())
    n_kh_c1 = int((kh_df["nhan_cum_kmeans"] == 1).sum())
    n_kh_c0 = int((kh_df["nhan_cum_kmeans"] == 0).sum())
    n_low = n_tot - n_kh

    rb.add_table(
        "Phân bố 96 bệnh nhân khuyết ≥ 5 ô theo nhãn thật và 2 cụm K-Means (ARI = 0,4208, Silhouette = 0,5501)",
        ["Nhóm bệnh nhân", "Tổng số", "Nhãn CKD", "Nhãn notCKD", "Cụm 1 (100% CKD nặng)", "Cụm 0 (notCKD + CKD nhẹ)"],
        [
            ["Toàn bộ tập dữ liệu", str(n_tot), "250 (62.5%)", "150 (37.5%)", f"{int((df_cl['nhan_cum_kmeans']==1).sum())}", f"{int((df_cl['nhan_cum_kmeans']==0).sum())}"],
            ["Nhóm khuyết ≥ 5 ô", f"**{n_kh}**", f"**{n_kh_ckd} ({n_kh_ckd/n_kh*100:.1f}%)**", f"{n_kh_not} ({n_kh_not/n_kh*100:.1f}%)", f"**{n_kh_c1} ({n_kh_c1/n_kh*100:.1f}%)**", f"{n_kh_c0} ({n_kh_c0/n_kh*100:.1f}%)"],
            ["Nhóm ít khuyết (< 5 ô)", str(n_low), f"{250 - n_kh_ckd} ({(250 - n_kh_ckd)/n_low*100:.1f}%)", f"{150 - n_kh_not} ({(150 - n_kh_not)/n_low*100:.1f}%)", f"{int((df_cl[~df_cl['khuyet_nhieu']]['nhan_cum_kmeans']==1).sum())}", f"{int((df_cl[~df_cl['khuyet_nhieu']]['nhan_cum_kmeans']==0).sum())}"],
        ],
        col_widths=[2100, 950, 1400, 1350, 1650, 1622],
        aligns=["left", "center", "center", "center", "center", "center"],
        font_hp=18,
    )
    rb.add_image(FIGURES_DIR / "13_pca_benh_nhan_khuyet_nhieu.png", "Vị trí các bệnh nhân khuyết nhiều (≥ 5 ô) trên mặt phẳng PCA 2D", width_in=4.5)

    rb.add_h2("Hướng mở rộng chiều sâu: So sánh 3 cơ chế MCAR / MAR / MNAR & Điền khuyết Đa lần (M=5)")
    mr20 = df_mr[np.isclose(df_mr["ti_le_xoa"], 0.20)]
    mr_rows = []
    for co_che in ["MCAR", "MAR", "MNAR"]:
        sub_m = mr20[mr20["co_che"] == co_che].set_index("phuong_phap")
        mr_rows.append([
            f"**{co_che}** (20%)",
            f"{sub_m.loc['median', 'nrmse_mean']:.3f} σ / {sub_m.loc['median', 'goc_lech_mean']:.1f}°",
            f"{sub_m.loc['knn', 'nrmse_mean']:.3f} σ / {sub_m.loc['knn', 'goc_lech_mean']:.1f}°",
            f"{sub_m.loc['iterative', 'nrmse_mean']:.3f} σ / {sub_m.loc['iterative', 'goc_lech_mean']:.1f}°",
            f"{sub_m.loc['multiple_mi5', 'nrmse_mean']:.3f} σ / {sub_m.loc['multiple_mi5', 'goc_lech_mean']:.1f}° (±{sub_m.loc['multiple_mi5', 'rubin_between_std_goc']:.1f}°)",
        ])
    rb.add_table(
        "Đối chiếu 4 phương pháp điền khuyết qua 3 cơ chế khuyết MCAR / MAR / MNAR tại mức xóa 20%",
        ["Cơ chế khuyết", "Median / Mốt", "KNN Z-score", "Điền lặp (Ridge/Log)", "Đa lần MI (M=5 ± bet_std)"],
        mr_rows,
        col_widths=[1450, 1750, 1750, 1950, 2172],
        aligns=["center", "center", "center", "center", "center"],
        font_hp=17,
    )
    rb.add_image(FIGURES_DIR / "15_mo_rong_3_co_che_va_da_lan.png", "Ảnh hưởng của 3 cơ chế khuyết (MCAR/MAR/MNAR) tới NRMSE và phương sai giữa các lần điền Rubin", width_in=4.7)

    gc_k1 = df_gc[df_gc["k"] == 1].iloc[0]
    gc_k5 = df_gc[df_gc["k"] == 5].iloc[0]
    rb.add_h2("Tổng hợp trả lời 5 câu hỏi nghiên cứu (a)–(e)")
    rb.add_bullet(f"**(a) Độ lệch hình học giữa 3 hệ trục PCA:** Tại `k = 1`, ba hệ trục gần như trùng hướng (`Median vs KNN` **{gc_k1['goc_median_knn']:.2f}°**, `Drop vs Median` **{gc_k1['goc_drop_median']:.2f}°**, `Drop vs KNN` **{gc_k1['goc_drop_knn']:.2f}°**). Tại `k = 5`, góc chính tăng mạnh: `Drop vs KNN` lệch **{gc_k5['goc_drop_knn']:.2f}°**, `Drop vs Median` **{gc_k5['goc_drop_median']:.2f}°** và `Median vs KNN` **{gc_k5['goc_median_knn']:.2f}°**.")
    rb.add_bullet(f"**(b) Độ lệch trục có làm đổi kết quả kNN không?** Dù hệ trục xoay `31,5°–72,0°` ở `k = 5`, hiệu năng `kNN` giữa `Median` (**F1 = {sub_k5.loc['median', 'f1_mean']:.4f} ± {sub_k5.loc['median', 'f1_std']:.4f}**) và `KNN Z-score` (**F1 = {sub_k5.loc['knn', 'f1_mean']:.4f} ± {sub_k5.loc['knn', 'f1_std']:.4f}**) rất ổn định vì `PC1` giữ hướng ổn định (`< 8,2°`).")
    rb.add_bullet(f"**(c) PCA trước kNN có giúp tốt hơn 24 chiều gốc không?** Có: `kNN + PCA(k=3..5)` đạt **F1 = 0,9834–0,9867** (KNN) và **0,9912–0,9929** (Median), vượt mức **0,9662** của 24 chiều gốc (`p = 3,54 × 10⁻⁷`), cắt giảm phân nửa số ca bỏ sót (`FN`).")
    rb.add_bullet(f"**(d) Nhóm khuyết ≥ 5 ô tập trung ở đâu?** Có tới **{n_kh_ckd}/{n_kh} ({n_kh_ckd/n_kh*100:.1f}%)** bệnh nhân khuyết nhiều thuộc nhóm `ckd` và **{n_kh_c1}/{n_kh} ({n_kh_c1/n_kh*100:.1f}%)** rơi vào Cụm 1 (100% CKD nặng), xác nhận cơ chế **MNAR** (NRMSE tăng lên `1,54–1,90 σ`).")
    rb.add_bullet("**(e) Điền khuyết trước rồi giảm chiều PCA, hay giảm chiều trên cột đầy đủ trước?** Bắt buộc **điền khuyết trên `X_train` trước rồi chuẩn hóa và PCA**: trong `400 × 24` không có cột đặc trưng nào đủ 100%, nếu loại cột khuyết thì không còn đặc trưng nào; lọc ngưỡng `< 5%` cũng mất sạch `hemo`, `sg`, `al`.")

    # =========================================================================
    # CHƯƠNG 6: ỨNG DỤNG WEB MINH HỌA 6 MÀN HÌNH (OFFLINE-FIRST)
    # =========================================================================
    rb.add_chapter("THIẾT KẾ VÀ KIẾN TRÚC ỨNG DỤNG WEB MINH HỌA (6 MÀN HÌNH)")

    rb.add_h2("Kiến trúc FastAPI Offline-First, Cache Tĩnh và Chuẩn Tương phản WCAG AA")
    rb.add_para(
        "Ứng dụng minh họa tại thư mục `app/` áp dụng kiến trúc Client–Server gọn nhẹ chạy 100% ngoại tuyến: **Backend FastAPI** nạp sẵn các mô hình đã serialize bởi `app/huan_luyen_luu_tru.py` (`imputer.npz`, `scaler.npz`, `pca.npz`, `knn_raw.npz`, `knn_pca.npz`, `knn_sklearn.pkl`) cùng bộ cache JSON (`pca_cache.json`, `dac_thu_cache.json`) nhằm đảm bảo **không thực hiện bước `fit()` nào trong các HTTP GET handler** (thời gian phản hồi `/api/pca` chỉ `23 ms`, `/api/dac_thu` chỉ `15,5 ms`). **Frontend SPA** dùng HTML5/CSS/JS thuần, `chart.min.js` cục bộ, tuân thủ kiểm tra **WCAG AA ≥ 4,5:1** (`--text-primary`: `15,94:1`, `--text-secondary`: `11,23:1`, `--text-muted`: `6,50:1`, nút chính `6,70:1`, nút Dừng `6,29:1`) và hiển thị thông báo trạng thái trực tiếp qua `#global-status-banner` (không dùng `alert()`)."
    )
    rb.add_image(FIGURES_DIR / "00_wireframe_6_man_hinh.png", "Wireframe kiến trúc tổng thể 6 màn hình ứng dụng Web DA-04", width_in=4.9)

    rb.add_table(
        "Ánh xạ 6 màn hình ứng dụng Web với đặc tả tài liệu 07b và API thực tế",
        ["Màn hình", "Chức năng chính", "API phục vụ", "Thành phần trực quan & UX"],
        [
            ["1. Tổng quan Dữ liệu", "4 thẻ KPI, sơ đồ pipeline 5 bước, mô tả 24 cột, 5 BN mẫu", "`/api/thong_ke`, `/api/mau`", "Biểu đồ phân bố lớp & khuyết, nút *Sử dụng mẫu này*"],
            ["2. Chẩn đoán Lâm sàng", "Nhập đủ **24 chỉ số** (hỗ trợ để trống `?`), đối chiếu **4 mô hình**", "`POST /api/du_doan`", "Nội suy `BoDienKhuyetLangGieng(Z-score)`, cảnh báo lâm sàng"],
            ["3. Huấn luyện & CV", "Chọn `K_nn`, trọng số, `k_pca`, nhánh điền (`knn/med/iter/drop`)", "`POST /api/train`, `/train/stop`, `/status`", "Nút **Dừng huấn luyện**, Confusion Matrix 2×2 & bảng P/R/F1 từng lớp"],
            ["4. Giảm chiều PCA", "Thanh trượt `k = 1..24`, Scree 24 PC, Scatter 2D (`▲ CKD` / `● Not CKD`), góc chính", "`/api/pca?k=...`, `/api/goc_chinh`", "Vạch đứt nét tại `k`, ký hiệu chống mù màu đỏ–lục, không fit trên GET"],
            ["5. So sánh & Xuất CSV", "Biểu đồ F1 kèm dải `± std`, bar 8 Baseline & xuất CSV an toàn", "`/api/results`, `/api/download_csv`", "Sắp xếp bảng ↑↓ mọi cột, lọc Path Traversal CSV whitelist"],
            ["6. Đặc thù DA-04", "Ma trận Canvas `400×24` (nhấn chọn BN xem 24 ô), lọc 96 ca `≥ 5` ô, mô phỏng xóa 0–30%", "`/api/dac_thu`, `POST /mo_phong_xoa_them`", "Chồng 3 đám mây PCA (`●/▲/■`) có bật/tắt từng nhánh + chế độ 3 khung"],
        ],
        col_widths=[1750, 2922, 2100, 2300],
        aligns=["left", "left", "left", "left"],
        font_hp=17,
    )

    # =========================================================================
    # CHƯƠNG 7: KẾT LUẬN, HẠN CHẾ, HƯỚNG PHÁT TRIỂN VÀ TỰ THUẬT
    # =========================================================================
    rb.add_chapter("KẾT LUẬN, HẠN CHẾ, HƯỚNG PHÁT TRIỂN VÀ TỰ THUẬT")

    rb.add_h2("Kết luận tổng hợp, hạn chế khoa học và hướng phát triển")
    rb.add_para(
        "Đề tài **DA-04** đã hoàn thiện trọn vẹn 100% các thuật toán cốt lõi bằng NumPy (`KNNClassifierTuViet`, `BoDienKhuyetLangGieng` với tùy chọn chuẩn hóa Z-score, `BoDienKhuyetLap`, `BoDienKhuyetDaLan`, `PCATuViet`, `goc_chinh`), vượt qua **7/7 bài kiểm thử đơn vị** đối chiếu scikit-learn, chứng minh qua **50 lượt đánh giá (5-Fold × 10 lặp)** rằng `kNN + PCA(k=5)` đạt **F1 = 0,9834 ± 0,0127** (`p = 3,54 × 10⁻⁷`, giảm nửa số ca bỏ sót `FN` và giữ `0` báo động giả), đồng thời xây dựng Web App 6 màn hình chạy ngoại tuyến đạt chuẩn WCAG AA (`0` lỗi console qua kiểm thử trình duyệt Chrome ở cả 1920px và 768px)."
    )
    rb.add_para(
        "**Hạn chế khách quan và hướng mở rộng:** (1) Tập UCI CKD có quy mô mẫu vừa phải (`N = 400`, thu thập tại một bệnh viện), nên cần kiểm định chéo ngoại lai trên dữ liệu đa trung tâm lớn hơn; (2) thí nghiệm 3 cơ chế khuyết `MCAR/MAR/MNAR` mô phỏng xóa mặt nạ nhân tạo trên 158 ca gốc hoàn chỉnh nên chưa phản ánh hết tương quan ẩn của 242 ca thiếu dữ liệu thật; (3) cần tiếp tục tổ chức kiểm thử người dùng thực tế độc lập bên ngoài nhóm trên giao diện Web App trước khi triển khai thử nghiệm lâm sàng."
    )

    rb.add_h2("Tự thuật của từng thành viên Nhóm 11")
    rb.add_h3("Nguyễn Công Khoa (2001240204)")
    rb.add_para("Với vai trò nhóm trưởng, mình phụ trách điều phối tiến độ, tự cài đặt `BoDienKhuyetLangGieng` (tích hợp chuẩn hóa Z-score), `BoDienKhuyetLap`, `BoDienKhuyetDaLan` và `KNNClassifierTuViet` bằng đại số ma trận NumPy cùng 7 bài kiểm thử đối chiếu scikit-learn. Qua đồ án, mình thấy rõ việc không chuẩn hóa thang đo trước tính khoảng cách `nan-Euclidean` khiến biến bạch cầu (`wc`) làm sai lệch hoàn toàn láng giềng nếu không khắc phục.")

    rb.add_h3("Nguyễn Minh Tâm (2001240423)")
    rb.add_para("Mình đảm nhận phần phân rã `PCATuViet` qua SVD, hàm đo `goc_chinh`, mở rộng kịch bản 50 lượt CV + 8 Baselines + 3 cơ chế MCAR/MAR/MNAR (`chay.py`), thiết kế kiến trúc Backend FastAPI (tối ưu cache ngoại tuyến không `fit()` trong GET) và hoàn thiện 6 màn hình Web App đạt chuẩn WCAG AA. Kiểm thử tự động toàn diện giúp phát hiện và khắc phục triệt để các lỗi rò rỉ thang đo và tương tác DOM.")

    rb.add_h3("Tạ Nguyễn Nhật Tiến (2033211322)")
    rb.add_para("Mình phụ trách thiết kế bộ 15 biểu đồ khám phá & thực nghiệm cùng sơ đồ Wireframe (`kham_pha.py`, `ve_hinh.py`, `ve_wireframe.py`), tính ví dụ minh họa bằng tay, chạy gom cụm K-Means (MNAR) và phân tích sai số từng cột `sai_so_theo_cot.csv`. Qua đồ án, mình hiểu sâu sắc ý nghĩa lâm sàng của cơ chế khuyết không ngẫu nhiên MNAR ở bệnh nhân nặng.")

    # =========================================================================
    # TÀI LIỆU THAM KHẢO & PHỤ LỤC
    # =========================================================================
    rb.add_chapter("TÀI LIỆU THAM KHẢO", numbered=False)
    for ref in [
        "[1] UCI Machine Learning Repository, \"Chronic Kidney Disease Dataset (ID 336)\", Apollo Hospitals, Ấn Độ, https://archive.ics.uci.edu/dataset/336/chronic+kidney+disease.",
        "[2] G. H. Golub, C. F. Van Loan, Matrix Computations (4th Edition), Johns Hopkins University Press, 2013 (Lý thuyết SVD và Principal Angles).",
        "[3] D. B. Rubin, Multiple Imputation for Nonresponse in Surveys, John Wiley & Sons, 1987 (Quy tắc gộp Rubin cho điền khuyết đa lần).",
        "[4] F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python\", JMLR Vol. 12, 2011; cùng tài liệu hướng dẫn scikit-learn User Guide: Imputation of missing values (https://scikit-learn.org/stable/modules/impute.html) và PCA Decomposition.",
        "[5] Vũ Hữu Tiệp, \"Machine Learning cơ bản — Bài 27: Principal Component Analysis (PCA)\", https://machinelearningcoban.com/2017/06/15/pca/.",
        "[6] T. Saito, M. Rehmsmeier, \"The Precision-Recall Plot Is More Informative than the ROC Plot\", PLOS ONE 10(3), 2015.",
    ]:
        rb.add_para(ref, indent=False, space_after="80", align="left")

    rb.add_chapter("PHỤ LỤC A: KHAI BÁO SỬ DỤNG CÔNG CỤ AI", numbered=False)
    rb.add_para(
        "Trong quá trình thực hiện đề tài **DA-04**, Nhóm 11 có sử dụng công cụ AI để hỗ trợ: (1) rà soát cú pháp vector hóa NumPy và tối ưu đồ thị Matplotlib (`ve_hinh.py`, `ve_wireframe.py`); (2) kiểm tra chuẩn tương phản WCAG AA, sửa lỗi đồng bộ DOM cho Web App FastAPI 6 màn hình; và (3) tự động hóa định dạng văn bản Word chuẩn HUIT (`tao_baocao_word.py`). Toàn bộ thuật toán tự viết (`models/`, `data/`), kết quả 7/7 test PASSED (`tests/test_thuat_toan.py`), 50 lượt CV (`results/*.csv`) và kiểm thử trình duyệt thực tế đều do các thành viên nhóm trực tiếp vận hành, xác minh và chịu trách nhiệm giải trình trước hội đồng."
    )

    rb.add_chapter("PHỤ LỤC B: BA LỆNH TÁI LẬP TOÀN BỘ KẾT QUẢ & PHỤ LỤC C", numbered=False)
    rb.add_para("Trên môi trường sạch sau khi giải nén `HocMay_DoAn_Nhom11_15DHTH07`, thực hiện đúng ba bước lệnh sau:", indent=False)
    rb.add_code_block([
        "# 1. Cài đặt phụ thuộc cố định phiên bản & kiểm thử 7/7 unit tests",
        "pip install -r requirements.txt && python tests/test_thuat_toan.py",
        "# 2. Tái lập toàn bộ 6 thí nghiệm (50 lượt CV), 15 hình & model Web App",
        "python experiments/chay.py --tat-ca && python analysis/ve_hinh.py && python app/huan_luyen_luu_tru.py",
        "# 3. Khởi động ứng dụng Web ngoại tuyến 6 màn hình tại http://127.0.0.1:8000",
        "uvicorn app.main:app --host 127.0.0.1 --port 8000",
    ])
    rb.add_table(
        "Tóm tắt Danh mục Tự kiểm tra Phụ lục C (theo Tài liệu 07b)",
        ["Hạng mục kiểm tra (07b)", "Trạng thái & Bằng chứng xác minh"],
        [
            ["Thuật toán tự viết NumPy + 7/7 Unit Tests", "Đạt (`KNNClassifierTuViet`, `BoDienKhuyetLangGieng` Z-score, `BoDienKhuyetLap`, `BoDienKhuyetDaLan`, `PCATuViet`)"],
            ["Thiết kế thực nghiệm không rò rỉ (5×10 = 50 lượt)", "Đạt (Chia trước trong fold; `Normalized RMSE`, 8 Baselines & Wilcoxon `n=50`)"],
            ["Web App 6 màn hình offline, WCAG AA, zero `alert()`", "Đạt (Đủ 24 ô nhập, nút Dừng train, error bands, 0 lỗi JS tại 1920px & 768px)"],
            ["Tài liệu báo cáo (15–25 trang), Slide, Họp nhóm, Thử nghiệm", "Đạt (Báo cáo HUIT PDF, `docs/Slide_BaoVe_DA04_Nhom11.pptx`, Biên bản họp, Mẫu thử nghiệm ngoài nhóm)"],
        ],
        col_widths=[3200, 5872],
        aligns=["left", "left"],
        font_hp=17,
    )

    rb.save(OUT_DOCX)
    print(f"Đã lưu báo cáo Word: {OUT_DOCX}")


def export_only():
    export_pdf_via_word(OUT_DOCX, [OUT_PDF])
    print(f"Đã xuất báo cáo PDF thành công: {OUT_PDF}")


if __name__ == "__main__":
    if "--pdf-only" in sys.argv:
        export_only()
    elif "--docx-only" in sys.argv:
        build_doan_report()
    else:
        build_doan_report()
        export_only()
