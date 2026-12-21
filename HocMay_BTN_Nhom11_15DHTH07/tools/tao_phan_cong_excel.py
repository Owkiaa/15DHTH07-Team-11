import os
import sys
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(PROJECT_ROOT)

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Phan_Cong_Chi_Tiet"

# Màu sắc chủ đạo (Navy Blue & Slate)
HEADER_FILL = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
SUBHEADER_FILL = PatternFill(start_color="DCE6F1", end_color="DCE6F1", fill_type="solid")
ZEBRA_FILL = PatternFill(start_color="F2F5F9", end_color="F2F5F9", fill_type="solid")
STATUS_DONE_FILL = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")

TITLE_FONT = Font(name="Segoe UI", size=15, bold=True, color="1F497D")
SUBTITLE_FONT = Font(name="Segoe UI", size=11, italic=True, color="595959")
HEADER_FONT = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
BOLD_FONT = Font(name="Segoe UI", size=10, bold=True)
REGULAR_FONT = Font(name="Segoe UI", size=10)
DONE_FONT = Font(name="Segoe UI", size=10, bold=True, color="276A3C")

THIN_BORDER = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9')
)

# Header Tiêu đề
ws.merge_cells("A1:I1")
ws["A1"] = "BẢNG PHÂN CÔNG VÀ THEO DÕI TIẾN ĐỘ CÔNG VIỆC BÀI TẬP NHÓM"
ws["A1"].font = TITLE_FONT
ws["A1"].alignment = Alignment(horizontal="center", vertical="center")

ws.merge_cells("A2:I2")
ws["A2"] = "Học phần: Học máy · Lớp: 15DHTH07 · Học kỳ 1, Năm học 2026-2027 · Nhóm 11 (Đề tài N04: steel-plates-fault)"
ws["A2"].font = SUBTITLE_FONT
ws["A2"].alignment = Alignment(horizontal="center", vertical="center")

# Danh sách thành viên tóm tắt
ws["A4"] = "Danh sách thành viên Nhóm 11:"
ws["A4"].font = BOLD_FONT
ws["B4"] = "1. Nguyễn Công Khoa (2001240204 - Trưởng nhóm) | 2. Nguyễn Minh Tâm (2001240423) | 3. Tạ Nguyễn Nhật Tiến (2033211322)"
ws["B4"].font = REGULAR_FONT

headers = [
    "STT", "Hạng mục công việc", "Nhiệm vụ cụ thể", 
    "Phụ trách chính", "Phối hợp", "Ngày bắt đầu", 
    "Hạn chót", "Tiến độ", "Kết quả đầu ra"
]

row_num = 6
for col_idx, header in enumerate(headers, 1):
    cell = ws.cell(row=row_num, column=col_idx, value=header)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = THIN_BORDER
ws.row_dimensions[row_num].height = 28

