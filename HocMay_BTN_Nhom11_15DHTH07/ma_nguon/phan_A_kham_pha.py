import os
import sys

# Đảm bảo in tiếng Việt chuẩn UTF-8 trên Windows console
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.datasets import fetch_openml
from sklearn.feature_selection import f_classif

# 1. Cố định hạt giống ngẫu nhiên và tạo thư mục lưu kết quả
RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)
os.makedirs("hinh_anh", exist_ok=True)
os.makedirs("ket_qua", exist_ok=True)

# Thiết lập font chữ và giao diện đồ thị hỗ trợ tiếng Việt
plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.figsize"] = (10, 6)
plt.rcParams["font.size"] = 11
sns.set_theme(style="whitegrid", font="Segoe UI")

# ==============================================================================
# MỤC A.1: TẢI DỮ LIỆU VÀ ĐỐI CHIẾU KÍCH THƯỚC VỚI ĐỀ TÀI
# ==============================================================================
print("=== 1. TẢI DỮ LIỆU TỪ OPENML ===")
d = fetch_openml("steel-plates-fault", version=3, as_frame=True, parser="auto")
X_raw, y_raw = d.data, d.target

print(f"Kích thước gốc tải về từ OpenML: X_raw = {X_raw.shape}, y_raw = {y_raw.shape}")
print("\n--- Nội dung d.DESCR (2000 ký tự đầu) ---")
print(d.DESCR[:2000])

# Lưu ý kỹ thuật quan trọng của version=3 trên OpenML:
# OpenML version 3 có thể đặt tên cột là V1..V33 hoặc tên tiếng Anh, 
# hoặc để cột target là 1 lớp nhị phân và 6 lớp còn lại nằm trong X_raw.
feature_names_27 = [
    "X_Minimum", "X_Maximum", "Y_Minimum", "Y_Maximum", "Pixels_Areas",
    "X_Perimeter", "Y_Perimeter", "Sum_of_Luminosity", "Minimum_of_Luminosity",
    "Maximum_of_Luminosity", "Length_of_Conveyer", "TypeOfSteel_A300",
    "TypeOfSteel_A400", "Steel_Plate_Thickness", "Edges_Index", "Empty_Index",
    "Square_Index", "Outside_X_Index", "Edges_X_Index", "Edges_Y_Index",
    "Outside_Global_Index", "LogOfAreas", "Log_X_Index", "Log_Y_Index",
    "Orientation_Index", "Luminosity_Index", "SigmoidOfAreas"
]
fault_names_7 = [
    "Pastry", "Z_Scratch", "K_Scatch", "Stains", "Dirtiness", "Bumps", "Other_Faults"
]

df_all = pd.concat([X_raw, y_raw], axis=1)

# Nếu dữ liệu có 34 cột (27 đặc trưng + 7 cột One-Hot của 7 loại lỗi)
if df_all.shape[1] == 34:
    X = df_all.iloc[:, :27].copy().astype(float)
    X.columns = feature_names_27
    
    fault_df = df_all.iloc[:, 27:34].copy().astype(int)
    fault_df.columns = fault_names_7
    # Chuyển 7 cột One-Hot về 1 cột nhãn đa lớp duy nhất (7 lớp)
    y = fault_df.idxmax(axis=1)
    y.name = "Fault_Type"
else:
    # Trường hợp đã tách sẵn 27 cột đặc trưng và 1 cột nhãn 7 lớp
    X = X_raw.copy().astype(float)
    if list(X.columns)[:2] == ["V1", "V2"]:
        X.columns = feature_names_27
    y = y_raw.copy().astype(str)
    y.name = "Fault_Type"

print("\n=== ĐỐI CHIẾU SAU KHI CHUẨN HÓA CẤU TRÚC ===")
print(f"Kích thước ma trận đặc trưng X : {X.shape} (Đề bài ghi: 1.941 x 27)")
print(f"Số lượng lớp trong nhãn y      : {y.nunique()} lớp (Đề bài ghi: 7 lớp)")
print("\nSố lượng và tỉ lệ từng lớp khuyết tật:")
phan_bo_lop = pd.DataFrame({
    "So_luong_mau": y.value_counts(),
    "Ti_le (%)": (y.value_counts(normalize=True) * 100).round(2)
})
print(phan_bo_lop)
phan_bo_lop.to_csv("ket_qua/A_phan_bo_7_lop.csv")

