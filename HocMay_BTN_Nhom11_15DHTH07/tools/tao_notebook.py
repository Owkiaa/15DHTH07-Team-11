"""
Script tạo file Jupyter Notebook hoàn chỉnh HocMay_BTN_Nhom11_SteelPlatesFault.ipynb
"""

import os
import json
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(PROJECT_ROOT)

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')

def make_cell(cell_type, source):
    if isinstance(source, str):
        lines = [line + "\n" for line in source.split("\n")]
        if lines and lines[-1] == "\n":
            lines[-1] = ""
    else:
        lines = source
    if cell_type == "markdown":
        return {
            "cell_type": "markdown",
            "metadata": {},
            "source": lines
        }
    else:
        return {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": lines
        }

cells = []

# Cell 1: Tiêu đề
cells.append(make_cell("markdown", """# BÀI TẬP NHÓM HỌC PHẦN HỌC MÁY
## ĐỀ TÀI N04: PHÂN LOẠI BẢY LOẠI KHUYẾT TẬT TRÊN TẤM THÉP (STEEL-PLATES-FAULT)
**Lớp:** 15DHTH07 · **Học kỳ:** 1 · **Năm học:** 2026 - 2027  
**Khoa:** Công nghệ Thông tin · **Trường:** Đại học Công Thương TP. Hồ Chí Minh (HUIT)

### THÀNH VIÊN NHÓM 11:
1. **Nguyễn Công Khoa** - MSSV: 2001240204 (Nhóm trưởng)
2. **Nguyễn Minh Tâm** - MSSV: 2001240423 (Thành viên)
3. **Tạ Nguyễn Nhật Tiến** - MSSV: 2033211322 (Thành viên)

---
### MỤC TIÊU ĐỒ ÁN:
1. **Phần A (4.0 điểm):** Thu thập, kiểm kê chất lượng 27 đặc trưng kỹ thuật, khảo sát tỉ lệ 7 lớp khuyết tật và trực quan hóa dữ liệu với 6 biểu đồ chuyên sâu (kèm biểu đồ phân tán 2D ANOVA F-test).
2. **Phần B (3.0 điểm):** Tiền xử lý, phân tích ma trận tương quan, xây dựng 4 mô hình phân lớp khác họ với kiểm định chéo phân tầng 5 phần (Stratified 5-Fold CV), khảo sát 2 thuật toán gom cụm (K-Means, Hierarchical), vẽ đường cong kiểm chứng Validation Curve, và trả lời 2 câu hỏi nghiên cứu riêng của đề tài N04.
3. **Phần C (1.0 điểm):** Tự học và vận dụng tài liệu chuyên ngành chuẩn mực.
4. **Phần D (1.0 điểm):** Bố cục và hình thức trình bày khoa học, chuyên nghiệp.
5. **Phần E (1.0 điểm):** Phân công công việc và phối hợp làm việc nhóm hiệu quả.
"""))

# Cell 2: Cài đặt và cấu hình thư viện
cells.append(make_cell("markdown", """## 1. THIẾT LẬP MÔI TRƯỜNG VÀ CẤU HÌNH HỆ THỐNG
Cố định hạt giống ngẫu nhiên `RANDOM_STATE = 42` nhằm đảm bảo khả năng tái lập kết quả thực nghiệm."""))

cells.append(make_cell("code", """import os
import sys
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.datasets import fetch_openml
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import StratifiedKFold, cross_validate, cross_val_predict, validation_curve
from sklearn.metrics import (
    classification_report, confusion_matrix,
    silhouette_score, davies_bouldin_score,
    adjusted_rand_score, normalized_mutual_info_score
)
from sklearn.feature_selection import f_classif
from sklearn.decomposition import PCA

# Các họ mô hình phân lớp
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression

# Các mô hình gom cụm
from sklearn.cluster import KMeans, AgglomerativeClustering

# Cố định hạt giống ngẫu nhiên
RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)
os.makedirs("hinh_anh", exist_ok=True)
os.makedirs("ket_qua", exist_ok=True)

# Cấu hình giao diện đồ thị hỗ trợ tiếng Việt
plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.figsize"] = (10, 6)
plt.rcParams["font.size"] = 11
sns.set_theme(style="whitegrid", font="Segoe UI")
print("Hệ thống đã sẵn sàng!")
"""))

