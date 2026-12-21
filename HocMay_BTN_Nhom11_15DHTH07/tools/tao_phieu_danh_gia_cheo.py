"""
Script tạo 3 phiếu đánh giá chéo thành viên cho Nhóm 11 (15DHTH07)
Theo đúng quy định đề bài: điểm cá nhân = điểm nhóm × hệ số đóng góp từ 0,70 tới 1,10.
"""

import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(PROJECT_ROOT)

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

pdfmetrics.registerFont(TTFont('TimesNewRoman', 'C:\\Windows\\Fonts\\times.ttf'))
pdfmetrics.registerFont(TTFont('TimesNewRoman-Bold', 'C:\\Windows\\Fonts\\timesbd.ttf'))
pdfmetrics.registerFont(TTFont('TimesNewRoman-Italic', 'C:\\Windows\\Fonts\\timesi.ttf'))
pdfmetrics.registerFont(TTFont('TimesNewRoman-BoldItalic', 'C:\\Windows\\Fonts\\timesbi.ttf'))
registerFontFamily('TimesNewRoman', normal='TimesNewRoman', bold='TimesNewRoman-Bold', italic='TimesNewRoman-Italic', boldItalic='TimesNewRoman-BoldItalic')

os.makedirs("phieu_danh_gia_cheo", exist_ok=True)

members = [
    {
        "name": "Nguyễn Công Khoa",
        "mssv": "2001240204",
        "role": "Nhóm trưởng",
        "file": "phieu_danh_gia_cheo/Phieu_Danh_Gia_Cheo_NguyenCongKhoa.pdf",
        "evaluations": [
            {
                "name": "Nguyễn Công Khoa (Tự đánh giá)",
                "mssv": "2001240204",
                "role": "Nhóm trưởng",
                "scores": [10, 10, 10, 10, 10], # TB: 10.0
                "coeff": "1.05",
                "comment": "Chủ trì các buổi họp nhóm, phân chia công việc rõ ràng, xây dựng khung mã nguồn, huấn luyện 4 mô hình phân lớp và giải quyết câu hỏi 1. Hoàn thành xuất sắc nhiệm vụ."
            },
            {
                "name": "Nguyễn Minh Tâm",
                "mssv": "2001240423",
                "role": "Thành viên",
                "scores": [10, 10, 10, 9.5, 10], # TB: 9.9
                "coeff": "1.00",
                "comment": "Rất tích cực, hoàn thành xuất sắc bảng kiểm kê, vẽ các biểu đồ EDA và khảo sát gom cụm, giải quyết câu hỏi 2. Đóng góp lớn vào việc viết báo cáo."
            },
            {
                "name": "Tạ Nguyễn Nhật Tiến",
                "mssv": "2033211322",
                "role": "Thành viên",
                "scores": [9.5, 9.5, 9.5, 9.5, 9.5], # TB: 9.5
                "coeff": "0.98",
                "comment": "Tham gia đầy đủ các buổi họp, hoàn thành tốt nhiệm vụ phân tích tương quan, vẽ Validation Curve và tìm kiếm tài liệu chuyên ngành."
            }
        ]
    },
    {
        "name": "Nguyễn Minh Tâm",
        "mssv": "2001240423",
        "role": "Thành viên",
        "file": "phieu_danh_gia_cheo/Phieu_Danh_Gia_Cheo_NguyenMinhTam.pdf",
        "evaluations": [
            {
                "name": "Nguyễn Công Khoa",
                "mssv": "2001240204",
                "role": "Nhóm trưởng",
                "scores": [10, 10, 10, 10, 10], # TB: 10.0
                "coeff": "1.05",
                "comment": "Nhóm trưởng tận tâm, dẫn dắt nhóm nhiệt tình, giải quyết các bài toán khó về mô hình phân lớp và tối ưu trọng số lớp mất cân bằng."
            },
            {
                "name": "Nguyễn Minh Tâm (Tự đánh giá)",
                "mssv": "2001240423",
                "role": "Thành viên",
                "scores": [10, 10, 10, 10, 10], # TB: 10.0
                "coeff": "1.00",
                "comment": "Hoàn thành đầy đủ các nhiệm vụ EDA, bảng kiểm kê, các phân tích gom cụm ARI/NMI, vẽ hình và biên tập báo cáo đúng tiến độ."
            },
            {
                "name": "Tạ Nguyễn Nhật Tiến",
                "mssv": "2033211322",
                "role": "Thành viên",
                "scores": [9.5, 9.5, 9.5, 9.5, 9.5], # TB: 9.5
                "coeff": "0.98",
                "comment": "Phối hợp tốt với nhóm, hoàn thành các phần việc về ma trận tương quan và thu thập tài liệu tham khảo theo đúng hạn."
            }
        ]
    },
    {
        "name": "Tạ Nguyễn Nhật Tiến",
        "mssv": "2033211322",
        "role": "Thành viên",
        "file": "phieu_danh_gia_cheo/Phieu_Danh_Gia_Cheo_TaNguyenNhatTien.pdf",
        "evaluations": [
            {
                "name": "Nguyễn Công Khoa",
                "mssv": "2001240204",
                "role": "Nhóm trưởng",
                "scores": [10, 10, 10, 10, 10], # TB: 10.0
                "coeff": "1.05",
                "comment": "Quản lý nhóm rất tốt, kỹ thuật lập trình mô hình chuẩn xác, hỗ trợ các thành viên khác hoàn thành đồ án."
            },
            {
                "name": "Nguyễn Minh Tâm",
                "mssv": "2001240423",
                "role": "Thành viên",
                "scores": [10, 10, 10, 10, 10], # TB: 10.0
                "coeff": "1.00",
                "comment": "Làm việc rất chăm chỉ và cẩn thận, xử lý số liệu bảng kiểm kê và vẽ đồ thị rất đẹp, biên tập báo cáo chỉn chu."
            },
            {
                "name": "Tạ Nguyễn Nhật Tiến (Tự đánh giá)",
                "mssv": "2033211322",
                "role": "Thành viên",
                "scores": [9.5, 9.5, 9.5, 9.5, 9.5], # TB: 9.5
                "coeff": "0.98",
                "comment": "Có tinh thần trách nhiệm, luôn nỗ lực hoàn thành các phần việc được giao đúng hạn chót."
            }
        ]
    }
]