# ==============================================================================
# MỤC A.2: BẢNG KIỂM KÊ CHẤT LƯỢNG DỮ LIỆU (27 CỘT)
# ==============================================================================
print("\n=== 2. LẬP BẢNG KIỂM KÊ CHẤT LƯỢNG DỮ LIỆU ===")
bang_kiem_ke = pd.DataFrame({
    "STT": range(1, len(X.columns) + 1),
    "Ten_cot": X.columns,
    "Kieu_du_lieu": X.dtypes.values,
    "So_o_khuyet": X.isnull().sum().values,
    "Ti_le_khuyet (%)": (X.isnull().mean().values * 100).round(2),
    "So_gia_tri_khac_nhau": X.nunique().values,
    "Min": X.min().values.round(4),
    "Max": X.max().values.round(4),
    "Mean": X.mean().values.round(4),
    "Median": X.median().values.round(4),
    "Std": X.std().values.round(4)
})
bang_kiem_ke.to_csv("ket_qua/A_bang_kiem_ke_27_cot.csv", index=False)
print(bang_kiem_ke.to_string(index=False))
print(f"\nTổng số dòng bị khuyết (NaN)         : {X.isnull().any(axis=1).sum()}")
print(f"Tổng số bản ghi trùng lặp hoàn toàn : {X.duplicated().sum()}")

# ==============================================================================
# MỤC A.3: VẼ 6 BIỂU ĐỒ KHÁM PHÁ DỮ LIỆU KHÁC LOẠI NHAU
# ==============================================================================
df_plot = X.copy()
df_plot["Fault_Type"] = y.values
order_classes = y.value_counts().index.tolist()

# --- HÌNH 1 (Bar Chart): Phân bố số lượng và tỉ lệ 7 lớp khuyết tật ---
plt.figure(figsize=(10, 6))
ax = sns.countplot(
    data=df_plot, x="Fault_Type", order=order_classes,
    hue="Fault_Type", palette="viridis", legend=False
)
for p in ax.patches:
    count = int(p.get_height())
    pct = 100 * count / len(df_plot)
    ax.annotate(f"{count}\n({pct:.1f}%)",
                (p.get_x() + p.get_width() / 2., p.get_height()),
                ha="center", va="bottom", fontsize=10, fontweight="bold")
plt.ylim(0, 780)
plt.title("Hình 1: Phân bố số lượng và tỉ lệ 7 loại khuyết tật trên tấm thép (Bar Chart)", fontweight="bold")
plt.xlabel("Loại khuyết tật (Fault Type)")
plt.ylabel("Số lượng mẫu (tấm thép)")
plt.tight_layout()
plt.savefig("hinh_anh/Hinh_01_BarChart_PhanBoLop.png", dpi=300)
plt.close()

# --- HÌNH 2 (Histogram + KDE): So sánh phân bố Pixels_Areas và LogOfAreas ---
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.histplot(df_plot["Pixels_Areas"], bins=40, kde=True, color="crimson", ax=axes[0])
axes[0].set_title("Phân bố gốc của diện tích lỗi (Pixels_Areas)", fontweight="bold")
axes[0].set_xlabel("Diện tích vùng khuyết tật (số điểm ảnh - pixels)")
axes[0].set_ylabel("Tần suất (số mẫu)")

sns.histplot(df_plot["LogOfAreas"], bins=40, kde=True, color="teal", ax=axes[1])
axes[1].set_title("Phân bố sau biến đổi Log10 (LogOfAreas)", fontweight="bold")
axes[1].set_xlabel("Log10 của diện tích (log10(pixels))")
axes[1].set_ylabel("Tần suất (số mẫu)")
fig.suptitle("Hình 2: Biểu đồ tần suất và mật độ (Histogram & KDE) của diện tích khuyết tật", fontweight="bold")
plt.tight_layout()
plt.savefig("hinh_anh/Hinh_02_HistKDE_DienTich.png", dpi=300)
plt.close()

# --- HÌNH 3 (Boxplot): Độ dày tấm thép theo 7 loại khuyết tật ---
plt.figure(figsize=(11, 6))
sns.boxplot(
    data=df_plot, x="Fault_Type", y="Steel_Plate_Thickness",
    order=order_classes, hue="Fault_Type", palette="Set2", legend=False
)
plt.title("Hình 3: Biểu đồ hộp (Boxplot) phân bố độ dày tấm thép theo loại khuyết tật", fontweight="bold")
plt.xlabel("Loại khuyết tật (Fault Type)")
plt.ylabel("Độ dày tấm thép (mm)")
plt.tight_layout()
plt.savefig("hinh_anh/Hinh_03_Boxplot_DoDayThep.png", dpi=300)
plt.close()