# Cell 3: Phần A - Tải dữ liệu
cells.append(make_cell("markdown", """## PHẦN A. THU THẬP VÀ TRỰC QUAN HÓA DỮ LIỆU (4.0 ĐIỂM)
### A.1. Tải bộ dữ liệu từ OpenML và đối chiếu cấu trúc đề tài
- Bộ dữ liệu: `steel-plates-fault`, phiên bản `version=3`.
- Nguồn gốc: Viện Nghiên cứu Khoa học Truyền thông Semeion (Roma, Ý) hiến tặng cho UCI Machine Learning Repository.
- Mỗi bản ghi đại diện cho 1 tấm thép bị khuyết tật trong dây chuyền cán thép công nghiệp.
- 27 đặc trưng đo lường vị trí tọa độ, kích thước hình học, độ sáng, tỷ lệ và 2 mác thép công nghiệp (A300, A400).
- Nhãn: 7 loại khuyết tật tấm thép bề mặt: Pastry, Z_Scratch, K_Scatch, Stains, Dirtiness, Bumps, Other_Faults.
"""))

cells.append(make_cell("code", """print("=== TẢI DỮ LIỆU TỪ OPENML ===")
d = fetch_openml("steel-plates-fault", version=3, as_frame=True, parser="auto")
X_raw, y_raw = d.data, d.target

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
if df_all.shape[1] == 34:
    X = df_all.iloc[:, :27].copy().astype(float)
    X.columns = feature_names_27
    fault_df = df_all.iloc[:, 27:34].copy().astype(int)
    fault_df.columns = fault_names_7
    y = fault_df.idxmax(axis=1)
    y.name = "Fault_Type"
else:
    X = X_raw.copy().astype(float)
    if list(X.columns)[:2] == ["V1", "V2"]:
        X.columns = feature_names_27
    y = y_raw.copy().astype(str)
    y.name = "Fault_Type"

print(f"Kích thước ma trận đặc trưng X : {X.shape} (Đề bài yêu cầu: 1.941 x 27)")
print(f"Số lượng lớp trong nhãn y      : {y.nunique()} lớp (Đề bài yêu cầu: 7 lớp)")
"""))

# Cell 4: Kiểm kê chất lượng dữ liệu
cells.append(make_cell("markdown", """### A.2. Bảng kiểm kê chất lượng dữ liệu 27 cột thuộc tính"""))
cells.append(make_cell("code", """bang_kiem_ke = pd.DataFrame({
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
print(f"Tổng số dòng bị khuyết (NaN)         : {X.isnull().any(axis=1).sum()}")
print(f"Tổng số bản ghi trùng lặp hoàn toàn : {X.duplicated().sum()}")
bang_kiem_ke.head(10)
"""))

# Cell 5: Phân tích phân bố 7 lớp
cells.append(make_cell("markdown", """### A.3. Tỉ lệ và phân bố 7 lớp khuyết tật"""))
cells.append(make_cell("code", """phan_bo_lop = pd.DataFrame({
    "So_luong_mau": y.value_counts(),
    "Ti_le (%)": (y.value_counts(normalize=True) * 100).round(2)
})
display(phan_bo_lop)

order_classes = y.value_counts().index.tolist()
plt.figure(figsize=(10, 5))
ax = sns.countplot(x=y, order=order_classes, palette="viridis", hue=y, legend=False)
for p in ax.patches:
    count = int(p.get_height())
    pct = 100 * count / len(y)
    ax.annotate(f"{count}\\n({pct:.1f}%)", (p.get_x() + p.get_width()/2., p.get_height()),
                ha="center", va="bottom", fontsize=10, fontweight="bold")
plt.title("Hình 1: Phân bố số lượng và tỉ lệ 7 loại khuyết tật trên tấm thép (Bar Chart)", fontweight="bold")
plt.xlabel("Loại khuyết tật (Fault Type)")
plt.ylabel("Số lượng mẫu (tấm thép)")
plt.ylim(0, 780)
plt.tight_layout()
plt.show()
"""))

# Cell 6: Các biểu đồ EDA tiếp theo
cells.append(make_cell("markdown", """### A.4. Bộ biểu đồ khám phá dữ liệu đa dạng (Hình 2 - Hình 5)
Bao gồm:
- **Hình 2:** Histogram & KDE so sánh phân bố gốc diện tích `Pixels_Areas` và `LogOfAreas` (chứng minh hiệu quả biến đổi logarit khử lệch phải).
- **Hình 3:** Boxplot độ dày tấm thép `Steel_Plate_Thickness` theo 7 lớp.
- **Hình 4:** Violin Plot chỉ số định hướng `Orientation_Index` theo 7 lớp.
- **Hình 5:** Stacked Bar Chart tỉ lệ mác thép A300 / A400 theo từng loại lỗi.
"""))