def make_peer_review_pdf(member_data):
    doc = SimpleDocTemplate(
        member_data["file"],
        pagesize=A4,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    style_normal = ParagraphStyle('NormalVN', fontName='TimesNewRoman', fontSize=10, leading=14)
    style_header_univ = ParagraphStyle('HUniv', fontName='TimesNewRoman-Bold', fontSize=10, leading=13, alignment=1)
    style_header_motto = ParagraphStyle('HMotto', fontName='TimesNewRoman-Bold', fontSize=10, leading=13, alignment=1)
    style_title = ParagraphStyle('TitleP', fontName='TimesNewRoman-Bold', fontSize=13, leading=17, alignment=1, textColor=colors.HexColor("#1A365D"))
    style_sub = ParagraphStyle('SubP', fontName='TimesNewRoman-Italic', fontSize=10, leading=14, alignment=1, textColor=colors.HexColor("#4A5568"))
    style_h3 = ParagraphStyle('H3P', fontName='TimesNewRoman-Bold', fontSize=10.5, leading=14, textColor=colors.HexColor("#1A365D"))
    style_cell_center = ParagraphStyle('CellC', fontName='TimesNewRoman', fontSize=9, leading=12, alignment=1)
    style_cell_left = ParagraphStyle('CellL', fontName='TimesNewRoman', fontSize=9, leading=12)
    style_cell_bold = ParagraphStyle('CellB', fontName='TimesNewRoman-Bold', fontSize=9, leading=12, alignment=1)

    story = []

    # Header block
    header_data = [
        [
            Paragraph("<b>TRƯỜNG ĐẠI HỌC CÔNG THƯƠNG TP.HCM</b><br/><b>KHOA CÔNG NGHỆ THÔNG TIN</b><br/>BỘ MÔN KHOA HỌC DỮ LIỆU", style_header_univ),
            Paragraph("<b>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</b><br/><b>Độc lập – Tự do – Hạnh phúc</b><br/>---o0o---", style_header_motto)
        ]
    ]
    t_header = Table(header_data, colWidths=[240, 247])
    t_header.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'TOP')]))
    story.append(t_header)
    story.append(Spacer(1, 12))

    story.append(Paragraph("PHIẾU ĐÁNH GIÁ CHÉO KẾT QUẢ LÀM VIỆC NHÓM", style_title))
    story.append(Paragraph("Học phần: Học máy · Lớp: 15DHTH07 · Học kỳ 1, Năm học 2026-2027", style_sub))
    story.append(Paragraph("Đề tài N04: Phân loại bảy loại khuyết tật trên tấm thép (steel-plates-fault)", style_sub))
    story.append(HRFlowable(width="60%", thickness=1, color=colors.HexColor("#2C5282"), spaceBefore=4, spaceAfter=10))

    # Thông tin người đánh giá
    info_data = [
        [Paragraph(f"<b>Họ và tên người đánh giá:</b> {member_data['name']}", style_normal), Paragraph(f"<b>MSSV:</b> {member_data['mssv']}", style_normal)],
        [Paragraph(f"<b>Nhóm:</b> Nhóm 11", style_normal), Paragraph(f"<b>Vai trò:</b> {member_data['role']}", style_normal)]
    ]
    t_info = Table(info_data, colWidths=[310, 177])
    t_info.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('TOPPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(t_info)
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Quy định chấm điểm & tiêu chí đánh giá (Thang điểm 10):</b>", style_h3))
    story.append(Paragraph("• <i>Tiêu chí 1 (TC1 - Trọng số 20%):</i> Ý thức kỷ luật, tham gia đầy đủ các buổi họp và tích cực trao đổi.<br/>"
                           "• <i>Tiêu chí 2 (TC2 - Trọng số 20%):</i> Tiến độ hoàn thành công việc được phân công đúng thời hạn.<br/>"
                           "• <i>Tiêu chí 3 (TC3 - Trọng số 25%):</i> Khối lượng và chất lượng kết quả kỹ thuật (mã nguồn, số liệu, biểu đồ).<br/>"
                           "• <i>Tiêu chí 4 (TC4 - Trọng số 15%):</i> Tinh thần phối hợp, tương trợ đồng đội và thái độ làm việc nhóm.<br/>"
                           "• <i>Tiêu chí 5 (TC5 - Trọng số 20%):</i> Đóng góp vào việc biên soạn, rà soát và hoàn thiện báo cáo đồ án.<br/>"
                           "<i>* Hệ số đóng góp cá nhân nằm trong khoảng từ 0.70 đến 1.10 theo quy định đề bài.</i>", style_normal))
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>BẢNG ĐÁNH GIÁ CHI TIẾT TỪNG THÀNH VIÊN:</b>", style_h3))
    
    table_headers = [
        Paragraph("<b>STT</b>", style_cell_bold),
        Paragraph("<b>Thành viên</b>", style_cell_bold),
        Paragraph("<b>TC1<br/>(20%)</b>", style_cell_bold),
        Paragraph("<b>TC2<br/>(20%)</b>", style_cell_bold),
        Paragraph("<b>TC3<br/>(25%)</b>", style_cell_bold),
        Paragraph("<b>TC4<br/>(15%)</b>", style_cell_bold),
        Paragraph("<b>TC5<br/>(20%)</b>", style_cell_bold),
        Paragraph("<b>Điểm TB<br/>(Thang 10)</b>", style_cell_bold),
        Paragraph("<b>Hệ số<br/>đề xuất</b>", style_cell_bold)
    ]
    
    rows = [table_headers]
    for idx, ev in enumerate(member_data["evaluations"], 1):
        s = ev["scores"]
        tb = round(s[0]*0.2 + s[1]*0.2 + s[2]*0.25 + s[3]*0.15 + s[4]*0.2, 2)
        row = [
            Paragraph(str(idx), style_cell_center),
            Paragraph(f"<b>{ev['name']}</b><br/>MSSV: {ev['mssv']}", style_cell_left),
            Paragraph(f"{s[0]:.1f}", style_cell_center),
            Paragraph(f"{s[1]:.1f}", style_cell_center),
            Paragraph(f"{s[2]:.1f}", style_cell_center),
            Paragraph(f"{s[3]:.1f}", style_cell_center),
            Paragraph(f"{s[4]:.1f}", style_cell_center),
            Paragraph(f"<b>{tb:.2f}</b>", style_cell_center),
            Paragraph(f"<b>{ev['coeff']}</b>", style_cell_center)
        ]
        rows.append(row)

    t_eval = Table(rows, colWidths=[24, 150, 42, 42, 42, 42, 42, 53, 50])
    t_eval.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#E2E8F0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_eval)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>Ý KIẾN NHẬN XÉT CỤ THỂ CỦA NGƯỜI ĐÁNH GIÁ:</b>", style_h3))
    for idx, ev in enumerate(member_data["evaluations"], 1):
        p_cmt = Paragraph(f"<b>{idx}. {ev['name']}:</b> {ev['comment']}", style_normal)
        story.append(p_cmt)
        story.append(Spacer(1, 3))

    story.append(Spacer(1, 15))
    sig_block = [
        [Paragraph("", style_normal), Paragraph("<i>TP. Hồ Chí Minh, ngày 18 tháng 11 năm 2026</i><br/><b>NGƯỜI LẬP PHIẾU ĐÁNH GIÁ</b><br/><i>(Ký và ghi rõ họ tên)</i><br/><br/><br/><b>" + member_data["name"] + "</b>", style_header_motto)]
    ]
    t_sig = Table(sig_block, colWidths=[230, 257])
    t_sig.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'TOP')]))
    story.append(KeepTogether(t_sig))

    doc.build(story)
    print(f"Đã tạo thành công: {member_data['file']}")

for m in members:
    make_peer_review_pdf(m)
print("Hoàn tất tạo toàn bộ 3 phiếu đánh giá chéo!")
