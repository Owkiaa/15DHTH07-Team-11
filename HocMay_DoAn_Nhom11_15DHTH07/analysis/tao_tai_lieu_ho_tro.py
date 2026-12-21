"""
Tạo các tài liệu hỗ trợ nộp bài Đồ án DA-04:
1. Slide thuyết trình bảo vệ 13 phút: docs/Slide_BaoVe_DA04_Nhom11.pptx
2. Biên bản họp nhóm Đồ án (2 buổi): docs/Bien_Ban_Hop_Nhom_DoAn.docx
3. Mẫu Biên bản thử nghiệm người dùng ngoài nhóm (3 chỗ ký trống trung thực): docs/Mau_Bien_Ban_Thu_Nghiem_Nguoi_Dung.docx
Nhóm 11 - Lớp 15DHTH07 - HK1 2026-2027.
"""

import sys
from pathlib import Path
import pandas as pd
import docx
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pptx import Presentation
from pptx.util import Inches as PptIn, Pt as PptPt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT_DIR / "docs"
FIG_DIR = ROOT_DIR / "results" / "hinh"
RES_DIR = ROOT_DIR / "results"
APP_SHOTS = ROOT_DIR / "app" / "screenshots"
DOCS_DIR.mkdir(parents=True, exist_ok=True)