cells.append(make_cell("code", """# Hình 2: Histogram + KDE
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
sns.histplot(X["Pixels_Areas"], bins=40, kde=True, color="crimson", ax=axes[0])
axes[0].set_title("Phân bố gốc của diện tích lỗi (Pixels_Areas)", fontweight="bold")
axes[0].set_xlabel("Diện tích vùng khuyết tật (pixels)")

sns.histplot(X["LogOfAreas"], bins=40, kde=True, color="teal", ax=axes[1])
axes[1].set_title("Phân bố sau biến đổi Log10 (LogOfAreas)", fontweight="bold")
axes[1].set_xlabel("Log10 của diện tích (log10(pixels))")
plt.suptitle("Hình 2: Biểu đồ tần suất và mật độ (Histogram & KDE) của diện tích khuyết tật", fontweight="bold")
plt.tight_layout()
plt.show()

# Hình 3: Boxplot độ dày tấm thép
plt.figure(figsize=(10, 5))
sns.boxplot(x=y, y=X["Steel_Plate_Thickness"], order=order_classes, palette="Set2", hue=y, legend=False)
plt.title("Hình 3: Biểu đồ hộp (Boxplot) phân bố độ dày tấm thép theo loại khuyết tật", fontweight="bold")
plt.xlabel("Loại khuyết tật (Fault Type)")
plt.ylabel("Độ dày tấm thép (mm)")
plt.tight_layout()
plt.show()

# Hình 4: Violin Plot chỉ số hướng
plt.figure(figsize=(10, 5))
sns.violinplot(x=y, y=X["Orientation_Index"], order=order_classes, palette="coolwarm", inner="quartile", hue=y, legend=False)
plt.axhline(0, color="black", linestyle="--", linewidth=1, label="Ngưỡng vuông cân (0.0)")
plt.title("Hình 4: Biểu đồ đàn vĩ cầm (Violin Plot) của chỉ số định hướng theo loại khuyết tật", fontweight="bold")
plt.xlabel("Loại khuyết tật (Fault Type)")
plt.ylabel("Orientation_Index (tỉ lệ [-1, 1])")
plt.legend(loc="lower right")
plt.tight_layout()
plt.show()

# Hình 5: Stacked Bar mác thép
df_plot = X.copy()
df_plot["Fault_Type"] = y.values
df_plot["Steel_Grade"] = np.where(df_plot["TypeOfSteel_A300"] == 1, "Thép A300", "Thép A400")
ct = pd.crosstab(df_plot["Fault_Type"], df_plot["Steel_Grade"], normalize="index") * 100
ct = ct.loc[order_classes]
ax = ct.plot(kind="bar", stacked=True, figsize=(10, 5), color=["#3498db", "#e67e22"], width=0.65)
for c in ax.containers:
    ax.bar_label(c, fmt="%.1f%%", label_type="center", color="white", fontweight="bold", fontsize=9)
plt.title("Hình 5: Biểu đồ cột chồng (Stacked Bar) tỉ lệ mác thép A300 và A400 theo từng loại lỗi", fontweight="bold")
plt.xlabel("Loại khuyết tật (Fault Type)")
plt.ylabel("Tỉ lệ phần trăm (%)")
plt.xticks(rotation=0)
plt.legend(title="Mác thép", loc="upper right")
plt.tight_layout()
plt.show()
"""))

# Cell 7: ANOVA F-test và Biểu đồ Scatter 2D (Bắt buộc)
cells.append(make_cell("markdown", """### A.5. Chọn 2 đặc trưng tốt nhất bằng ANOVA F-test & Biểu đồ phân tán 2D (BẮT BUỘC)
Theo yêu cầu đề bài: Cần chỉ rõ căn cứ định lượng để chọn 2 đặc trưng phân biệt lớp tốt nhất và trực quan hóa phân tán 2D kèm nhận xét mức độ tách lớp.
"""))

