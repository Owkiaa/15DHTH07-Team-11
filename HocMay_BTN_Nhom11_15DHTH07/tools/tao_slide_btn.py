"""
Script tạo bộ Slide thuyết trình chuẩn HUIT cho Bài tập nhóm N04 (steel-plates-fault)
Xuất ra: d:/Học Máy/HocMay_BTN_Nhom11_15DHTH07/Slide_ThuyetTrinh_BTN_N04_Nhom11.pptx
Nhóm 11 - Lớp 15DHTH07 (Nguyễn Công Khoa, Nguyễn Minh Tâm, Tạ Nguyễn Nhật Tiến)
"""

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

BASE_DIR = Path(__file__).resolve().parent.parent
IMG_DIR = BASE_DIR / "ma_nguon" / "hinh_anh"
OUT_PPTX = BASE_DIR / "Slide_ThuyetTrinh_BTN_N04_Nhom11.pptx"

NAVY = RGBColor(0x1A, 0x36, 0x5D)
BLUE = RGBColor(0x02, 0x84, 0xC7)
DARK = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x47, 0x55, 0x69)
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
ACCENT_BG = RGBColor(0xE0, 0xF2, 0xFE)
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)

FOOTER_TEXT = "Học phần Học máy (010110103612) • Bài tập nhóm N04 • Nhóm 11 - Lớp 15DHTH07 • GVHD: TS. Nguyễn Tuấn Anh"


def _set_bg(slide, color=BG_LIGHT):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_header_footer(slide, section_tag, title_text, slide_num, total_slides=10):
    _set_bg(slide, BG_LIGHT)
    # Header bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.10), Inches(12.2), Inches(0.88))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = section_tag
    r0.font.name = "Segoe UI"
    r0.font.size = Pt(11)
    r0.font.bold = True
    r0.font.color.rgb = RGBColor(0x7D, 0xD3, 0xFC)

    p1 = tf.add_paragraph()
    r1 = p1.add_run()
    r1.text = title_text
    r1.font.name = "Segoe UI"
    r1.font.size = Pt(21)
    r1.font.bold = True
    r1.font.color.rgb = WHITE

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(10.8), Inches(0.30))
    pf = ft.text_frame.paragraphs[0]
    rf = pf.add_run()
    rf.text = FOOTER_TEXT
    rf.font.name = "Segoe UI"
    rf.font.size = Pt(10)
    rf.font.color.rgb = MUTED

    pg = slide.shapes.add_textbox(Inches(11.6), Inches(7.12), Inches(1.2), Inches(0.30))
    pp = pg.text_frame.paragraphs[0]
    pp.alignment = PP_ALIGN.RIGHT
    rp = pp.add_run()
    rp.text = f"{slide_num} / {total_slides}"
    rp.font.name = "Segoe UI"
    rp.font.size = Pt(10)
    rp.font.bold = True
    rp.font.color.rgb = NAVY


def _add_card(slide, left, top, width, height, fill_color=WHITE, border_color=BORDER):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.03
    box.fill.solid()
    box.fill.fore_color.rgb = fill_color
    box.line.color.rgb = border_color
    box.line.width = Pt(1)
    return box


def _add_bullets(slide, left, top, width, height, items, font_size=14, space_after=8):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if lead:
            r1 = p.add_run()
            r1.text = f"• {lead}: "
            r1.font.name = "Segoe UI"
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY
            r2 = p.add_run()
            r2.text = body
            r2.font.name = "Segoe UI"
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = DARK
        else:
            r1 = p.add_run()
            r1.text = f"• {body}"
            r1.font.name = "Segoe UI"
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = DARK
    return tb


def _add_image_fit(slide, img_path, left, top, max_w, max_h, caption=None):
    cap_h = 0.28 if caption else 0.0
    img_max_h = max_h - cap_h - (0.04 if caption else 0.0)
    with Image.open(img_path) as im:
        iw, ih = im.size
    scale = min(max_w / iw, img_max_h / ih)
    w_in = iw * scale
    h_in = ih * scale
    x_in = left + (max_w - w_in) / 2.0
    y_in = top
    slide.shapes.add_picture(str(img_path), Inches(x_in), Inches(y_in), Inches(w_in), Inches(h_in))
    if caption:
        tb = slide.shapes.add_textbox(Inches(left), Inches(y_in + h_in + 0.04), Inches(max_w), Inches(cap_h))
        p = tb.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = caption
        r.font.name = "Segoe UI"
        r.font.size = Pt(10.5)
        r.font.italic = True
        r.font.color.rgb = MUTED


