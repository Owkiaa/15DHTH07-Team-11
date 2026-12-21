"""
Tạo ảnh Wireframe tổng quan kiến trúc 6 màn hình Web App DA-04 (theo Hướng dẫn 07b).
Lưu ra: app/screenshots/wireframe_6_man_hinh.png và results/hinh/00_wireframe_6_man_hinh.png
"""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_APP = BASE_DIR / "app" / "screenshots" / "wireframe_6_man_hinh.png"
OUT_RES = BASE_DIR / "results" / "hinh" / "00_wireframe_6_man_hinh.png"


def draw_panel(ax, title, api_label, blocks, accent="#2563eb"):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.8)
    ax.axis("off")

    frame = patches.FancyBboxPatch(
        (0.12, 0.12), 9.76, 6.56,
        boxstyle="round,pad=0.05,rounding_size=0.2",
        linewidth=1.5, edgecolor="#334155", facecolor="#f8fafc",
    )
    ax.add_patch(frame)

    # Header 2 dòng gọn gàng: Dòng 1 tên màn hình, Dòng 2 API endpoint
    hdr = patches.FancyBboxPatch(
        (0.18, 5.55), 9.64, 1.08,
        boxstyle="round,pad=0.02,rounding_size=0.14",
        linewidth=0, facecolor="#0f172a",
    )
    ax.add_patch(hdr)
    ax.text(0.4, 6.26, title, fontsize=9.8, fontweight="bold", color="#f8fafc", va="center")
    ax.text(0.4, 5.82, f"API: {api_label}", fontsize=7.6, color="#38bdf8", va="center", fontweight="bold")

    for x, y, w, h, lbl, fill in blocks:
        box = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.1",
            linewidth=1.0, edgecolor=accent, facecolor=fill,
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h / 2, lbl, fontsize=7.4, ha="center", va="center", color="#0f172a")