cells.append(make_cell("code", """f_vals, p_vals = f_classif(X, y)
bang_f_score = pd.DataFrame({
    "Dac_trung": X.columns,
    "ANOVA_F_Score": f_vals.round(2),
    "p_value": p_vals
}).sort_values(by="ANOVA_F_Score", ascending=False)

print("Top 5 đặc trưng có điểm ANOVA F-value cao nhất:")
display(bang_f_score.head(5))

feat_x = "Log_X_Index"
feat_y = "Orientation_Index"

plt.figure(figsize=(10, 6.5))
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
plt.show()
"""))

# Cell 8: Phần B - Tiền xử lý & Ma trận tương quan
cells.append(make_cell("markdown", """## PHẦN B. TIỀN XỬ LÝ, TƯƠNG QUAN VÀ CHỌN THUẬT TOÁN (3.0 ĐIỂM)
### B.1. Ma trận tương quan Pearson và các cặp thuộc tính có |r| > 0.90
"""))

cells.append(make_cell("code", """# Chuẩn hóa StandardScaler cho các mô hình khoảng cách
scaler = StandardScaler()
X_scaled = pd.DataFrame(scaler.fit_transform(X), columns=X.columns)

le = LabelEncoder()
y_encoded = le.fit_transform(y)
class_labels = le.classes_

corr_matrix = X.corr(method="pearson")
high_corr_pairs = []
for i in range(len(corr_matrix.columns)):
    for j in range(i + 1, len(corr_matrix.columns)):
        col1 = corr_matrix.columns[i]
        col2 = corr_matrix.columns[j]
        r_val = corr_matrix.iloc[i, j]
        if abs(r_val) > 0.90:
            high_corr_pairs.append({
                "Dac_trung_1": col1,
                "Dac_trung_2": col2,
                "He_so_r": round(r_val, 4),
                "Tri_tuyet_doi_r": round(abs(r_val), 4)
            })

df_high_corr = pd.DataFrame(high_corr_pairs).sort_values(by="Tri_tuyet_doi_r", ascending=False)
print("Các cặp có tương quan |r| > 0.90:")
display(df_high_corr)

plt.figure(figsize=(12, 9))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(corr_matrix, mask=mask, cmap="coolwarm", vmin=-1, vmax=1, center=0, square=True, linewidths=0.5)
plt.title("Hình 7: Ma trận tương quan Pearson giữa 27 đặc trưng kỹ thuật tấm thép", fontweight="bold")
plt.tight_layout()
plt.show()
"""))

# Cell 9: Đánh giá 4 mô hình phân lớp với 5-Fold CV
cells.append(make_cell("markdown", """### B.2. Huấn luyện và đánh giá 4 thuật toán phân lớp khác họ với Stratified 5-Fold CV
Quy định bắt buộc: Kiểm định chéo phân tầng 5 phần cho MỌI mô hình, báo cáo trung bình ± độ lệch chuẩn.
- **Họ 1 (Ensemble Bagging):** Random Forest
- **Họ 2 (Kernel-based):** Support Vector Machine (RBF Kernel)
- **Họ 3 (Instance-based):** k-Nearest Neighbors (k=5)
- **Họ 4 (Linear Model):** Logistic Regression
"""))