# --- HÌNH 4 (Violin Plot): Chỉ số hướng (Orientation_Index) theo 7 loại khuyết tật ---
plt.figure(figsize=(11, 6))
sns.violinplot(
    data=df_plot, x="Fault_Type", y="Orientation_Index",
    order=order_classes, hue="Fault_Type", palette="coolwarm", inner="quartile", legend=False
)
plt.axhline(0, color="black", linestyle="--", linewidth=1, label="Ngưỡng vuông cân (0.0)")
plt.title("Hình 4: Biểu đồ đàn vĩ cầm (Violin Plot) của chỉ số định hướng theo loại khuyết tật", fontweight="bold")
plt.xlabel("Loại khuyết tật (Fault Type)")
plt.ylabel("Chỉ số định hướng Orientation_Index (tỉ lệ [-1, 1])")
plt.legend(loc="lower right")
plt.tight_layout()
plt.savefig("hinh_anh/Hinh_04_ViolinPlot_Orientation.png", dpi=300)
plt.close()

# --- HÌNH 5 (Stacked Bar Chart 100%): Tỉ lệ mác thép A300 và A400 trong từng loại lỗi ---
df_plot["Steel_Grade"] = np.where(df_plot["TypeOfSteel_A300"] == 1, "Thép A300", "Thép A400")
ct = pd.crosstab(df_plot["Fault_Type"], df_plot["Steel_Grade"], normalize="index") * 100
ct = ct.loc[order_classes]

ax = ct.plot(kind="bar", stacked=True, figsize=(10, 6), color=["#3498db", "#e67e22"], width=0.65)
for c in ax.containers:
    ax.bar_label(c, fmt="%.1f%%", label_type="center", color="white", fontweight="bold", fontsize=9)
plt.title("Hình 5: Biểu đồ cột chồng (Stacked Bar) tỉ lệ mác thép A300 và A400 theo từng loại lỗi", fontweight="bold")
plt.xlabel("Loại khuyết tật (Fault Type)")
plt.ylabel("Tỉ lệ phần trăm (%)")
plt.xticks(rotation=0)
plt.legend(title="Mác thép", loc="upper right")
plt.tight_layout()
plt.savefig("hinh_anh/Hinh_05_StackedBar_MacThep.png", dpi=300)
plt.close()

# --- HÌNH 6 (Scatter Plot 2D - BẮT BUỘC): Chọn 2 đặc trưng tốt nhất và vẽ phân tán ---
# Tính điểm ANOVA F-value cho toàn bộ 27 đặc trưng
f_vals, p_vals = f_classif(X, y)
bang_f_score = pd.DataFrame({
    "Dac_trung": X.columns,
    "ANOVA_F_Score": f_vals.round(2),
    "p_value": p_vals
}).sort_values(by="ANOVA_F_Score", ascending=False)
bang_f_score.to_csv("ket_qua/A_xep_hang_ANOVA_F.csv", index=False)
print("\n=== 3. TOP 5 ĐẶC TRƯNG PHÂN BIỆT LỚP TỐT NHẤT (THEO ANOVA F-TEST) ===")
print(bang_f_score.head(5).to_string(index=False))

# Lưu ý: LogOfAreas và Log_X_Index đều đứng đầu nhưng cùng nhóm kích thước logarit.
# Để trực quan hóa tách lớp rõ nhất trên mặt phẳng 2D, ta vẽ Log_X_Index (chiều ngang vùng lỗi)
# kết hợp với LogOfAreas (hoặc Steel_Plate_Thickness / Orientation_Index).
# Dưới đây vẽ cặp có F-score cao nhất đại diện cho kích thước và hình học: Log_X_Index & LogOfAreas (kèm bản đối chiếu).
feat_x = "Log_X_Index"
feat_y = "Orientation_Index"

plt.figure(figsize=(11, 7))
sns.scatterplot(
    data=df_plot, x=feat_x, y=feat_y,
    hue="Fault_Type", style="Fault_Type", hue_order=order_classes,
    palette="tab10", s=65, alpha=0.8
)
plt.title(f"Hình 6: Biểu đồ phân tán 2D (Scatter Plot) giữa {feat_x} và {feat_y} theo 7 lớp", fontweight="bold")
plt.xlabel("Log10 chiều rộng vùng lỗi - Log_X_Index (log10(pixels))")
plt.ylabel("Chỉ số định hướng hình học - Orientation_Index (tỉ lệ [-1, 1])")
plt.legend(title="Loại khuyết tật", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig("hinh_anh/Hinh_06_Scatter2D_PhanTachLop.png", dpi=300)
plt.close()

print("\nHoàn tất Phần A! Toàn bộ bảng biểu đã lưu vào 'ket_qua/' và 6 biểu đồ lưu vào 'hinh_anh/'.")