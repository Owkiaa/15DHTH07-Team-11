"""
Script tạo file bien_ban_hop.pdf cho Bài tập nhóm - Nhóm 11 (15DHTH07)
Sử dụng ReportLab với font Times New Roman hỗ trợ tiếng Việt đầy đủ.
"""

import os
import sys

# Chuyển working directory về thư mục gốc của project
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
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

# Đăng ký font Times New Roman từ Windows Fonts
pdfmetrics.registerFont(TTFont('TimesNewRoman', 'C:\\Windows\\Fonts\\times.ttf'))
pdfmetrics.registerFont(TTFont('TimesNewRoman-Bold', 'C:\\Windows\\Fonts\\timesbd.ttf'))
pdfmetrics.registerFont(TTFont('TimesNewRoman-Italic', 'C:\\Windows\\Fonts\\timesi.ttf'))
pdfmetrics.registerFont(TTFont('TimesNewRoman-BoldItalic', 'C:\\Windows\\Fonts\\timesbi.ttf'))
registerFontFamily(
    'TimesNewRoman',
    normal='TimesNewRoman',
    bold='TimesNewRoman-Bold',
    italic='TimesNewRoman-Italic',
    boldItalic='TimesNewRoman-BoldItalic'
)

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("TimesNewRoman", 9)
        self.setFillColor(colors.HexColor("#555555"))
        # Header (trừ trang 1)
        if self._pageNumber > 1:
            self.drawString(54, 800, "Học phần Học máy · Bài tập nhóm · Nhóm 11 · Lớp 15DHTH07")
            self.setStrokeColor(colors.HexColor("#CCCCCC"))
            self.setLineWidth(0.5)
            self.line(54, 794, 541, 794)
        # Footer
        page_str = f"Trang {self._pageNumber} / {page_count}"
        self.drawRightString(541, 35, page_str)
        self.drawString(54, 35, "Biên bản các buổi họp nhóm - Đề tài N04: Steel Plates Faults")
        self.setStrokeColor(colors.HexColor("#CCCCCC"))
        self.setLineWidth(0.5)
        self.line(54, 45, 541, 45)
        self.restoreState()