cells.append(make_cell("code", """models = {
    "Random Forest": (RandomForestClassifier(n_estimators=100, max_depth=12, random_state=RANDOM_STATE), X),
    "SVM (RBF Kernel)": (SVC(C=5.0, kernel="rbf", gamma="scale", random_state=RANDOM_STATE), X_scaled),
    "k-Nearest Neighbors (k=5)": (KNeighborsClassifier(n_neighbors=5, weights="distance"), X_scaled),
    "Logistic Regression": (LogisticRegression(max_iter=1000, C=1.0, random_state=RANDOM_STATE), X_scaled)
}

scoring_metrics = {
    "Accuracy": "accuracy",
    "Macro_Precision": "precision_macro",
    "Macro_Recall": "recall_macro",
    "Macro_F1": "f1_macro",
    "Micro_F1": "f1_micro"
}

cv_5fold = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
cv_summary_rows = []

for name, (model, data_used) in models.items():
    cv_res = cross_validate(model, data_used, y_encoded, cv=cv_5fold, scoring=scoring_metrics)
    cv_summary_rows.append({
        "Thuật toán": name,
        "Accuracy": f"{cv_res['test_Accuracy'].mean():.4f} ± {cv_res['test_Accuracy'].std():.4f}",
        "Macro F1": f"{cv_res['test_Macro_F1'].mean():.4f} ± {cv_res['test_Macro_F1'].std():.4f}",
        "Micro F1": f"{cv_res['test_Micro_F1'].mean():.4f} ± {cv_res['test_Micro_F1'].std():.4f}",
        "Thời gian huấn luyện (s)": f"{cv_res['fit_time'].mean():.4f} ± {cv_res['fit_time'].std():.4f}",
        "Acc_val": cv_res['test_Accuracy'].mean(),
        "Macro_F1_val": cv_res['test_Macro_F1'].mean(),
        "Micro_F1_val": cv_res['test_Micro_F1'].mean()
    })

df_cv = pd.DataFrame(cv_summary_rows)
display(df_cv[["Thuật toán", "Accuracy", "Macro F1", "Micro F1", "Thời gian huấn luyện (s)"]])

# Vẽ biểu đồ so sánh hiệu năng
fig, ax = plt.subplots(figsize=(10, 5))
x_ind = np.arange(len(df_cv))
w = 0.25
ax.bar(x_ind - w, df_cv["Acc_val"], width=w, label="Accuracy", color="#2ecc71")
ax.bar(x_ind, df_cv["Micro_F1_val"], width=w, label="Micro F1", color="#3498db")
ax.bar(x_ind + w, df_cv["Macro_F1_val"], width=w, label="Macro F1", color="#e74c3c")
ax.set_xticks(x_ind)
ax.set_xticklabels(df_cv["Thuật toán"])
ax.set_ylim(0.5, 0.85)
ax.set_title("Hình 8: So sánh hiệu năng các mô hình phân lớp qua Stratified 5-Fold Cross Validation", fontweight="bold")
ax.legend(loc="lower right")
plt.tight_layout()
plt.show()
"""))

# Cell 10: Validation Curve
cells.append(make_cell("markdown", """### B.3. Đường cong kiểm chứng (Validation Curve) theo `max_depth` của Random Forest
Chỉ rõ vùng dưới khớp (Underfitting), vùng tối ưu (Sweet spot) và vùng quá khớp (Overfitting).
"""))

cells.append(make_cell("code", """depth_param_range = [2, 4, 6, 8, 10, 12, 14, 16, 20, 25]
train_scores, test_scores = validation_curve(
    RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE),
    X, y_encoded, param_name="max_depth", param_range=depth_param_range,
    cv=cv_5fold, scoring="f1_macro", n_jobs=-1
)

train_mean = np.mean(train_scores, axis=1)
train_std = np.std(train_scores, axis=1)
test_mean = np.mean(test_scores, axis=1)
test_std = np.std(test_scores, axis=1)

plt.figure(figsize=(10, 5.5))
plt.plot(depth_param_range, train_mean, label="Điểm huấn luyện (Train Macro F1)", color="#2980b9", lw=2, marker="o")
plt.fill_between(depth_param_range, train_mean - train_std, train_mean + train_std, alpha=0.15, color="#2980b9")
plt.plot(depth_param_range, test_mean, label="Điểm kiểm chứng (Validation Macro F1 5-Fold)", color="#e67e22", lw=2, marker="s")
plt.fill_between(depth_param_range, test_mean - test_std, test_mean + test_std, alpha=0.15, color="#e67e22")

plt.axvspan(1.5, 6, color="blue", alpha=0.08, label="Vùng dưới khớp (Underfitting)")
plt.axvspan(14, 26, color="red", alpha=0.08, label="Vùng quá khớp (Overfitting)")
plt.axvline(12, color="green", linestyle="--", lw=1.5, label="Độ sâu tối ưu (depth=12)")

plt.title("Hình 9: Đường cong kiểm chứng (Validation Curve) theo độ sâu max_depth của Random Forest", fontweight="bold")
plt.xlabel("Độ sâu tối đa của cây (max_depth)")
plt.ylabel("Macro F1-Score")
plt.ylim(0.45, 1.05)
plt.legend(loc="center right")
plt.tight_layout()
plt.show()
"""))

# Cell 11: Thuật toán gom cụm
cells.append(make_cell("markdown", """### B.4. Khảo sát 2 thuật toán gom cụm khác nguyên lý: K-Means & Hierarchical Ward
Đánh giá chỉ số nội tại: Hệ số bóng (Silhouette Score), Davies-Bouldin Index và phương pháp cùi chỏ (Elbow Method).
"""))