def _add_table(slide, left, top, width, height, headers, rows, col_widths, font_size=12.5):
    shape = slide.shapes.add_table(1 + len(rows), len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    for j, cw in enumerate(col_widths):
        tbl.columns[j].width = Inches(cw)
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h
        r.font.name = "Segoe UI"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE
    for i, row in enumerate(rows, 1):
        bg_c = ROW_ALT if i % 2 == 0 else WHITE
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = "Segoe UI"
            r.font.size = Pt(font_size)
            r.font.bold = (i == 1 and len(rows) == 4)
            r.font.color.rgb = DARK
    return shape


def build_slides():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # --- SLIDE 1: BÌA ---
    s1 = prs.slides.add_slide(blank)
    _set_bg(s1, NAVY)
    band = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(5.35), Inches(13.333), Inches(2.15))
    band.fill.solid()
    band.fill.fore_color.rgb = RGBColor(0x0F, 0x25, 0x44)
    band.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.85), Inches(1.0), Inches(11.6), Inches(4.1))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "TRƯỜNG ĐẠI HỌC CÔNG THƯƠNG TP. HỒ CHÍ MINH (HUIT)\nKHOA CÔNG NGHỆ THÔNG TIN • HỌC PHẦN HỌC MÁY (010110103612)"
    r0.font.name = "Segoe UI"; r0.font.size = Pt(14); r0.font.bold = True
    r0.font.color.rgb = RGBColor(0x7D, 0xD3, 0xFC)

    p1 = tf.add_paragraph(); p1.space_before = Pt(24)
    r1 = p1.add_run()
    r1.text = "BÀI TẬP NHÓM — ĐỀ TÀI N04\nPhân loại Bảy loại Khuyết tật trên Tấm thép"
    r1.font.name = "Segoe UI"; r1.font.size = Pt(34); r1.font.bold = True; r1.font.color.rgb = WHITE

    p2 = tf.add_paragraph(); p2.space_before = Pt(14)
    r2 = p2.add_run()
    r2.text = "Bộ dữ liệu OpenML: steel-plates-fault (v3) • 1.941 mẫu × 27 đặc trưng • 7 lớp khuyết tật"
    r2.font.name = "Segoe UI"; r2.font.size = Pt(17); r2.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    tb_m = s1.shapes.add_textbox(Inches(0.85), Inches(5.55), Inches(11.6), Inches(1.6))
    tm = tb_m.text_frame; tm.word_wrap = True
    pm = tm.paragraphs[0]
    rm = pm.add_run()
    rm.text = (
        "Nhóm thực hiện: Nhóm 11 — Lớp 15DHTH07   |   Giảng viên hướng dẫn: TS. Nguyễn Tuấn Anh\n"
        "• Nguyễn Công Khoa (2001240204 — Nhóm trưởng)   • Nguyễn Minh Tâm (2001240423)   • Tạ Nguyễn Nhật Tiến (2033211322)"
    )
    rm.font.name = "Segoe UI"; rm.font.size = Pt(14.5); rm.font.color.rgb = WHITE

    # --- SLIDE 2: KIỂM KÊ & MẤT CÂN BẰNG LỚP ---
    s2 = prs.slides.add_slide(blank)
    _add_header_footer(s2, "PHẦN A • KIỂM KÊ CHẤT LƯỢNG DỮ LIỆU", "Cấu trúc 1.941 × 27 và Hiện tượng Mất cân bằng 7 Lớp", 2)
    _add_card(s2, 0.55, 1.30, 5.45, 5.55)
    _add_bullets(s2, 0.78, 1.50, 5.00, 5.15, [
        ("Nguồn chuẩn", "fetch_openml('steel-plates-fault', version=3) — giải mã 7 cột one-hot cuối thành cột nhãn 7 lớp."),
        ("Chất lượng dữ liệu", "1.941 mẫu × 27 đặc trưng số thực; 0 ô khuyết (0,00%); 0 bản ghi trùng lặp."),
        ("Mất cân bằng 12,2×", "Other_Faults chiếm 673 mẫu (34,67%) trong khi Dirtiness chỉ có 55 mẫu (2,83%) và Stains có 72 mẫu (3,71%)."),
        ("Chênh lệch thang đo", "Pixels_Areas dao động 2–152.655 pixel (std = 5.168), trong khi Orientation_Index nằm trong [−0,99; +0,99]."),
        ("Hệ quả mô hình", "Bắt buộc chuẩn hóa StandardScaler trong Pipeline CV và báo cáo Macro F1 song song Accuracy."),
    ], font_size=13.5, space_after=10)
    _add_card(s2, 6.20, 1.30, 6.58, 5.55)
    _add_image_fit(s2, IMG_DIR / "Hinh_01_BarChart_PhanBoLop.png", 6.35, 1.45, 6.28, 5.25, "Hình 1: Phân bố số lượng & tỉ lệ 7 lớp lỗi tấm thép")

    # --- SLIDE 3: EDA & SCATTER 2D ---
    s3 = prs.slides.add_slide(blank)
    _add_header_footer(s3, "PHẦN A • TRỰC QUAN HÓA KHÁM PHÁ (EDA)", "6 Biểu đồ Khác loại & Chọn Đặc trưng Phân tán 2D bằng ANOVA F-test", 3)
    _add_card(s3, 0.55, 1.30, 6.00, 5.55)
    _add_image_fit(s3, IMG_DIR / "Hinh_02_HistKDE_DienTich.png", 0.70, 1.45, 5.70, 3.65, "Hình 2: Pixels_Areas lệch phải cực độ → LogOfAreas tách đỉnh rõ")
    _add_bullets(s3, 0.72, 5.22, 5.65, 1.55, [
        ("Đủ 6 loại hình", "Bar, Histogram+KDE, Boxplot (độ dày thép), Violin (Orientation), 100% Stacked Bar (mác A300/A400), Scatter 2D."),
        ("ANOVA F-test", "Log_X_Index (F=445,95) + Orientation_Index (F=124,92) bổ trợ kích thước & hình học."),
    ], font_size=12.5, space_after=6)
    _add_card(s3, 6.75, 1.30, 6.03, 5.55)
    _add_image_fit(s3, IMG_DIR / "Hinh_06_Scatter2D_PhanTachLop.png", 6.90, 1.45, 5.73, 5.25, "Hình 6: Phân tán 2D tách rõ K_Scratch nhưng chồng lấn Bumps & Other_Faults")

    # --- SLIDE 4: TƯƠNG QUAN & PIPELINE ---
    s4 = prs.slides.add_slide(blank)
    _add_header_footer(s4, "PHẦN B • ĐA CỘNG TUYẾN & TIỀN XỬ LÝ", "7 Cặp Tương quan |r| > 0,90 và Pipeline Chống rò rỉ Dữ liệu", 4)
    _add_card(s4, 0.55, 1.30, 5.95, 5.55)
    _add_image_fit(s4, IMG_DIR / "Hinh_07_Correlation_Heatmap.png", 0.70, 1.42, 5.65, 5.30, "Hình 7: Ma trận tương quan Pearson 27 đặc trưng")
    _add_card(s4, 6.70, 1.30, 6.08, 5.55)
    _add_table(s4, 6.90, 1.48, 5.68, 2.75,
        ["Đặc trưng 1", "Đặc trưng 2", "Hệ số r", "Bản chất"],
        [
            ["Y_Minimum", "Y_Maximum", "+1,0000", "Tọa độ dọc gần trùng"],
            ["TypeOfSteel_A300", "TypeOfSteel_A400", "−1,0000", "2 biến bù one-hot"],
            ["X_Minimum", "X_Maximum", "+0,9883", "Tọa độ biên ngang"],
            ["Pixels_Areas", "Sum_of_Luminosity", "+0,9790", "Tổng sáng tỉ lệ diện tích"],
            ["Pixels_Areas", "X_Perimeter", "+0,9666", "Vùng lớn → chu vi lớn"],
            ["X_Perimeter", "Sum_of_Luminosity", "+0,9130", "Chu vi X & tổng sáng"],
            ["X_Perimeter", "Y_Perimeter", "+0,9124", "Chu vi hai chiều"],
        ],
        [1.55, 1.60, 0.90, 1.63], font_size=10.5
    )
    _add_bullets(s4, 6.90, 4.38, 5.68, 2.35, [
        ("Chống rò rỉ", "Bọc StandardScaler vào sklearn Pipeline trong StratifiedKFold(n_splits=5, random_state=42)."),
        ("Chuẩn mực", "Các mô hình nhạy khoảng cách (SVM, k-NN, Logistic) không đọc thống kê tập test."),
    ], font_size=12.5, space_after=8)

    # --- SLIDE 5: SO SÁNH 4 HỌ MÔ HÌNH ---
    s5 = prs.slides.add_slide(blank)
    _add_header_footer(s5, "PHẦN B • ĐÁNH GIÁ 4 HỌ THUẬT TOÁN (5-FOLD CV)", "So sánh Hiệu năng Toàn diện trên 5 Độ đo & Thời gian Huấn luyện", 5)
    _add_card(s5, 0.55, 1.30, 6.45, 5.55)
    _add_table(s5, 0.72, 1.48, 6.12, 2.50,
        ["Thuật toán", "Accuracy", "Macro F1", "Micro F1", "Fit (s)"],
        [
            ["SVM (RBF Kernel)", "0,7692 ± 0,0221", "0,7876 ± 0,0256", "0,7692", "0,157"],
            ["Random Forest", "0,7651 ± 0,0054", "0,7843 ± 0,0132", "0,7651", "0,894"],
            ["k-NN (k=5, dist)", "0,7424 ± 0,0112", "0,7546 ± 0,0149", "0,7424", "0,008"],
            ["Logistic Reg.", "0,7161 ± 0,0107", "0,7157 ± 0,0197", "0,7161", "0,159"],
        ],
        [1.82, 1.25, 1.25, 0.95, 0.85], font_size=11
    )
    _add_bullets(s5, 0.75, 4.18, 6.05, 2.50, [
        ("Mô hình phi tuyến thắng thế", "SVM (RBF) và Random Forest dẫn đầu (~78,8% & ~78,4% Macro F1), bỏ xa Logistic Regression tuyến tính (71,6%)."),
        ("Độ ổn định cao nhất", "Random Forest có độ lệch chuẩn Accuracy thấp nhất (±0,0054) nhờ cơ chế Bagging 100 cây."),
        ("Tốc độ nhanh nhất", "k-NN chỉ tốn 0,008s fit vì là học lười (lazy learner), nhưng suy luận chậm hơn Logistic."),
    ], font_size=12.5, space_after=8)
    _add_card(s5, 7.18, 1.30, 5.60, 5.55)
    _add_image_fit(s5, IMG_DIR / "Hinh_08_SoSanh_HieuNang_PhanLop.png", 7.32, 1.50, 5.32, 5.15, "Hình 8: Biểu đồ so sánh 4 họ mô hình qua 5-Fold CV")

    # --- SLIDE 6: VALIDATION CURVE ---
    s6 = prs.slides.add_slide(blank)
    _add_header_footer(s6, "PHẦN B • ĐƯỜNG CONG KIỂM CHỨNG", "Phân tích Bias–Variance theo Độ sâu Cây max_depth (Random Forest)", 6)
    _add_card(s6, 0.55, 1.30, 7.25, 5.55)
    _add_image_fit(s6, IMG_DIR / "Hinh_09_Validation_Curve_RF.png", 0.72, 1.45, 6.90, 5.25, "Hình 9: Đường cong Training vs Validation Macro F1 theo max_depth")
    _add_card(s6, 7.98, 1.30, 4.80, 5.55)
    _add_bullets(s6, 8.18, 1.50, 4.42, 5.15, [
        ("Vùng Dưới khớp (depth ≤ 6)", "Cả Train (0,7467) và Val (0,6673) đều thấp → mô hình quá đơn giản (High Bias)."),
        ("Điểm Tối ưu (depth = 12)", "Val F1 đạt 0,7843 ± 0,0132, cân bằng độ phức tạp cây và khả năng tổng quát."),
        ("Vùng Quá khớp (depth ≥ 14)", "Train chạm 1,0000 tại depth=20, trong khi Val bão hòa quanh 0,793–0,797 (khoảng cách ~20,7 điểm % — High Variance)."),
        ("Kết luận chỉnh tham số", "Chọn max_depth=12 giúp giữ cấu trúc cây gọn, tránh ghi nhớ nhiễu."),
    ], font_size=13, space_after=10)

    # --- SLIDE 7: CÂU HỎI NGHIÊN CỨU 1 ---
    s7 = prs.slides.add_slide(blank)
    _add_header_footer(s7, "PHẦN B • CÂU HỎI NGHIÊN CỨU RIÊNG 1 (ĐỀ N04)", "Mất cân bằng Lớp, Macro vs Micro F1 & Cân bằng Trọng số", 7)
    _add_card(s7, 0.55, 1.30, 5.75, 5.55)
    _add_image_fit(s7, IMG_DIR / "Hinh_11_Confusion_Matrix_RF.png", 0.70, 1.45, 5.45, 5.25, "Hình 11: Ma trận nhầm lẫn RF chuẩn (5-Fold OOF)")
    _add_card(s7, 6.48, 1.30, 6.30, 5.55)
    _add_table(s7, 6.66, 1.45, 5.94, 2.35,
        ["Lớp lỗi (n mẫu)", "Recall Chuẩn", "Recall Balanced", "F1 Balanced"],
        [
            ["Pastry (158)", "47,47%", "77,22% (+29,75%)", "0,6321"],
            ["Dirtiness (55)", "74,55%", "85,45% (+10,90%)", "0,8545"],
            ["Stains (72)", "90,28%", "91,67% (+1,39%)", "0,9167"],
            ["Other_Faults (673)", "76,23%", "58,54% (−17,69%)", "0,6667"],
        ],
        [1.82, 1.25, 1.62, 1.25], font_size=11
    )
    _add_bullets(s7, 6.66, 3.95, 5.94, 2.75, [
        ("Không bỏ quên lớp hiếm hoàn toàn", "Stains vẫn đạt Recall 90,28%, nhưng Pastry tụt xuống 47,47% do nhầm sang Other_Faults & Bumps."),
        ("Macro F1 vs Micro F1", "Micro F1 = Accuracy (0,7651) bị kéo bởi lớp đa số; Macro F1 (0,7843) tính bình quân 7 lớp bằng nhau."),
        ("Tác động class_weight='balanced'", "Nâng OOF Macro F1 từ 0,7850 → 0,8005, bảo vệ mạnh các lớp thiểu số."),
    ], font_size=12.5, space_after=8)

    # --- SLIDE 8: GOM CỤM & CÂU HỎI 2 ---
    s8 = prs.slides.add_slide(blank)
    _add_header_footer(s8, "PHẦN B • GOM CỤM & CÂU HỎI NGHIÊN CỨU RIÊNG 2", "7 Loại Khuyết tật có Tự tách Cụm trong Không gian Đặc trưng không?", 8)
    _add_card(s8, 0.55, 1.30, 5.75, 5.55)
    _add_image_fit(s8, IMG_DIR / "Hinh_10_Clustering_Elbow_Silhouette.png", 0.70, 1.45, 5.45, 2.75, "Hình 10: Elbow K-Means & Silhouette (tối ưu hình học tại k=2: ~0,303)")
    _add_bullets(s8, 0.72, 4.35, 5.40, 2.35, [
        ("Chỉ số đối chiếu nhãn thật (k=7)", "ARI = 0,1611 | NMI = 0,3018 (rất thấp trên thang [0, 1])."),
        ("Kết luận dứt khoát", "KHÔNG tự tách thành 7 cụm riêng: Cụm 4 & Cụm 6 trộn lẫn Bumps, Other_Faults, Pastry và Z_Scratch."),
        ("Ngoại lệ cục bộ", "Chỉ K_Scratch (325/391) & Stains (71/72) gom khá tập trung → Bắt buộc dùng học có giám sát."),
    ], font_size=12.5, space_after=8)
    _add_card(s8, 6.48, 1.30, 6.30, 5.55)
    _add_image_fit(s8, IMG_DIR / "Hinh_12_PCA2D_Clusters_vs_TrueLabels.png", 6.62, 1.45, 6.02, 5.25, "Hình 12: Chiếu PCA 2D — Nhãn thật (trái) vs Cụm K-Means k=7 (phải)")

    # --- SLIDE 9: KIẾN TRÚC CODEBASE & TÀI LIỆU ---
    s9 = prs.slides.add_slide(blank)
    _add_header_footer(s9, "PHẦN C & CODEBASE • TÁI LẬP KẾT QUẢ & TÀI LIỆU CHUYÊN NGÀNH", "Cấu trúc Mã nguồn ma_nguon/ và 4 Tài liệu Nền tảng", 9)
    _add_card(s9, 0.55, 1.30, 6.10, 5.55)
    _add_bullets(s9, 0.78, 1.48, 5.65, 5.20, [
        ("chay_toan_bo.py (L20–L44)", "Điều phối tự động Phần A → Phần B, đảm bảo chạy một lệnh tái lập toàn bộ 13 CSV và 12 PNG."),
        ("phan_A_kham_pha.py (L57–L230)", "Tải steel-plates-fault v3, gộp 7 cột one-hot (L60–L75), kiểm kê 27 cột (L92), ANOVA F-test (L200) & vẽ Hình 1–6."),
        ("phan_B_mo_hinh.py (L96–L470)", "Ma trận tương quan (L96), Pipeline CV5 4 họ mô hình (L141–L194), Validation Curve (L229), K-Means & Ward k=2..10 (L274), Câu hỏi 1 & 2 (L355, L406)."),
        ("Notebook tương tác", "HocMay_BTN_Nhom11_SteelPlatesFault.ipynb đồng bộ kết quả chạy."),
    ], font_size=13, space_after=10)
    _add_card(s9, 6.85, 1.30, 5.93, 5.55)
    _add_bullets(s9, 7.08, 1.48, 5.50, 5.20, [
        ("[1] Buscema et al. (2010)", "IEEE NAFIPS — Công trình gốc công bố bộ dữ liệu cảm biến cán thép Semeion."),
        ("[2] Pedregosa et al. (2011)", "JMLR — Chuẩn Pipeline & StratifiedKFold chống rò rỉ dữ liệu trong scikit-learn."),
        ("[3] He & Garcia (2009)", "IEEE TKDE — Cơ sở lý thuyết học từ dữ liệu mất cân bằng, Macro/Micro F1 và class_weight."),
        ("[4] Vũ Hữu Tiệp (2020)", "Machine Learning cơ bản — Toán học gom cụm K-Means, Ward & Silhouette."),
        ("Khai báo công cụ AI", "Gemini & Claude hỗ trợ cấu trúc biểu đồ và chuẩn hóa Word; toàn bộ mã nguồn và số liệu được nhóm chạy và kiểm chứng trực tiếp."),
    ], font_size=12.5, space_after=9)

    # --- SLIDE 10: KẾT LUẬN & PHÂN CÔNG ---
    s10 = prs.slides.add_slide(blank)
    _add_header_footer(s10, "PHẦN E • KẾT LUẬN & TỔ CHỨC NHÓM", "Tổng kết Thực nghiệm N04 & Phân công Bàn giao Nhóm 11", 10)
    _add_card(s10, 0.55, 1.30, 12.23, 2.25, fill_color=ACCENT_BG, border_color=BLUE)
    _add_bullets(s10, 0.78, 1.45, 11.75, 1.95, [
        ("Kết luận Phân lớp", "SVM (RBF) đạt Macro F1 0,7876 ± 0,0256; Random Forest đạt 0,7843 ± 0,0132 và bứt phá lên 0,8005 khi bật class_weight='balanced' (Recall Pastry +29,75 điểm %)."),
        ("Kết luận Gom cụm", "7 loại khuyết tật KHÔNG tự tách cụm không giám sát (ARI = 0,1611, NMI = 0,3018) → Bắt buộc sử dụng học có giám sát phi tuyến."),
        ("Đóng gói Chuẩn mực", "Gói nộp HocMay_BTN_Nhom11_15DHTH07.zip sạch sẽ, đầy đủ mã nguồn, báo cáo, biên bản họp 3 buổi và tuân thủ tách riêng phiếu đánh giá chéo."),
    ], font_size=13, space_after=8)
    _add_card(s10, 0.55, 3.75, 12.23, 3.10)
    _add_table(s10, 0.78, 3.92, 11.77, 2.35,
        ["Thành viên (MSSV)", "Vai trò", "Nhiệm vụ kỹ thuật & báo cáo bàn giao", "Phiếu đánh giá chéo"],
        [
            ["Nguyễn Công Khoa (2001240204)", "Nhóm trưởng", "Điều phối, ANOVA F-test & Scatter 2D, 4 mô hình CV5, Câu hỏi 1, chủ trì báo cáo", "Nộp kín riêng cá nhân"],
            ["Nguyễn Minh Tâm (2001240423)", "Thành viên", "Kiểm kê 27 cột, 3 biểu đồ EDA, Validation Curve, Câu hỏi 2 (ARI/NMI), đóng gói", "Nộp kín riêng cá nhân"],
            ["Tạ Nguyễn Nhật Tiến (2033211322)", "Thành viên", "Bar Chart 7 lớp, Violin Plot, tương quan |r|>0,90, gom cụm k=2..10, Tài liệu Phần C", "Nộp kín riêng cá nhân"],
        ],
        [3.15, 1.45, 5.25, 1.92], font_size=11.5
    )

    prs.save(str(OUT_PPTX))
    print(f"Đã tạo thành công {OUT_PPTX} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build_slides()