tasks = [
    (1, "Khởi động & Nghiên cứu", "Đọc đề bài N04, tải dữ liệu OpenML v3, đọc d.DESCR, lập kế hoạch nhóm", "Nguyễn Công Khoa", "Cả nhóm", "22/09/2026", "26/09/2026", "100%", "Kế hoạch nhóm, file dữ liệu thô"),
    (2, "Phần A - Kiểm kê dữ liệu", "Viết script kiểm kê 27 cột thuộc tính (missing, type, min, max, mean, std)", "Nguyễn Minh Tâm", "Nguyễn Công Khoa", "27/09/2026", "02/10/2026", "100%", "A_bang_kiem_ke_27_cot.csv"),
    (3, "Phần A - Phân tích lớp", "Khảo sát tần suất 7 lớp, vẽ Bar Chart và phân tích hiện tượng mất cân bằng", "Tạ Nguyễn Nhật Tiến", "Nguyễn Minh Tâm", "27/09/2026", "02/10/2026", "100%", "Hinh_01_BarChart_PhanBoLop.png"),
    (4, "Phần A - Trực quan hóa EDA", "Vẽ 4 biểu đồ EDA: Hist+KDE diện tích, Boxplot độ dày, Violin hướng, Stacked Bar mác thép", "Nguyễn Minh Tâm", "Tạ Nguyễn Nhật Tiến", "03/10/2026", "08/10/2026", "100%", "Hinh 2, 3, 4, 5 (hinh_anh/)"),
    (5, "Phần A - Biểu đồ Scatter 2D", "Tính ANOVA F-test chọn 2 đặc trưng tốt nhất, vẽ biểu đồ phân tán 2D tách lớp (bắt buộc)", "Nguyễn Công Khoa", "Nguyễn Minh Tâm", "03/10/2026", "08/10/2026", "100%", "Hinh_06_Scatter2D_PhanTachLop.png"),
    (6, "Phần B - Tiền xử lý & Tương quan", "Kiểm tra khuyết, phân tích ngoại lai, tính ma trận tương quan và lọc các cặp |r| > 0.90", "Tạ Nguyễn Nhật Tiến", "Nguyễn Công Khoa", "09/10/2026", "14/10/2026", "100%", "B_cac_cap_tuong_quan_tren_09.csv"),
    (7, "Phần B - Mô hình phân lớp", "Xây dựng 4 mô hình (Random Forest, SVM, k-NN, Logistic), kiểm định chéo Stratified 5-Fold", "Nguyễn Công Khoa", "Nguyễn Minh Tâm", "15/10/2026", "22/10/2026", "100%", "B_bang_so_sanh_cac_mo_hinh_cv5.csv"),
    (8, "Phần B - Đường cong kiểm chứng", "Khảo sát max_depth của Random Forest, vẽ Validation Curve chỉ ra Under/Overfitting", "Nguyễn Minh Tâm", "Nguyễn Công Khoa", "23/10/2026", "27/10/2026", "100%", "Hinh_09_Validation_Curve_RF.png"),
    (9, "Phần B - Thuật toán gom cụm", "Thực nghiệm K-Means và Hierarchical (k=2..10), tính Elbow, Silhouette, Davies-Bouldin", "Tạ Nguyễn Nhật Tiến", "Nguyễn Công Khoa", "28/10/2026", "03/11/2026", "100%", "Hinh_10_Clustering_Elbow_Silhouette.png"),
    (10, "Phần B - Trả lời Câu hỏi 1", "Phân tích mất cân bằng lớp, so sánh F1 Macro vs Micro, thử nghiệm class_weight='balanced'", "Nguyễn Công Khoa", "Tạ Nguyễn Nhật Tiến", "04/11/2026", "08/11/2026", "100%", "Hinh_11_Confusion_Matrix_RF.png"),
    (11, "Phần B - Trả lời Câu hỏi 2", "Gom cụm k=7, đối chiếu ma trận chéo với nhãn thật, tính ARI, NMI và vẽ PCA 2D đối chiếu", "Nguyễn Minh Tâm", "Nguyễn Công Khoa", "04/11/2026", "08/11/2026", "100%", "Hinh_12_PCA2D_Clusters_vs_TrueLabels.png"),
    (12, "Phần C - Tổng hợp tài liệu", "Thu thập 4 tài liệu chuyên ngành (gốc Semeion, scikit-learn, He & Garcia, Vũ Hữu Tiệp)", "Tạ Nguyễn Nhật Tiến", "Nguyễn Minh Tâm", "09/11/2026", "12/11/2026", "100%", "Danh mục trích dẫn chuẩn APA/IEEE"),
    (13, "Biên tập Báo cáo (Phần A-E)", "Viết nội dung báo cáo PDF chuẩn 15-20 trang, tích hợp số liệu bảng biểu và phân tích", "Cả nhóm (Khoa chủ trì)", "Cả nhóm", "13/11/2026", "18/11/2026", "100%", "baocao.pdf hoàn chỉnh"),
    (14, "Biên bản họp & Đánh giá", "Lập biên bản 3 buổi họp nhóm, bảng phân công tiến độ và phiếu đánh giá chéo thành viên", "Nguyễn Công Khoa", "Cả nhóm", "18/11/2026", "20/11/2026", "100%", "bien_ban_hop.pdf, phan_cong.xlsx"),
    (15, "Đóng gói & Kiểm tra mã nguồn", "Tạo script chay_toan_bo.py, kiểm tra requirements.txt, đóng gói HocMay_BTN_Nhom11_15DHTH07.zip", "Nguyễn Minh Tâm", "Nguyễn Công Khoa", "19/11/2026", "20/11/2026", "100%", "Gói nộp hoàn chỉnh theo chuẩn")
]