cells.append(make_cell("code", """k_range = list(range(2, 11))
inertias = []
silhouette_km = []
davies_km = []
silhouette_hi = []

for k in k_range:
    km = KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init=10)
    km_labs = km.fit_predict(X_scaled)
    inertias.append(km.inertia_)
    silhouette_km.append(silhouette_score(X_scaled, km_labs))
    davies_km.append(davies_bouldin_score(X_scaled, km_labs))
    
    hier = AgglomerativeClustering(n_clusters=k, linkage="ward")
    hier_labs = hier.fit_predict(X_scaled)
    silhouette_hi.append(silhouette_score(X_scaled, hier_labs))

fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
axes[0].plot(k_range, inertias, marker="o", color="#8e44ad", lw=2)
axes[0].set_title("Biểu đồ cùi chỏ (Elbow Method) của K-Means", fontweight="bold")
axes[0].set_xlabel("Số cụm (k)")
axes[0].set_ylabel("Inertia (WCSS)")

axes[1].plot(k_range, silhouette_km, marker="s", color="#2980b9", label="K-Means", lw=2)
axes[1].plot(k_range, silhouette_hi, marker="^", color="#e67e22", label="Hierarchical (Ward)", lw=2)
axes[1].set_title("Hệ số bóng (Silhouette Score) theo số cụm k", fontweight="bold")
axes[1].set_xlabel("Số cụm (k)")
axes[1].set_ylabel("Silhouette Score (càng cao càng tốt)")
axes[1].legend()
plt.suptitle("Hình 10: Khảo sát lựa chọn số cụm tối ưu cho K-Means và Hierarchical Clustering", fontweight="bold")
plt.tight_layout()
plt.show()
"""))

# Cell 12: Trả lời Câu hỏi nghiên cứu 1
cells.append(make_cell("markdown", """### B.5. Trả lời Câu hỏi nghiên cứu riêng 1: Mất cân bằng lớp & So sánh Macro F1 vs Micro F1
**Đề bài:** *"Bảy loại khuyết tật rất lệch nhau về số lượng. Mô hình có bỏ quên hẳn các lớp hiếm không? So sánh F1 vĩ mô với F1 vi mô và giải thích vì sao hai con số lệch nhau."*
"""))

cells.append(make_cell("code", """rf_base = RandomForestClassifier(n_estimators=100, max_depth=12, random_state=RANDOM_STATE)
y_pred_base = cross_val_predict(rf_base, X, y_encoded, cv=cv_5fold)

rf_balanced = RandomForestClassifier(n_estimators=100, max_depth=12, class_weight="balanced", random_state=RANDOM_STATE)
y_pred_bal = cross_val_predict(rf_balanced, X, y_encoded, cv=cv_5fold)

rep_base = classification_report(y_encoded, y_pred_base, target_names=class_labels, output_dict=True)
rep_bal = classification_report(y_encoded, y_pred_bal, target_names=class_labels, output_dict=True)

df_compare = pd.DataFrame({
    "Lớp khuyết tật": class_labels,
    "Số mẫu thật": [sum(y_encoded == i) for i in range(7)],
    "Recall (RF Chuẩn)": [round(rep_base[c]["recall"], 4) for c in class_labels],
    "F1 (RF Chuẩn)": [round(rep_base[c]["f1-score"], 4) for c in class_labels],
    "Recall (RF Balanced)": [round(rep_bal[c]["recall"], 4) for c in class_labels],
    "F1 (RF Balanced)": [round(rep_bal[c]["f1-score"], 4) for c in class_labels]
}).sort_values(by="Số mẫu thật", ascending=False)
display(df_compare)

# Ma trận nhầm lẫn Confusion Matrix
cm = confusion_matrix(y_encoded, y_pred_base)
plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=class_labels, yticklabels=class_labels)
plt.title("Hình 11: Ma trận nhầm lẫn (Confusion Matrix) của Random Forest qua 5-Fold CV", fontweight="bold")
plt.xlabel("Nhãn dự đoán (Predicted)")
plt.ylabel("Nhãn thực tế (True)")
plt.tight_layout()
plt.show()
"""))