def tao_wireframe():
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, axes = plt.subplots(2, 3, figsize=(16.5, 9.6), dpi=220)
    fig.patch.set_facecolor("#ffffff")

    panels = [
        (
            "Màn hình 1: Tổng quan Dữ liệu (400x24)",
            "GET /api/thong_ke, /api/mau",
            "#1d4ed8",
            [
                (0.32, 4.68, 9.36, 0.68, "[4 KPI] 400 mẫu | 24 thuộc tính | 1.012 ô khuyết | 0 trùng lặp", "#dbeafe"),
                (0.32, 3.85, 9.36, 0.72, "[Workflow 5 Bước] Nạp thô -> Stratified CV (50) -> 3 Nhánh Điền\n-> Chuẩn hóa & PCA -> Đánh giá kNN + 8 Baselines", "#e0f2fe"),
                (0.32, 1.88, 4.55, 1.85, "[Chart 1a] Phân bố Lớp\nCKD (250) vs Not CKD (150)", "#eff6ff"),
                (5.13, 1.88, 4.55, 1.85, "[Chart 1b] Tần suất Khuyết\n24 Cột Xét nghiệm", "#eff6ff"),
                (0.32, 0.30, 9.36, 1.45, "[2 Bảng Chi tiết]\n1. Mô tả 24 cột (Min / Median / Mean / Std / Mode)\n2. 5 BN thực tế + Nút 'Sử dụng mẫu này'", "#f1f5f9"),
            ],
        ),
        (
            "Màn hình 2: Chẩn đoán Lâm sàng",
            "POST /api/du_doan",
            "#0f766e",
            [
                (0.32, 4.68, 9.36, 0.68, "[Thanh Chọn] BN Mẫu | 4 Mô hình | [Tải] [Xóa '?'] [Phân tích]", "#ccfbf1"),
                (0.32, 0.30, 4.8, 4.25, "[Form Nhập Đủ 24 Chỉ số]\n11 Biến số (age..rc)\n+ 13 Hạng mục (sg..ane)\n(Để trống = '?'\nTự nội suy Z-score KNN)", "#f0fdfa"),
                (5.32, 2.40, 4.36, 2.15, "[Kết quả & Cảnh báo]\nXác suất CKD / Not CKD\nĐộ trễ (ms) + Số ô đã điền\nCảnh báo Hemo, SC, Al", "#ecfdf5"),
                (5.32, 0.30, 4.36, 1.95, "[Đối chiếu 4 Mô hình]\nMajority | kNN 24D |\nSklearn | kNN+PCA k=5", "#e2e8f0"),
            ],
        ),
        (
            "Màn hình 3: Huấn luyện & Kiểm thử CV",
            "POST /api/train, /train/stop, GET /status",
            "#7c3aed",
            [
                (0.32, 2.65, 4.45, 2.72, "[Tham số Pipeline CV]\nK láng giềng | Trọng số\nNhánh điền (KNN/Med/Iter)\nk PCA | [Bắt đầu] [Dừng]", "#f3e8ff"),
                (0.32, 0.30, 4.45, 2.20, "[Progress & Live Log]\nTiến độ % theo Fold CV\nNhật ký thời gian thực", "#faf5ff"),
                (4.98, 3.22, 4.70, 2.15, "[6 KPI Out-of-Fold]\nAccuracy, F1, Precision,\nRecall, ROC-AUC, Thời gian", "#ede9fe"),
                (4.98, 0.30, 4.70, 2.75, "[Ma trận Nhầm lẫn + P/R/F1]\nConfusion Matrix 2x2\nBảng Precision/Recall/F1\ncho từng lớp", "#f1f5f9"),
            ],
        ),
        (
            "Màn hình 4: Khám phá Giảm chiều PCA",
            "GET /api/pca?k=..., /api/goc_chinh",
            "#0284c7",
            [
                (0.32, 4.65, 9.36, 0.72, "[Thanh trượt k = 1..24]\nBadges: PC1 (%) | PC2 (%) | Phương sai Tích lũy k (%)", "#e0f2fe"),
                (0.32, 2.52, 4.55, 2.00, "[Scree Plot 24 PC]\nPhương sai riêng & tích lũy\nVạch đứt nét tại k", "#f0f9ff"),
                (5.13, 2.52, 4.55, 2.00, "[Perf Curve k=2..24]\nF1-Score 3 nhánh (50 CV)\nVạch đứt nét tại k", "#f0f9ff"),
                (0.32, 0.30, 4.55, 2.08, "[2D Scatter PC1 vs PC2]\n400 bệnh nhân\nTooltip ID, Hemo, SC, Khuyết", "#ecfeff"),
                (5.13, 0.30, 4.55, 2.08, "[2 Bảng Phân tích]\nHệ số Loadings |PC1|\nBảng Góc chính k=1..10", "#f1f5f9"),
            ],
        ),
        (
            "Màn hình 5: Tổng kết & Xuất CSV",
            "GET /api/results, /api/download_csv",
            "#059669",
            [
                (0.32, 2.55, 4.55, 2.82, "[Line + Dải ± Std]\nF1 theo k (3 Nhánh)\nDải sai lệch chuẩn 50 CV", "#d1fae5"),
                (5.13, 2.55, 4.55, 2.82, "[Bar Ngang + Error Bars]\n8 Mô hình Đối chiếu\nF1 Mean ± Std Whiskers", "#ecfdf5"),
                (0.32, 0.30, 9.36, 2.10, "[Bảng 8 Baselines Sắp xếp ↑↓ + Xuất CSV]\nAccuracy, F1, Recall, Precision, Wilcoxon p-value\n[Dropdown chọn CSV] + [Tải CSV]", "#f1f5f9"),
            ],
        ),
        (
            "Màn hình 6: Đặc thù Ô khuyết DA-04",
            "GET /api/dac_thu, POST /mo_phong_xoa_them",
            "#be123c",
            [
                (0.32, 2.95, 9.36, 2.42, "[Canvas Heatmap 400 x 24 + Lọc >= 5 ô khuyết (MNAR)]\nTrục Y: 24 Chỉ số | Trục X: ID #0..#399\nLọc 96 ca khuyết nhiều", "#ffe4e6"),
                (0.32, 0.30, 4.45, 2.48, "[Slider Xóa 0%..30% (158 Ca)]\nChọn KNN / Median\nGóc PCA, NRMSE (σ),\nTỉ lệ sai HM, Số ô xóa", "#fff1f2"),
                (4.98, 0.30, 4.70, 2.48, "[Canvas 3 Khung PCA k=2]\nBỏ dòng vs Trung vị vs KNN\nGóc chính (35.5° / 29.1°)", "#f1f5f9"),
            ],
        ),
    ]

    for ax, (title, api_lbl, accent, blocks) in zip(axes.flat, panels):
        draw_panel(ax, title, api_lbl, blocks, accent)

    fig.suptitle(
        "WIREFRAME KIẾN TRÚC 6 MÀN HÌNH — WEB APP HỖ TRỢ CHẨN ĐOÁN BỆNH THẬN MẠN (DA-04, NHÓM 11)",
        fontsize=13.5, fontweight="bold", color="#0f172a", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    OUT_APP.parent.mkdir(parents=True, exist_ok=True)
    OUT_RES.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(OUT_APP, dpi=220)
    plt.savefig(OUT_RES, dpi=220)
    plt.close()
    print("Saved updated wireframe to:", OUT_APP)


if __name__ == "__main__":
    tao_wireframe()