for item in tasks:
    row_num += 1
    ws.row_dimensions[row_num].height = 22
    is_zebra = (row_num % 2 == 1)
    
    for c_idx, val in enumerate(item, 1):
        c = ws.cell(row=row_num, column=c_idx, value=val)
        c.font = REGULAR_FONT
        c.border = THIN_BORDER
        
        if c_idx in [1, 6, 7]:
            c.alignment = Alignment(horizontal="center", vertical="center")
        elif c_idx == 8:
            c.alignment = Alignment(horizontal="center", vertical="center")
            c.font = DONE_FONT
            c.fill = STATUS_DONE_FILL
        else:
            c.alignment = Alignment(horizontal="left", vertical="center")
            
        if is_zebra and c_idx != 8:
            c.fill = ZEBRA_FILL

# Sheet 2: Tổng hợp bàn giao & tiến độ thành viên (không công khai hệ số đánh giá chéo theo quy định bảo mật)
ws2 = wb.create_sheet(title="Tong_Hop_Ban_Giao")
ws2.merge_cells("A1:G1")
ws2["A1"] = "BẢNG TỔNG HỢP HOÀN THÀNH NHIỆM VỤ THÀNH VIÊN NHÓM 11"
ws2["A1"].font = TITLE_FONT
ws2["A1"].alignment = Alignment(horizontal="center", vertical="center")

headers2 = ["STT", "Họ và tên", "MSSV", "Vai trò trong nhóm", "Số hạng mục chủ trì", "Mức độ hoàn thành", "Phiếu đánh giá chéo"]
for col_idx, h in enumerate(headers2, 1):
    c = ws2.cell(row=3, column=col_idx, value=h)
    c.font = HEADER_FONT
    c.fill = HEADER_FILL
    c.alignment = Alignment(horizontal="center", vertical="center")
    c.border = THIN_BORDER
ws2.row_dimensions[3].height = 26

summary_data = [
    (1, "Nguyễn Công Khoa", "2001240204", "Nhóm trưởng", "6 hạng mục", "Hoàn thành 100% đúng hạn", "Nộp kín riêng cá nhân"),
    (2, "Nguyễn Minh Tâm", "2001240423", "Thành viên", "5 hạng mục", "Hoàn thành 100% đúng hạn", "Nộp kín riêng cá nhân"),
    (3, "Tạ Nguyễn Nhật Tiến", "2033211322", "Thành viên", "4 hạng mục", "Hoàn thành 100% đúng hạn", "Nộp kín riêng cá nhân")
]

for r_idx, row_vals in enumerate(summary_data, 4):
    ws2.row_dimensions[r_idx].height = 22
    for c_idx, val in enumerate(row_vals, 1):
        c = ws2.cell(row=r_idx, column=c_idx, value=val)
        c.font = REGULAR_FONT
        c.border = THIN_BORDER
        if c_idx in [1, 3, 5, 6, 7]:
            c.alignment = Alignment(horizontal="center", vertical="center")
        else:
            c.alignment = Alignment(horizontal="left", vertical="center")

# Tự động canh độ rộng cột
for sheet in [ws, ws2]:
    for col in sheet.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            val_str = str(cell.value or "")
            if cell.row in [1, 2]:
                continue
            max_len = max(max_len, len(val_str))
        sheet.column_dimensions[col_letter].width = max(max_len + 4, 12)

ws.column_dimensions["B"].width = 24
ws.column_dimensions["C"].width = 38
ws.column_dimensions["I"].width = 34

wb.save("phan_cong.xlsx")
print("Đã tạo thành công file phan_cong.xlsx chuẩn đẹp!")