# Cell 13: Trả lời Câu hỏi nghiên cứu 2
cells.append(make_cell("markdown", """### B.6. Trả lời Câu hỏi nghiên cứu riêng 2: Các loại khuyết tật có tự tách cụm không?
**Đề bài:** *"Yêu cầu riêng về gom cụm: Các loại khuyết tật có tự tách thành cụm riêng không, hay chúng chồng lên nhau?"*
"""))

cells.append(make_cell("code", """km_7 = KMeans(n_clusters=7, random_state=RANDOM_STATE, n_init=20)
clusters_km7 = km_7.fit_predict(X_scaled)

ari = adjusted_rand_score(y_encoded, clusters_km7)
nmi = normalized_mutual_info_score(y_encoded, clusters_km7)
print(f"Chỉ số tương đồng điều chỉnh ARI : {ari:.4f}")
print(f"Chỉ số tương hỗ chuẩn hóa NMI   : {nmi:.4f}")

cross_tab = pd.crosstab(
    pd.Series(clusters_km7, name="Cụm gom được (K-Means k=7)"),
    pd.Series(y.values, name="Nhãn thực tế")
)
display(cross_tab)

# Trực quan hóa PCA 2D
pca = PCA(n_components=2, random_state=RANDOM_STATE)
X_pca_2d = pca.fit_transform(X_scaled)
var_r = pca.explained_variance_ratio_

df_pca = pd.DataFrame({
    "PCA1": X_pca_2d[:, 0], "PCA2": X_pca_2d[:, 1],
    "True_Label": y.values,
    "KMeans_Cluster": [f"Cụm {c+1}" for c in clusters_km7]
})

fig, axes = plt.subplots(1, 2, figsize=(15, 6))
sns.scatterplot(data=df_pca, x="PCA1", y="PCA2", hue="True_Label", palette="tab10", alpha=0.75, s=40, ax=axes[0])
axes[0].set_title(f"Phân bố theo Nhãn thực tế (PCA1: {var_r[0]*100:.1f}%, PCA2: {var_r[1]*100:.1f}%)", fontweight="bold")

sns.scatterplot(data=df_pca, x="PCA1", y="PCA2", hue="KMeans_Cluster", palette="Set1", alpha=0.75, s=40, ax=axes[1])
axes[1].set_title(f"Phân bố theo Cụm K-Means (k=7, ARI = {ari:.3f})", fontweight="bold")
plt.suptitle("Hình 12: Đối chiếu không gian 2D PCA giữa Nhãn thực tế và Cụm gom được", fontweight="bold")
plt.tight_layout()
plt.show()
"""))

# Cell 14: Phần C & E
cells.append(make_cell("markdown", """## PHẦN C & E. TÀI LIỆU CHUYÊN NGÀNH VÀ LÀM VIỆC NHÓM
### C. Danh mục tài liệu tham khảo:
1. **Buscema, M., Terzi, S., & Tastle, W. (2010).** *A New Meta-Classifier.* In NAFIPS 2010 - 2010 Annual Meeting of the North American Fuzzy Information Processing Society (pp. 1-7). IEEE.
2. **Pedregosa, F., et al. (2011).** *Scikit-learn: Machine Learning in Python.* Journal of Machine Learning Research, 12, 2825-2830.
3. **He, H., & Garcia, E. A. (2009).** *Learning from Imbalanced Data.* IEEE Transactions on Knowledge and Data Engineering, 21(9), 1263-1284.
4. **Vũ Hữu Tiệp (2020).** *Machine Learning cơ bản.* NXB Thông tin và Truyền thông.

### E. Tỉ lệ đóng góp của các thành viên Nhóm 11:
- **Nguyễn Công Khoa (Trưởng nhóm):** 34.5% · Hệ số đóng góp: **1.05**
- **Nguyễn Minh Tâm (Thành viên):** 33.5% · Hệ số đóng góp: **1.00**
- **Tạ Nguyễn Nhật Tiến (Thành viên):** 32.0% · Hệ số đóng góp: **0.98**
"""))

notebook_data = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "codemirror_mode": {"name": "ipython", "version": 3},
            "file_extension": ".py",
            "mimetype": "text/x-python",
            "name": "python",
            "nbconvert_exporter": "python",
            "pygments_lexer": "ipython3",
            "version": "3.13.16"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}

output_path = "ma_nguon/HocMay_BTN_Nhom11_SteelPlatesFault.ipynb"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(notebook_data, f, ensure_ascii=False, indent=2)

print(f"Đã tạo thành công file Jupyter Notebook: {output_path}")