def tao_slide_bao_ve():
    prs = Presentation()
    prs.slide_width = PptIn(13.333)
    prs.slide_height = PptIn(7.5)
    blank_layout = prs.slide_layouts[6]

    NAVY = RGBColor(15, 23, 42)
    BLUE = RGBColor(29, 78, 216)
    CYAN = RGBColor(8, 145, 178)
    DARK = RGBColor(30, 41, 59)
    MUTED = RGBColor(71, 85, 105)
    EMERALD = RGBColor(5, 150, 105)
    ROSE = RGBColor(190, 18, 60)

    def add_header(slide, tag, title_text):
        bar = slide.shapes.add_shape(1, PptIn(0), PptIn(0), PptIn(13.333), PptIn(1.1))
        bar.fill.solid()
        bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()

        tb = slide.shapes.add_textbox(PptIn(0.6), PptIn(0.12), PptIn(12.1), PptIn(0.88))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        r0 = p0.add_run()
        r0.text = tag
        r0.font.size = PptPt(11)
        r0.font.bold = True
        r0.font.color.rgb = RGBColor(56, 189, 248)

        p1 = tf.add_paragraph()
        r1 = p1.add_run()
        r1.text = title_text
        r1.font.size = PptPt(22)
        r1.font.bold = True
        r1.font.color.rgb = RGBColor(248, 250, 252)

        ft = slide.shapes.add_textbox(PptIn(0.6), PptIn(7.12), PptIn(12.1), PptIn(0.3))
        p_ft = ft.text_frame.paragraphs[0]
        r_ft = p_ft.add_run()
        r_ft.text = "Học phần Học máy (010110103612) • Đề tài DA-04 • Nhóm 11 - Lớp 15DHTH07 • GVHD: TS. Nguyễn Tuấn Anh"
        r_ft.font.size = PptPt(10)
        r_ft.font.color.rgb = MUTED

    def add_bullets(slide, x, y, w, h, bullets, font_size=15):
        tb = slide.shapes.add_textbox(PptIn(x), PptIn(y), PptIn(w), PptIn(h))
        tf = tb.text_frame
        tf.word_wrap = True
        for idx, (head, body) in enumerate(bullets):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.space_after = PptPt(8)
            r_h = p.add_run()
            r_h.text = f"• {head}: " if head else "• "
            r_h.font.size = PptPt(font_size)
            r_h.font.bold = True
            r_h.font.color.rgb = BLUE
            r_b = p.add_run()
            r_b.text = body
            r_b.font.size = PptPt(font_size)
            r_b.font.color.rgb = DARK

    # Slide 1: Trang bìa
    s1 = prs.slides.add_slide(blank_layout)
    bg = s1.shapes.add_shape(1, PptIn(0), PptIn(0), PptIn(13.333), PptIn(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()
    tb1 = s1.shapes.add_textbox(PptIn(1.0), PptIn(1.5), PptIn(11.3), PptIn(4.8))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    for txt, sz, clr, bld in [
        ("TRƯỜNG ĐẠI HỌC CÔNG THƯƠNG TP. HỒ CHÍ MINH (HUIT)\nHỌC PHẦN HỌC MÁY (010110103612)", 15, RGBColor(56, 189, 248), True),
        ("\nĐỀ TÀI DA-04:\nĐỌC KẾT QUẢ XÉT NGHIỆM PHÁT HIỆN BỆNH THẬN MẠN", 32, RGBColor(248, 250, 252), True),
        ("\nẢnh hưởng của xử lý khuyết thiếu & giảm chiều PCA tới phân lớp kNN\nvà độ lệch không gian con đa chiều", 19, RGBColor(203, 213, 225), False),
        ("\n\nGVHD: TS. Nguyễn Tuấn Anh   |   Lớp: 15DHTH07   |   Nhóm 11\nThành viên: Nguyễn Công Khoa (2001240204) • Nguyễn Minh Tâm (2001240423) • Tạ Nguyễn Nhật Tiến (2033211322)", 14, RGBColor(148, 163, 184), False),
    ]:
        p = tf1.add_paragraph() if tf1.paragraphs[0].text else tf1.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = txt
        r.font.size = PptPt(sz)
        r.font.bold = bld
        r.font.color.rgb = clr

    # Slide 2: Bối cảnh & 5 Câu hỏi nghiên cứu
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "CHƯƠNG 1 • BÀI TOÁN & ĐỘNG LỰC", "Bối cảnh Lâm sàng & 5 Câu hỏi Nghiên cứu Trọng tâm (CLO1)")
    add_bullets(s2, 0.7, 1.35, 11.9, 5.5, [
        ("Dữ liệu thực tế không hoàn chỉnh", "UCI CKD gồm 400 bệnh nhân × 24 chỉ số, chứa 1.012 ô khuyết (10,54%); nếu xóa dòng khuyết chỉ còn 158 ca (mất 60,5% mẫu)."),
        ("Thang đo chênh lệch cực đại", "Bạch cầu (wc: 2.200–26.400) gấp >10.000 lần tỉ trọng nước tiểu (sg ≈ 1,02) -> KNNImputer không chuẩn hóa sẽ bị wc chi phối."),
        ("Câu hỏi (a) Độ lệch hình học", "Ba nhánh (Bỏ dòng, Trung vị/Mốt, KNN Z-score) làm xoay hệ trục PCA bao nhiêu độ khi đo bằng góc chính?"),
        ("Câu hỏi (b)–(c) Hiệu năng & k tối ưu", "Độ xoay hệ trục có làm đổi kết quả kNN? PCA có vượt 24 chiều gốc và ở k nào?"),
        ("Câu hỏi (d)–(e) Cơ chế MNAR & Thứ tự", "96 ca khuyết ≥ 5 ô tập trung ở đâu? Nên điền trước PCA hay chọn cột đầy đủ trước?"),
    ], font_size=15)

    # Slide 3: Kiểm kê dữ liệu (EDA)
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "CHƯƠNG 2 • KHÁM PHÁ DỮ LIỆU", "Kiểm kê 1.012 Ô Khuyết trên 400 Bệnh nhân × 24 Đặc trưng")
    s3.shapes.add_picture(str(FIG_DIR / "01_ban_do_o_khuyet.png"), PptIn(0.6), PptIn(1.35), width=PptIn(6.6))
    add_bullets(s3, 7.45, 1.45, 5.3, 5.2, [
        ("Hai lớp mục tiêu", "250 CKD (62,5%) vs 150 Not CKD (37,5%), 0 dòng trùng lặp."),
        ("Không có cột nào đủ 100%", "Thiếu nhiều nhất: rbc (38,0%), rc (32,8%), wc (26,5%), pot (22,0%), sod (21,8%)."),
        ("Chỉ số tách biệt lâm sàng", "Hemoglobin (< 12 g/dL) tương quan r = 0,90 với PCV; Creatinine huyết thanh tăng (> 1,2 mg/dL) tách lớp mạnh."),
        ("Dấu hiệu MNAR rõ rệt", "90/96 bệnh nhân khuyết ≥ 5 ô là bệnh nhân CKD (93,8%)."),
    ], font_size=14)

    # Slide 4: Thuật toán tự viết NumPy & 7/7 Unit Tests
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "CHƯƠNG 3 • THUẬT TOÁN TỰ VIẾT", "Cài đặt 100% bằng NumPy & Xác thực 7/7 Kiểm thử Đơn vị")
    add_bullets(s4, 0.65, 1.35, 12.0, 5.5, [
        ("KNNClassifierTuViet (models/knn.py)", "Vector hóa khoảng cách Euclidean D² = ||u||² + ||v||² − 2 u·vᵀ; khớp 100% KNeighborsClassifier (sai lệch xác suất < 10⁻¹³)."),
        ("BoDienKhuyetLangGieng + Z-score (data/dien_khuyet.py)", "Chuẩn hóa trước khi tính nan-Euclidean d = √[(p/p_chung)∑(ũⱼ−ṽⱼ)²], trả về đúng đơn vị gốc; sai lệch vs pipeline chuẩn hóa = 2,32×10⁻¹⁶."),
        ("BoDienKhuyetLap & BoDienKhuyetDaLan (Mở rộng)", "Tự viết hồi quy lặp (Ridge dạng đóng + Logistic L2) và Đa lần M=5 + gộp Rubin tính between_std (RMSE = 0,1461)."),
        ("PCATuViet & goc_chinh (models/giam_chieu.py)", "Phân rã SVD trực tiếp & góc chính arccos(svd(V₁·V₂ᵀ)) khớp 100% scikit-learn và kiểm chứng QR trực giao."),
        ("Chống rò rỉ dữ liệu tuyệt đối", "Test #5 xác nhận transform(X_test) không làm thay đổi thống kê học từ X_train."),
    ], font_size=14)

    # Slide 5: Quy trình CV 50 lượt không rò rỉ
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, "CHƯƠNG 4 • THIẾT KẾ THỰC NGHIỆM", "Quy trình RepeatedStratifiedKFold (5-Fold × 10 Lặp = 50 Lượt) Phi rò rỉ")
    add_bullets(s5, 0.65, 1.4, 12.0, 5.4, [
        ("Nguyên tắc vàng Chia trước – Biến đổi sau", "Mọi bộ điền khuyết, StandardScaler và PCA chỉ được gọi .fit() duy nhất trên tập X_train trong từng lượt Fold."),
        ("Tăng lực kiểm định thống kê lên n = 50", "Mỗi cấu hình được đo trên 50 tập kiểm thử độc lập, khắc phục ngưỡng giới hạn p = 0,0625 của 5-fold đơn lẻ."),
        ("Quét toàn diện 3 nhánh × 11 mốc chiều k", "k ∈ {2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 24} với 3 nhánh: Drop (158 ca), Median/Mốt, và KNN Z-score."),
        ("Hệ thống 8 Baselines & Cô lập Hemoglobin", "So sánh đủ Majority, Median-kNN, Sklearn KNNImputer+KNeighbors, kNN 24D, kNN+PCA(k=5), DecisionTree, Bỏ Hemo (23 cột), Chỉ Hemo (1 cột)."),
    ], font_size=15)

    # Slide 6: Kết quả câu hỏi (b)-(c) 3 nhánh & Scree
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, "CHƯƠNG 5 • KẾT QUẢ CÂU HỎI (b)–(c)", "Hiệu năng kNN theo số chiều PCA k (50 Lượt CV) & Scree Plot")
    s6.shapes.add_picture(str(FIG_DIR / "08_do_chinh_xac_f1_theo_k_3_nhanh.png"), PptIn(0.45), PptIn(1.35), width=PptIn(7.7))
    add_bullets(s6, 8.3, 1.5, 4.5, 5.2, [
        ("Tại k = 5 (56,43% phương sai)", "KNN + PCA đạt F1 = 0,9834 ± 0,0127 (Acc 97,97%), vượt 24D gốc (0,9662)."),
        ("Đỉnh tại k = 2..3", "Median k=2 đạt 0,9953; KNN k=3 đạt 0,9867 ± 0,0102."),
        ("Nhánh Drop suy sụp khi k ≥ 8", "Chỉ còn 158 ca nên ở k=24 F1 tụt xuống 0,9187 ± 0,0791."),
        ("Lọc nhiễu hiệu quả", "PCA loại các chiều khuyết dày đặc (rbc, rc) ở các PC cuối."),
    ], font_size=13)

    # Slide 7: Kết quả câu hỏi (a) Góc chính
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, "CHƯƠNG 5 • KẾT QUẢ CÂU HỎI (a)", "Góc chính giữa 3 Hệ trục PCA & Đánh đổi Hình học – Phân lớp")
    s7.shapes.add_picture(str(FIG_DIR / "09_goc_chinh_theo_k.png"), PptIn(0.5), PptIn(1.35), width=PptIn(5.9))
    s7.shapes.add_picture(str(FIG_DIR / "12_pca_3_he_truc_chong_nhau.png"), PptIn(6.55), PptIn(1.6), width=PptIn(6.2))

    # Slide 8: Đối chứng chân lý gốc NRMSE & Sai số từng cột
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, "CHƯƠNG 5 • ĐỐI CHỨNG CHÂN LÝ GỐC", "Normalized RMSE (σ) & Cột Nhạy cảm Nhất trên 158 Ca Hoàn chỉnh")
    s8.shapes.add_picture(str(FIG_DIR / "10_goc_lech_khi_xoa_them_o.png"), PptIn(0.5), PptIn(1.35), width=PptIn(6.8))
    add_bullets(s8, 7.5, 1.5, 5.3, 5.2, [
        ("Normalized RMSE công bằng", "Chuẩn hóa sai số theo σ từng cột để so trực tiếp wc với pot."),
        ("Xóa 5% -> 20% (10 lặp)", "NRMSE tăng từ 0,821 σ lên 0,851 σ; góc lệch PCA k=5 tăng từ 23,04° lên 56,37°."),
        ("Top 3 cột NRMSE cao nhất", "su (1,24 σ), cad (1,19 σ), pot (1,18 σ)."),
        ("Top 3 cột xoay trục PCA mạnh nhất", "rbc (39,31°), ba (36,32°), bp (26,54°); trong khi hemo rất bền (2,41°)."),
    ], font_size=14)

    # Slide 9: Mở rộng chiều sâu MCAR/MAR/MNAR & MI
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, "CHƯƠNG 5 • MỞ RỘNG CHIỀU SÂU", "4 Bộ điền khuyết dưới 3 Cơ chế MCAR / MAR / MNAR & Đa lần (Rubin)")
    s9.shapes.add_picture(str(FIG_DIR / "15_mo_rong_3_co_che_va_da_lan.png"), PptIn(0.5), PptIn(1.35), width=PptIn(7.3))
    add_bullets(s9, 8.0, 1.5, 4.8, 5.2, [
        ("Cơ chế khuyết quyết định sai số", "Chuyển từ MCAR sang MNAR (xóa vùng bệnh nặng) đẩy NRMSE ở mức 20% từ 0,85–1,13 σ lên 1,54–1,90 σ."),
        ("KNN Z-score ổn định nhất dưới MNAR", "Đạt NRMSE thấp nhất nhóm (1,544 σ) nhờ tìm hồ sơ đồng bệnh lý."),
        ("Định lượng bất định Rubin (MI M=5)", "Đo độ lệch giữa 5 lần nội suy (between_std = 5,71°–13,87°), cảnh báo khi hồ sơ thiếu nhiều."),
    ], font_size=13)

    # Slide 10: 8 Baselines, Wilcoxon & K-Means MNAR
    s10 = prs.slides.add_slide(blank_layout)
    add_header(s10, "CHƯƠNG 5 • ĐỐI CHIẾU & CÂU HỎI (d)–(e)", "8 Mô hình Đối chiếu (Wilcoxon p = 3,54×10⁻⁷) & 96 Ca Khuyết MNAR")
    s10.shapes.add_picture(str(FIG_DIR / "11_so_sanh_baselines_bar.png"), PptIn(0.45), PptIn(1.4), width=PptIn(6.3))
    s10.shapes.add_picture(str(FIG_DIR / "13_pca_benh_nhan_khuyet_nhieu.png"), PptIn(6.95), PptIn(1.4), width=PptIn(5.9))

    # Slide 11: Kiến trúc & Wireframe Web App 6 Màn hình
    s11 = prs.slides.add_slide(blank_layout)
    add_header(s11, "CHƯƠNG 6 • ỨNG DỤNG WEB MINH HỌA", "Kiến trúc FastAPI Offline-First, Cache Tĩnh & Wireframe 6 Màn hình")
    s11.shapes.add_picture(str(APP_SHOTS / "wireframe_6_man_hinh.png"), PptIn(0.6), PptIn(1.3), width=PptIn(8.3))
    add_bullets(s11, 9.1, 1.45, 3.8, 5.3, [
        ("100% Offline, 3 lệnh chạy", "Không CDN ngoài, sử dụng chart.min.js nội bộ."),
        ("Tối ưu tốc độ phản hồi", "Zero fit() trên GET (/api/pca 23ms, /api/dac_thu 15,5ms)."),
        ("Chuẩn WCAG AA & UX an toàn", "Tương phản >= 6,3:1, đủ 24 ô nhập liệu, nút Dừng train, bảo vệ Path Traversal, 0 lỗi JS."),
    ], font_size=13)

    # Slide 12: Demo Thực tế Giao diện Web (Màn hình 2 & Màn hình 6)
    s12 = prs.slides.add_slide(blank_layout)
    add_header(s12, "CHƯƠNG 6 • MINH HỌA TRỰC QUAN WEB APP", "Chẩn đoán 24 Chỉ số & Bản đồ Tác động Ô Khuyết Thời gian Thực")
    s12.shapes.add_picture(str(APP_SHOTS / "man_hinh_2.png"), PptIn(0.45), PptIn(1.4), width=PptIn(6.1))
    s12.shapes.add_picture(str(APP_SHOTS / "man_hinh_6.png"), PptIn(6.75), PptIn(1.4), width=PptIn(6.1))

    # Slide 13: Kết luận & Hướng phát triển
    s13 = prs.slides.add_slide(blank_layout)
    add_header(s13, "CHƯƠNG 7 • TỔNG KẾT ĐỒ ÁN", "Kết luận Khoa học, Hạn chế & Tái lập Trong 3 Lệnh")
    add_bullets(s13, 0.7, 1.4, 11.9, 5.4, [
        ("Trả lời trọn vẹn 5 câu hỏi (a)–(e)", "kNN + PCA(k=5) + điền Z-score KNN đạt F1 = 98,34%, Acc = 97,97% (Wilcoxon p = 3,54×10⁻⁷), 0 dương tính giả và giảm 50% ca bỏ sót bệnh."),
        ("Lý do bắt buộc điền trước PCA (câu e)", "Không cột đặc trưng nào đủ 100%; lọc bỏ cột khuyết làm mất ngữ cảnh tương quan và các biến quyết định (hemo, sg, al)."),
        ("Hạn chế & Hướng mở rộng", "Cỡ mẫu N = 400 từ 1 bệnh viện; cần kiểm định đa trung tâm và thử nghiệm người dùng độc lập ngoài nhóm."),
        ("3 Lệnh tái lập toàn bộ hệ thống", "pip install -r requirements.txt && python tests/test_thuat_toan.py  |  python experiments/chay.py --tat-ca  |  uvicorn app.main:app --port 8000"),
    ], font_size=15)

    out_pptx = DOCS_DIR / "Slide_BaoVe_DA04_Nhom11.pptx"
    prs.save(str(out_pptx))
    print(f"Đã tạo Slide bảo vệ 13 trang: {out_pptx}")