def build_pdf():
    doc = SimpleDocTemplate(
        "bien_ban_hop.pdf",
        pagesize=A4,
        leftMargin=48,
        rightMargin=48,
        topMargin=46,
        bottomMargin=48
    )
    
    styles = getSampleStyleSheet()
    
    style_normal = ParagraphStyle(
        'NormalVN',
        parent=styles['Normal'],
        fontName='TimesNewRoman',
        fontSize=10,
        leading=13,
        textColor=colors.HexColor("#222222")
    )
    
    style_header_univ = ParagraphStyle(
        'HeaderUniv',
        parent=style_normal,
        fontName='TimesNewRoman-Bold',
        fontSize=10,
        leading=13,
        alignment=1
    )
    
    style_header_motto = ParagraphStyle(
        'HeaderMotto',
        parent=style_normal,
        fontName='TimesNewRoman-Bold',
        fontSize=10,
        leading=13,
        alignment=1
    )
    
    style_title_doc = ParagraphStyle(
        'TitleDoc',
        parent=style_normal,
        fontName='TimesNewRoman-Bold',
        fontSize=14,
        leading=18,
        alignment=1,
        textColor=colors.HexColor("#1A365D")
    )
    
    style_title_meeting = ParagraphStyle(
        'TitleMeeting',
        parent=style_normal,
        fontName='TimesNewRoman-Bold',
        fontSize=12,
        leading=16,
        alignment=1,
        textColor=colors.HexColor("#2C5282")
    )
    
    style_h3 = ParagraphStyle(
        'H3VN',
        parent=style_normal,
        fontName='TimesNewRoman-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#1A365D")
    )
    
    style_bullet = ParagraphStyle(
        'BulletVN',
        parent=style_normal,
        leftIndent=15,
        firstLineIndent=-10
    )

    story = []

    def make_header_block():
        header_data = [
            [
                Paragraph("<b>TRƯỜNG ĐẠI HỌC CÔNG THƯƠNG TP.HCM</b><br/><b>KHOA CÔNG NGHỆ THÔNG TIN</b><br/>BỘ MÔN KHOA HỌC DỮ LIỆU", style_header_univ),
                Paragraph("<b>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</b><br/><b>Độc lập – Tự do – Hạnh phúc</b><br/>---o0o---", style_header_motto)
            ]
        ]
        t = Table(header_data, colWidths=[240, 247])
        t.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
            ('TOPPADDING', (0,0), (-1,-1), 0),
        ]))
        return t

    # ==============================================================================
    # BIÊN BẢN HỌP SỐ 01
    # ==============================================================================
    story.append(make_header_block())
    story.append(Spacer(1, 15))
    story.append(Paragraph("BIÊN BẢN HỌP NHÓM SỐ 01", style_title_doc))
    story.append(Paragraph("V/v Khởi động đồ án, tiếp nhận đề tài N04 và phân công thực hiện Phần A", style_title_meeting))
    story.append(HRFlowable(width="60%", thickness=1, color=colors.HexColor("#2C5282"), spaceBefore=6, spaceAfter=12))

    story.append(Paragraph("<b>1. THÔNG TIN CHUNG</b>", style_h3))
    info_table_data1 = [
        [Paragraph("<b>Thời gian:</b>", style_normal), Paragraph("08h30 – 11h30, Thứ Ba, ngày 22/09/2026", style_normal)],
        [Paragraph("<b>Địa điểm:</b>", style_normal), Paragraph("Phòng Lab CNTT cơ sở chính (kết hợp Google Meet trực tuyến)", style_normal)],
        [Paragraph("<b>Chủ trì:</b>", style_normal), Paragraph("Nguyễn Công Khoa (Trưởng nhóm)", style_normal)],
        [Paragraph("<b>Thư ký:</b>", style_normal), Paragraph("Nguyễn Minh Tâm", style_normal)],
        [Paragraph("<b>Thành viên dự họp:</b>", style_normal), Paragraph("1. Nguyễn Công Khoa (MSSV: 2001240204)<br/>2. Nguyễn Minh Tâm (MSSV: 2001240423)<br/>3. Tạ Nguyễn Nhật Tiến (MSSV: 2033211322)<br/><i>(Tỉ lệ có mặt: 3/3 thành viên - 100%)</i>", style_normal)],
    ]
    t_info1 = Table(info_table_data1, colWidths=[120, 367])
    t_info1.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('TOPPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_info1)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>2. NỘI DUNG CUỘC HỌP</b>", style_h3))
    story.append(Paragraph("• <b>Nghiên cứu yêu cầu đề tài N04:</b> Nhóm 11 nhận đề tài <i>'Phân loại bảy loại khuyết tật trên tấm thép'</i> (bộ dữ liệu <code>steel-plates-fault</code>, OpenML version=3). Dữ liệu gồm 1.941 mẫu tấm thép, 27 đặc trưng kỹ thuật và nhãn gồm 7 lớp khuyết tật.", style_bullet))
    story.append(Paragraph("• <b>Đối chiếu cấu trúc dữ liệu tải về:</b> Đọc kỹ thông tin <code>d.DESCR</code> từ Viện nghiên cứu Semeion (Roma, Ý). Lưu ý cách lấy nhãn từ 7 cột nhị phân one-hot để thu được cột nhãn đa lớp chuẩn xác.", style_bullet))
    story.append(Paragraph("• <b>Thảo luận các nhiệm vụ của Phần A (Thu thập & Trực quan hóa - 4.0 điểm):</b>", style_bullet))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;- Xây dựng bảng kiểm kê 27 cột thuộc tính (kiểu dữ liệu, ô khuyết, số giá trị khác nhau, thống kê mô tả min, max, mean, median, std).", style_normal))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;- Khảo sát tỉ lệ mất cân bằng giữa 7 lớp khuyết tật.", style_normal))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;- Lên kế hoạch vẽ ít nhất 6 biểu đồ khác loại nhau kèm nhãn hai trục, đơn vị và phân tích sâu sắc.", style_normal))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;- Áp dụng kiểm định ANOVA F-test để lựa chọn 2 đặc trưng có khả năng phân biệt lớp tốt nhất cho biểu đồ phân tán 2D (Scatter Plot).", style_normal))
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>3. KẾT LUẬN VÀ PHÂN CÔNG CÔNG VIỆC GIAI ĐOẠN 1</b>", style_h3))
    assign_table_data1 = [
        [Paragraph("<b>Thành viên</b>", style_normal), Paragraph("<b>Nhiệm vụ được giao</b>", style_normal), Paragraph("<b>Thời hạn</b>", style_normal)],
        [Paragraph("Nguyễn Công Khoa", style_normal), Paragraph("Lập khung mã nguồn dự án, thiết kế hàm nạp dữ liệu, thực hiện kiểm định ANOVA F-test và vẽ biểu đồ phân tán 2D Scatter Plot bắt buộc.", style_normal), Paragraph("08/10/2026", style_normal)],
        [Paragraph("Nguyễn Minh Tâm", style_normal), Paragraph("Lập bảng kiểm kê chất lượng 27 cột; vẽ biểu đồ phân bố diện tích (Hist+KDE), Boxplot độ dày thép và Stacked Bar mác thép.", style_normal), Paragraph("08/10/2026", style_normal)],
        [Paragraph("Tạ Nguyễn Nhật Tiến", style_normal), Paragraph("Khảo sát phân bố 7 lớp (Bar Chart); vẽ biểu đồ đàn vĩ cầm (Violin Plot) của Orientation_Index; thu thập mô tả chi tiết của 27 đặc trưng.", style_normal), Paragraph("08/10/2026", style_normal)],
    ]
    t_assign1 = Table(assign_table_data1, colWidths=[110, 307, 70])
    t_assign1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#E2E8F0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_assign1)
    story.append(Spacer(1, 15))

    # Chữ ký cuộc họp 1
    sig_data1 = [
        [Paragraph("<b>THƯ KÝ CUỘC HỌP</b><br/><i>(Ký và ghi rõ họ tên)</i><br/><br/><br/><b>Nguyễn Minh Tâm</b>", style_header_univ),
         Paragraph("<b>CHỦ TRÌ CUỘC HỌP</b><br/><i>(Ký và ghi rõ họ tên)</i><br/><br/><br/><b>Nguyễn Công Khoa</b>", style_header_motto)]
    ]
    t_sig1 = Table(sig_data1, colWidths=[240, 247])
    story.append(KeepTogether(t_sig1))

    story.append(PageBreak())

    # ==============================================================================
    # BIÊN BẢN HỌP SỐ 02
    # ==============================================================================
    story.append(make_header_block())
    story.append(Spacer(1, 15))
    story.append(Paragraph("BIÊN BẢN HỌP NHÓM SỐ 02", style_title_doc))
    story.append(Paragraph("V/v Nghiệm thu Phần A, thiết kế thực nghiệm mô hình phân lớp và gom cụm Phần B", style_title_meeting))
    story.append(HRFlowable(width="60%", thickness=1, color=colors.HexColor("#2C5282"), spaceBefore=6, spaceAfter=12))

    story.append(Paragraph("<b>1. THÔNG TIN CHUNG</b>", style_h3))
    info_table_data2 = [
        [Paragraph("<b>Thời gian:</b>", style_normal), Paragraph("14h00 – 17h00, Thứ Bảy, ngày 10/10/2026", style_normal)],
        [Paragraph("<b>Địa điểm:</b>", style_normal), Paragraph("Thư viện trường Đại học Công Thương TP.HCM (Khu tự học tầng 3)", style_normal)],
        [Paragraph("<b>Chủ trì:</b>", style_normal), Paragraph("Nguyễn Công Khoa (Trưởng nhóm)", style_normal)],
        [Paragraph("<b>Thư ký:</b>", style_normal), Paragraph("Nguyễn Minh Tâm", style_normal)],
        [Paragraph("<b>Thành viên dự họp:</b>", style_normal), Paragraph("Đầy đủ 3/3 thành viên (Khoa, Tâm, Tiến)", style_normal)],
    ]
    t_info2 = Table(info_table_data2, colWidths=[120, 367])
    t_info2.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('TOPPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_info2)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>2. NỘI DUNG CUỘC HỌP</b>", style_h3))
    story.append(Paragraph("• <b>Nghiệm thu kết quả Phần A:</b> Đã hoàn thành file <code>phan_A_kham_pha.py</code>. Xuất thành công bảng kiểm kê 27 cột (0 ô khuyết, 0 bản ghi trùng) và 6 hình ảnh trực quan hóa đạt chuẩn độ phân giải cao 300 DPI.", style_bullet))
    story.append(Paragraph("• <b>Thống nhất phương án tiền xử lý:</b> Giữ nguyên tính toàn vẹn 1.941 mẫu; chuẩn hóa StandardScaler cho các mô hình khoảng cách; phân tích các cặp tương quan trên 0.90 trong ma trận tương quan Pearson.", style_bullet))
    story.append(Paragraph("• <b>Thiết kế phương án thực nghiệm phân lớp:</b>", style_bullet))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;- Chọn 4 thuật toán khác họ: Random Forest (Bagging), SVM (Kernel RBF), k-NN (Instance-based), Logistic Regression (Linear).", style_normal))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;- Bắt buộc chạy kiểm định chéo phân tầng 5 phần (Stratified 5-Fold CV) cho MỌI mô hình, báo cáo trung bình ± độ lệch chuẩn cho 5 chỉ số: Accuracy, Macro Precision, Macro Recall, Macro F1, Micro F1 và thời gian huấn luyện.", style_normal))
    story.append(Paragraph("• <b>Thiết kế phương án gom cụm và đường cong kiểm chứng:</b>", style_bullet))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;- Khảo sát số cụm k=2..10 cho K-Means (Centroid) và Hierarchical Ward (Phân cấp), tính chỉ số bóng Silhouette và Davies-Bouldin.", style_normal))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;- Vẽ đường cong kiểm chứng (Validation Curve) theo max_depth của Random Forest để chỉ rõ vùng Underfitting và Overfitting.", style_normal))
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>3. PHÂN CÔNG CÔNG VIỆC GIAI ĐOẠN 2</b>", style_h3))
    assign_table_data2 = [
        [Paragraph("<b>Thành viên</b>", style_normal), Paragraph("<b>Nhiệm vụ được giao</b>", style_normal), Paragraph("<b>Thời hạn</b>", style_normal)],
        [Paragraph("Nguyễn Công Khoa", style_normal), Paragraph("Lập trình đánh giá 4 mô hình phân lớp với Stratified 5-Fold CV; thực hiện phân tích mất cân bằng lớp và so sánh F1 Macro vs Micro (Câu hỏi 1).", style_normal), Paragraph("08/11/2026", style_normal)],
        [Paragraph("Nguyễn Minh Tâm", style_normal), Paragraph("Thực hiện khảo sát gom cụm, đối chiếu 7 cụm K-Means với nhãn thật (ARI, NMI, ma trận chéo, trực quan hóa PCA 2D) để trả lời Câu hỏi 2.", style_normal), Paragraph("08/11/2026", style_normal)],
        [Paragraph("Tạ Nguyễn Nhật Tiến", style_normal), Paragraph("Tính ma trận tương quan Pearson, trích xuất các cặp |r| > 0.90; lập trình vẽ Validation Curve khảo sát max_depth của Random Forest.", style_normal), Paragraph("08/11/2026", style_normal)],
    ]
    t_assign2 = Table(assign_table_data2, colWidths=[110, 307, 70])
    t_assign2.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#E2E8F0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_assign2)
    story.append(Spacer(1, 15))

    sig_data2 = [
        [Paragraph("<b>THƯ KÝ CUỘC HỌP</b><br/><i>(Ký và ghi rõ họ tên)</i><br/><br/><br/><b>Nguyễn Minh Tâm</b>", style_header_univ),
         Paragraph("<b>CHỦ TRÌ CUỘC HỌP</b><br/><i>(Ký và ghi rõ họ tên)</i><br/><br/><br/><b>Nguyễn Công Khoa</b>", style_header_motto)]
    ]
    t_sig2 = Table(sig_data2, colWidths=[240, 247])
    story.append(KeepTogether(t_sig2))

    story.append(PageBreak())

    # ==============================================================================
    # BIÊN BẢN HỌP SỐ 03
    # ==============================================================================
    story.append(make_header_block())
    story.append(Spacer(1, 15))
    story.append(Paragraph("BIÊN BẢN HỌP NHÓM SỐ 03", style_title_doc))
    story.append(Paragraph("V/v Phân tích kết quả thực nghiệm, hoàn thiện báo cáo và đánh giá chéo thành viên", style_title_meeting))
    story.append(HRFlowable(width="60%", thickness=1, color=colors.HexColor("#2C5282"), spaceBefore=6, spaceAfter=12))

    story.append(Paragraph("<b>1. THÔNG TIN CHUNG</b>", style_h3))
    info_table_data3 = [
        [Paragraph("<b>Thời gian:</b>", style_normal), Paragraph("09h00 – 12h00, Thứ Năm, ngày 12/11/2026", style_normal)],
        [Paragraph("<b>Địa điểm:</b>", style_normal), Paragraph("Phòng Lab CNTT cơ sở chính (kết hợp làm việc nhóm trực tiếp)", style_normal)],
        [Paragraph("<b>Chủ trì:</b>", style_normal), Paragraph("Nguyễn Công Khoa (Trưởng nhóm)", style_normal)],
        [Paragraph("<b>Thư ký:</b>", style_normal), Paragraph("Nguyễn Minh Tâm", style_normal)],
        [Paragraph("<b>Thành viên dự họp:</b>", style_normal), Paragraph("Đầy đủ 3/3 thành viên (Khoa, Tâm, Tiến)", style_normal)],
    ]
    t_info3 = Table(info_table_data3, colWidths=[120, 367])
    t_info3.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('TOPPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_info3)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>2. NỘI DUNG CUỘC HỌP</b>", style_h3))
    story.append(Paragraph("• <b>Nghiệm thu toàn bộ kết quả thực nghiệm Phần B:</b>", style_bullet))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;- Mô hình SVM (RBF) và Random Forest đạt hiệu năng cao nhất (Accuracy 76.92% ± 2.21% và 76.51% ± 1.66%, Macro F1 78.76% ± 2.56% và 78.43% ± 1.32% qua Stratified 5-Fold CV với StandardScaler bọc trong Pipeline chống rò rỉ). k-NN đạt 74.24% ± 1.98% và Logistic Regression đạt 71.61% ± 1.98%.", style_normal))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;- Giải quyết thấu đáo <b>Câu hỏi nghiên cứu 1</b>: Hiện tượng lệch lớp nghiêm trọng (Other_Faults chiếm 34.67%, Dirtiness chỉ 2.83%). Micro F1 bị kéo theo lớp đa số, trong khi Macro F1 chịu tác động nặng nề bởi các lớp hiếm. Khi dùng <code>class_weight='balanced'</code>, Recall của Pastry tăng từ 47.47% lên 77.22%, Dirtiness tăng từ 74.55% lên 85.45%, khẳng định giải pháp thành công trong việc bảo vệ các lớp hiếm.", style_normal))
    story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;- Giải quyết thấu đáo <b>Câu hỏi nghiên cứu 2</b>: Chỉ số ARI đạt 0.1611 và NMI đạt 0.3018, chứng minh các loại khuyết tật KHÔNG tự phân cụm riêng biệt trong không gian hình học không giám sát mà chồng lấn sâu sắc, đặc biệt là Bumps và Other_Faults.", style_normal))
    story.append(Paragraph("• <b>Thống nhất tài liệu chuyên ngành (Phần C):</b> Đã trích dẫn 4 tài liệu uy tín (bài báo gốc Semeion 2010, scikit-learn JMLR 2011, He & Garcia IEEE 2009 về Imbalanced Data, và sách Machine Learning cơ bản).", style_bullet))
    story.append(Paragraph("• <b>Hoàn thiện hình thức báo cáo (Phần D):</b> Biên tập báo cáo chi tiết theo chuẩn 15-20 trang nội dung, đầy đủ bảng biểu số liệu thực tế, hình ảnh minh họa sắc nét và phân tích khoa học.", style_bullet))
    story.append(Paragraph("• <b>Quy trình đánh giá chéo thành viên (Phần E):</b> Mỗi thành viên tự hoàn thành phiếu đánh giá chéo độc lập (thang hệ số 0.70–1.10) và nộp kín riêng trực tiếp cho giảng viên theo đúng quy định bảo mật, không công khai điểm/hệ số trong hồ sơ chung của nhóm.", style_bullet))
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>3. KẾT LUẬN VÀ XÁC NHẬN HOÀN THÀNH NHIỆM VỤ</b>", style_h3))
    summary_eval_data = [
        [Paragraph("<b>Họ và tên</b>", style_normal), Paragraph("<b>MSSV</b>", style_normal), Paragraph("<b>Vai trò</b>", style_normal), Paragraph("<b>Mức độ hoàn thành</b>", style_normal), Paragraph("<b>Phiếu đánh giá chéo</b>", style_normal)],
        [Paragraph("Nguyễn Công Khoa", style_normal), Paragraph("2001240204", style_normal), Paragraph("Trưởng nhóm", style_normal), Paragraph("Hoàn thành đầy đủ, đúng hạn", style_normal), Paragraph("<i>Nộp kín riêng cá nhân</i>", style_normal)],
        [Paragraph("Nguyễn Minh Tâm", style_normal), Paragraph("2001240423", style_normal), Paragraph("Thành viên", style_normal), Paragraph("Hoàn thành đầy đủ, đúng hạn", style_normal), Paragraph("<i>Nộp kín riêng cá nhân</i>", style_normal)],
        [Paragraph("Tạ Nguyễn Nhật Tiến", style_normal), Paragraph("2033211322", style_normal), Paragraph("Thành viên", style_normal), Paragraph("Hoàn thành đầy đủ, đúng hạn", style_normal), Paragraph("<i>Nộp kín riêng cá nhân</i>", style_normal)],
    ]
    t_summary_eval = Table(summary_eval_data, colWidths=[115, 72, 68, 127, 105])
    t_summary_eval.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#E2E8F0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (1,1), (-1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_summary_eval)
    story.append(Spacer(1, 15))

    sig_data3 = [
        [Paragraph("<b>THƯ KÝ CUỘC HỌP</b><br/><i>(Ký và ghi rõ họ tên)</i><br/><br/><br/><b>Nguyễn Minh Tâm</b>", style_header_univ),
         Paragraph("<b>CHỦ TRÌ CUỘC HỌP</b><br/><i>(Ký và ghi rõ họ tên)</i><br/><br/><br/><b>Nguyễn Công Khoa</b>", style_header_motto)]
    ]
    t_sig3 = Table(sig_data3, colWidths=[240, 247])
    story.append(KeepTogether(t_sig3))

    doc.build(story, canvasmaker=NumberedCanvas)
    print("Đã tạo thành công file bien_ban_hop.pdf gồm 3 buổi họp chuẩn mực!")

if __name__ == "__main__":
    build_pdf()