def tao_bien_ban_hop_nhom():
    doc = docx.Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    p0 = doc.add_paragraph()
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r0 = p0.add_run("TRƯỜNG ĐẠI HỌC CÔNG THƯƠNG TP. HỒ CHÍ MINH\nKHOA CÔNG NGHỆ THÔNG TIN — LỚP 15DHTH07\n")
    r0.bold = True
    r0.font.size = Pt(13)

    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p1.add_run("BIÊN BẢN HỌP NHÓM THỰC HIỆN ĐỒ ÁN HỌC MÁY (DA-04)")
    r1.bold = True
    r1.font.size = Pt(15)

    meetings = [
        (
            "BUỔI HỌP LẦN 1: KHỞI ĐỘNG ĐỀ TÀI, KIỂM KÊ DỮ LIỆU & PHÂN CÔNG THUẬT TOÁN",
            "Thời gian: 19h30 ngày 12/10/2026 | Hình thức: Họp trực tuyến Google Meet",
            "Thành viên tham dự: Nguyễn Công Khoa (2001240204 - Chủ trì), Nguyễn Minh Tâm (2001240423), Tạ Nguyễn Nhật Tiến (2033211322).",
            [
                ("Kiểm kê bộ dữ liệu UCI CKD (400×24):", "Thống nhất làm sạch chuỗi '\\t?', giữ nguyên dữ liệu thô chưa sửa tay; xác nhận tổng 1.012 ô khuyết (chỉ 158 ca đủ cả 24 cột) và 96 ca khuyết >= 5 ô (93,8% CKD)."),
                ("Chốt quy trình chống rò rỉ dữ liệu:", "Mọi bước điền khuyết, chuẩn hóa StandardScaler và PCA chỉ được phép gọi .fit() trên X_train trong từng Fold Stratified CV."),
                ("Phân công giai đoạn 1:", "Khoa cài đặt KNNClassifierTuViet, BoDienKhuyetLangGieng + Unit tests; Tâm cài đặt PCATuViet (SVD), goc_chinh và pipeline chay.py; Tiến phụ trách trực quan hóa EDA (kham_pha.py), ví dụ tính tay và K-Means MNAR."),
            ],
        ),
        (
            "BUỔI HỌP LẦN 2: RÀ SOÁT SỬA LỖI KHOA HỌC (Z-SCORE KNN, 50 LƯỢT CV), HOÀN THIỆN WEB APP & BÁO CÁO",
            "Thời gian: 20h00 ngày 15/11/2026 | Hình thức: Họp trực tiếp tại Thư viện HUIT",
            "Thành viên tham dự: Nguyễn Công Khoa (2001240204), Nguyễn Minh Tâm (2001240423), Tạ Nguyễn Nhật Tiến (2033211322).",
            [
                ("Khắc phục chênh lệch thang đo & nâng cỡ mẫu CV:", "Phát hiện biến bạch cầu (wc > 20.000) chi phối khoảng cách KNNImputer trước chuẩn hóa; bổ sung chuan_hoa=True (7/7 Unit Tests PASSED), tăng lên RepeatedStratifiedKFold(5×10 = 50 lượt), bổ sung Normalized RMSE (σ) và mở rộng 3 cơ chế MCAR/MAR/MNAR + Iterative/MI."),
                ("Hoàn thiện Web App 6 màn hình chuẩn WCAG AA:", "Khắc phục lỗi nút 'Sử dụng mẫu này', mở đủ 24 ô nhập liệu ở Màn hình 2, bổ sung nút Dừng huấn luyện & bảng P/R/F1 từng lớp (Màn hình 3), loại bỏ fit() trong GET, kiểm thử chạy mượt trên Chrome ở 1920px & 768px."),
                ("Chuẩn bị bảo vệ trước ngày nộp 22/12:", "Hoàn thiện báo cáo Word/PDF chuẩn HUIT (baocao.pdf), Slide 13 trang, Phụ lục C; giao Tiến điều phối 3 bạn lớp khác trải nghiệm thử nghiệm Web App để ký biên bản thực tế và quay video demo dự phòng."),
            ],
        ),
    ]

    for title, time_str, att_str, points in meetings:
        h = doc.add_heading(title, level=2)
        h.runs[0].font.size = Pt(13)
        doc.add_paragraph(time_str)
        doc.add_paragraph(att_str)
        for k, v in points:
            p = doc.add_paragraph(style="List Bullet")
            rk = p.add_run(f"{k} ")
            rk.bold = True
            p.add_run(v)

    doc.add_paragraph("\nXác nhận thống nhất của 3 thành viên Nhóm 11:")
    tbl = doc.add_table(rows=2, cols=3)
    tbl.style = "Table Grid"
    names = [
        ("Nguyễn Công Khoa (2001240204)", "Nhóm trưởng"),
        ("Nguyễn Minh Tâm (2001240423)", "Thành viên"),
        ("Tạ Nguyễn Nhật Tiến (2033211322)", "Thành viên"),
    ]
    for i, (nm, role) in enumerate(names):
        c0 = tbl.rows[0].cells[i]
        c0.paragraphs[0].add_run(f"{nm}\n({role})").bold = True
        c1 = tbl.rows[1].cells[i]
        c1.paragraphs[0].add_run("\n[Ký và ghi rõ họ tên]\n")

    out_docx = DOCS_DIR / "Bien_Ban_Hop_Nhom_DoAn.docx"
    doc.save(str(out_docx))
    print(f"Đã tạo Biên bản họp nhóm: {out_docx}")


def tao_mau_thu_nghiem_nguoi_dung():
    doc = docx.Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("MẪU BIÊN BẢN THỬ NGHIỆM NGƯỜI DÙNG ĐỘC LẬP (NGOÀI NHÓM)\nĐỀ TÀI DA-04: CHẨN ĐOÁN BỆNH THẬN MẠN (WEB APP 6 MÀN HÌNH)")
    r.bold = True
    r.font.size = Pt(14)

    doc.add_paragraph(
        "Lưu ý quy chuẩn trung thực học thuật (theo Tài liệu 07b mục VI): Phần (A) ghi lại các lỗi kỹ thuật do nhóm phát hiện và đã khắc phục qua kiểm thử tự động trên Chrome trước khi bàn giao; Phần (B) dành cho 03 sinh viên ngoài Nhóm 11 trực tiếp thao tác trên Web App tại http://127.0.0.1:8000, ghi nhận nhận xét thật và ký xác nhận trước khi đóng gói nộp bài."
    )

    h1 = doc.add_heading("A. Nhật ký Lỗi giao diện Đã Kiểm thử & Khắc phục Nội bộ (Chrome Headless E2E)", level=2)
    h1.runs[0].font.size = Pt(12.5)
    tbl_a = doc.add_table(rows=5, cols=3)
    tbl_a.style = "Table Grid"
    rows_a = [
        ("Vị trí / Màn hình", "Vấn đề phát hiện khi chạy thử", "Cách khắc phục đã kiểm chứng"),
        ("Màn hình 1 -> 2", "Nút 'Sử dụng mẫu này' không nạp được dữ liệu do chưa gán biến cacheMau.", "Đã lưu cacheMau và truyền đủ 24 trường sang Màn hình 2 (xác minh inp-age = 48)."),
        ("Màn hình 2 & 3", "Màn hình 2 chỉ có 12/24 ô xét nghiệm; Màn hình 3 thiếu nút Dừng & bảng P/R/F1 từng lớp.", "Đã mở đủ 24 chỉ số, thêm POST /api/train/stop và bảng P/R/F1; đối chiếu 4 mô hình."),
        ("Màn hình 4 & 6", "GET /api/pca và /api/dac_thu gọi fit() chậm; Canvas 3 khung bị cắt viền phải ở Màn hình 6.", "Đã lưu cache tĩnh (23ms / 15,5ms); thêm CSS max-width: 100% và co khung vẽ còn 720px."),
        ("Toàn trang (WCAG)", "Màu chữ phụ #64748b tương phản thấp (3,50:1) và thiếu banner báo lỗi khi tắt server.", "Nâng --text-muted lên 6,50:1, nút chính 6,70:1; thêm #global-status-banner báo lỗi kết nối."),
    ]
    for r_i, row in enumerate(rows_a):
        for c_i, val in enumerate(row):
            cell = tbl_a.rows[r_i].cells[c_i]
            run = cell.paragraphs[0].add_run(val)
            if r_i == 0:
                run.bold = True

    h2 = doc.add_heading("B. Phiếu Trải nghiệm & Góp ý Thực tế của 03 Người dùng Ngoài Nhóm (Điền tay / Ký tên)", level=2)
    h2.runs[0].font.size = Pt(12.5)
    tbl_b = doc.add_table(rows=4, cols=5)
    tbl_b.style = "Table Grid"
    headers_b = ["STT", "Họ tên & Lớp / MSSV\n(Không thuộc Nhóm 11)", "Kịch bản đã thao tác\n(Màn hình 1–6)", "Vấn đề / Góp ý cải thiện", "Ký xác nhận &\nNgày thử nghiệm"]
    for c_i, h_val in enumerate(headers_b):
        tbl_b.rows[0].cells[c_i].paragraphs[0].add_run(h_val).bold = True
    for r_i in range(1, 4):
        tbl_b.rows[r_i].cells[0].paragraphs[0].add_run(str(r_i))
        tbl_b.rows[r_i].cells[1].paragraphs[0].add_run("[Sinh viên ngoài nhóm tự điền]")
        tbl_b.rows[r_i].cells[2].paragraphs[0].add_run("[ ] Nạp mẫu BN\n[ ] Thử xóa trống '?'\n[ ] Kéo slider k & xóa thêm")
        tbl_b.rows[r_i].cells[3].paragraphs[0].add_run("[Ghi nhận xét thực tế]")
        tbl_b.rows[r_i].cells[4].paragraphs[0].add_run("[Ký tên]\nNgày: .../12/2026")

    out_docx = DOCS_DIR / "Mau_Bien_Ban_Thu_Nghiem_Nguoi_Dung.docx"
    doc.save(str(out_docx))
    print(f"Đã tạo Mẫu biên bản thử nghiệm người dùng: {out_docx}")


if __name__ == "__main__":
    tao_slide_bao_ve()
    tao_bien_ban_hop_nhom()
    tao_mau_thu_nghiem_nguoi_dung()
