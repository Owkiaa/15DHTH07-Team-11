import os
import sys
import time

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
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.pipeline import Pipeline
from sklearn.model_selection import StratifiedKFold, cross_validate, validation_curve
from sklearn.metrics import (
    classification_report, confusion_matrix,
    silhouette_score, davies_bouldin_score,
    adjusted_rand_score, normalized_mutual_info_score
)
from sklearn.decomposition import PCA

# Các họ mô hình phân lớp
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression

# Các mô hình gom cụm
from sklearn.cluster import KMeans, AgglomerativeClustering

# 1. Cố định hạt giống ngẫu nhiên và cấu hình vẽ hình
RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)
os.makedirs("hinh_anh", exist_ok=True)
os.makedirs("ket_qua", exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.figsize"] = (10, 6)
plt.rcParams["font.size"] = 11
sns.set_theme(style="whitegrid", font="Segoe UI")

# ==============================================================================
# B.0: TẢI VÀ CHUẨN BỊ DỮ LIỆU CHUẨN
# ==============================================================================
print("=== 1. TẢI DỮ LIỆU CHO PHẦN B ===")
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
else:
    X = X_raw.copy().astype(float)
    if list(X.columns)[:2] == ["V1", "V2"]:
        X.columns = feature_names_27
    y = y_raw.copy().astype(str)

# Mã hóa nhãn dạng số 0..6
le = LabelEncoder()
y_encoded = le.fit_transform(y)
class_labels = le.classes_
print(f"Dữ liệu sẵn sàng: X = {X.shape}, y = {y.shape}")
print("Danh sách nhãn lớp:", list(class_labels))

# Chuẩn hóa dữ liệu cho các mô hình nhạy cảm khoảng cách (SVM, k-NN, gom cụm)
scaler = StandardScaler()
X_scaled = pd.DataFrame(scaler.fit_transform(X), columns=X.columns)

# ==============================================================================
# B.1: MA TRẬN TƯƠNG QUAN VÀ CÁC CẶP TƯƠNG QUAN TRÊN 0.9
# ==============================================================================
print("\n=== 2. PHÂN TÍCH MA TRẬN TƯƠNG QUAN ===")
corr_matrix = X.corr(method="pearson")
corr_matrix.to_csv("ket_qua/B_ma_tran_tuong_quan.csv")

# Lọc các cặp có tương quan |r| > 0.90 (loại đường chéo chính và trùng lặp)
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
df_high_corr.to_csv("ket_qua/B_cac_cap_tuong_quan_tren_09.csv", index=False)
print("Các cặp đặc trưng có hệ số tương quan |r| > 0.90:")
print(df_high_corr.to_string(index=False))

# Vẽ biểu đồ nhiệt tương quan Heatmap
plt.figure(figsize=(14, 11))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(
    corr_matrix, mask=mask, cmap="coolwarm", vmin=-1, vmax=1,
    center=0, square=True, linewidths=0.5, cbar_kws={"shrink": 0.8}
)
plt.title("Hình 7: Ma trận tương quan Pearson giữa 27 đặc trưng kỹ thuật tấm thép", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig("hinh_anh/Hinh_07_Correlation_Heatmap.png", dpi=300)
plt.close()

# ==============================================================================
# B.2: ĐÁNH GIÁ 4 THUẬT TOÁN PHÂN LỚP VỚI STRATIFIED 5-FOLD CV
# ==============================================================================
print("\n=== 3. HUẤN LUYỆN VÀ ĐÁNH GIÁ CÁC THUẬT TOÁN PHÂN LỚP (STRATIFIED 5-FOLD CV) ===")
# 4 họ thuật toán:
# 1. Random Forest (Ensemble Bagging)
# 2. Support Vector Machine (Kernel-based)
# 3. k-Nearest Neighbors (Instance-based)
# 4. Logistic Regression (Linear Model)

models = {
    "Random Forest": (RandomForestClassifier(n_estimators=100, max_depth=12, random_state=RANDOM_STATE), X),
    "SVM (RBF Kernel)": (Pipeline([("scaler", StandardScaler()), ("clf", SVC(C=5.0, kernel="rbf", gamma="scale", random_state=RANDOM_STATE))]), X),
    "k-Nearest Neighbors (k=5)": (Pipeline([("scaler", StandardScaler()), ("clf", KNeighborsClassifier(n_neighbors=5, weights="distance"))]), X),
    "Logistic Regression": (Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=1000, C=1.0, random_state=RANDOM_STATE))]), X)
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
    print(f"Đang chạy kiểm định 5-fold cho: {name}...")
    start_time = time.time()
    cv_res = cross_validate(
        model, data_used, y_encoded, cv=cv_5fold,
        scoring=scoring_metrics, return_train_score=False
    )
    fit_time_mean = cv_res["fit_time"].mean()
    fit_time_std = cv_res["fit_time"].std()
    score_time_mean = cv_res["score_time"].mean()
    score_time_std = cv_res["score_time"].std()
    
    acc_mean, acc_std = cv_res["test_Accuracy"].mean(), cv_res["test_Accuracy"].std()
    prec_mean, prec_std = cv_res["test_Macro_Precision"].mean(), cv_res["test_Macro_Precision"].std()
    rec_mean, rec_std = cv_res["test_Macro_Recall"].mean(), cv_res["test_Macro_Recall"].std()
    f1_mac_mean, f1_mac_std = cv_res["test_Macro_F1"].mean(), cv_res["test_Macro_F1"].std()
    f1_mic_mean, f1_mic_std = cv_res["test_Micro_F1"].mean(), cv_res["test_Micro_F1"].std()
    
    cv_summary_rows.append({
        "Thuat_toan": name,
        "Accuracy": f"{acc_mean:.4f} ± {acc_std:.4f}",
        "Macro_Precision": f"{prec_mean:.4f} ± {prec_std:.4f}",
        "Macro_Recall": f"{rec_mean:.4f} ± {rec_std:.4f}",
        "Macro_F1": f"{f1_mac_mean:.4f} ± {f1_mac_std:.4f}",
        "Micro_F1": f"{f1_mic_mean:.4f} ± {f1_mic_std:.4f}",
        "Thoi_gian_fit_s": f"{fit_time_mean:.4f} ± {fit_time_std:.4f}",
        "Thoi_gian_score_s": f"{score_time_mean:.4f} ± {score_time_std:.4f}",
        # Lưu số thực để vẽ đồ thị so sánh
        "Acc_val": acc_mean,
        "Macro_F1_val": f1_mac_mean,
        "Micro_F1_val": f1_mic_mean,
        "Fit_time_val": fit_time_mean
    })

df_cv_summary = pd.DataFrame(cv_summary_rows)
df_cv_summary.to_csv("ket_qua/B_bang_so_sanh_cac_mo_hinh_cv5.csv", index=False)
print("\nBảng tổng hợp kết quả kiểm định chéo phân tầng 5 phần:")
print(df_cv_summary[["Thuat_toan", "Accuracy", "Macro_F1", "Micro_F1", "Thoi_gian_fit_s"]].to_string(index=False))

# Vẽ biểu đồ so sánh Macro F1, Micro F1 và Accuracy giữa các mô hình
fig, ax = plt.subplots(figsize=(11, 6))
x_indices = np.arange(len(df_cv_summary))
bar_width = 0.25

b1 = ax.bar(x_indices - bar_width, df_cv_summary["Acc_val"], width=bar_width, label="Accuracy", color="#2ecc71")
b2 = ax.bar(x_indices, df_cv_summary["Micro_F1_val"], width=bar_width, label="Micro F1", color="#3498db")
b3 = ax.bar(x_indices + bar_width, df_cv_summary["Macro_F1_val"], width=bar_width, label="Macro F1", color="#e74c3c")

ax.set_ylabel("Điểm số (0.0 - 1.0)")
ax.set_title("Hình 8: So sánh hiệu năng các mô hình phân lớp qua 5-Fold Cross Validation", fontweight="bold")
ax.set_xticks(x_indices)
ax.set_xticklabels(df_cv_summary["Thuat_toan"])
ax.set_ylim(0.4, 0.85)
ax.legend(loc="lower right")

for bar in ax.patches:
    val = bar.get_height()
    if val > 0:
        ax.annotate(f"{val:.3f}", (bar.get_x() + bar.get_width() / 2., val),
                    ha="center", va="bottom", fontsize=9, fontweight="bold")

plt.tight_layout()
plt.savefig("hinh_anh/Hinh_08_SoSanh_HieuNang_PhanLop.png", dpi=300)
plt.close()

# ==============================================================================
# B.3: ĐƯỜNG CONG KIỂM CHỨNG (VALIDATION CURVE)
# ==============================================================================
print("\n=== 4. VẼ ĐƯỜNG CONG KIỂM CHỨNG (VALIDATION CURVE) CHO RANDOM FOREST ===")
depth_param_range = [2, 4, 6, 8, 10, 12, 14, 16, 20, 25]
train_scores, test_scores = validation_curve(
    RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE),
    X, y_encoded, param_name="max_depth", param_range=depth_param_range,
    cv=cv_5fold, scoring="f1_macro", n_jobs=-1
)

train_mean = np.mean(train_scores, axis=1)
train_std = np.std(train_scores, axis=1)
test_mean = np.mean(test_scores, axis=1)
test_std = np.std(test_scores, axis=1)

df_val_curve = pd.DataFrame({
    "max_depth": depth_param_range,
    "Train_F1_Macro_Mean": train_mean.round(4),
    "Train_F1_Macro_Std": train_std.round(4),
    "Val_F1_Macro_Mean": test_mean.round(4),
    "Val_F1_Macro_Std": test_std.round(4)
})
df_val_curve.to_csv("ket_qua/B_duong_cong_kiem_chung.csv", index=False)

plt.figure(figsize=(11, 6))
plt.plot(depth_param_range, train_mean, label="Điểm huấn luyện (Training F1 Macro)", color="#2980b9", lw=2, marker="o")
plt.fill_between(depth_param_range, train_mean - train_std, train_mean + train_std, alpha=0.15, color="#2980b9")

plt.plot(depth_param_range, test_mean, label="Điểm kiểm chứng (Validation F1 Macro 5-Fold)", color="#e67e22", lw=2, marker="s")
plt.fill_between(depth_param_range, test_mean - test_std, test_mean + test_std, alpha=0.15, color="#e67e22")

# Đánh dấu vùng underfitting và overfitting
plt.axvspan(1.5, 6, color="blue", alpha=0.08, label="Vùng dưới khớp (Underfitting)")
plt.axvspan(14, 26, color="red", alpha=0.08, label="Vùng quá khớp (Overfitting)")
plt.axvline(12, color="green", linestyle="--", lw=1.5, label="Độ sâu tối ưu (Sweet spot: depth=12)")

plt.title("Hình 9: Đường cong kiểm chứng (Validation Curve) theo độ sâu max_depth của Random Forest", fontweight="bold")
plt.xlabel("Độ sâu tối đa của cây (max_depth)")
plt.ylabel("Macro F1-Score")
plt.ylim(0.45, 1.05)
plt.legend(loc="center right")
plt.tight_layout()
plt.savefig("hinh_anh/Hinh_09_Validation_Curve_RF.png", dpi=300)
plt.close()

# ==============================================================================
# B.4: GOM CỤM (K-MEANS & HIERARCHICAL CLUSTERING)
# ==============================================================================
print("\n=== 5. GOM CỤM VÀ ĐÁNH GIÁ CHỈ SỐ NỘI TẠI ===")
k_range = list(range(2, 11))
inertias = []
silhouette_kmeans = []
davies_kmeans = []
silhouette_hier = []
davies_hier = []
km_sil_cv_str = []
km_db_cv_str = []
hi_sil_cv_str = []
hi_db_cv_str = []

for k in k_range:
    # 1. K-Means trên toàn tập (để vẽ Elbow) và qua 5-fold CV (trung bình ± độ lệch chuẩn)
    km = KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init=10)
    km_labels = km.fit_predict(X_scaled)
    inertias.append(km.inertia_)
    silhouette_kmeans.append(silhouette_score(X_scaled, km_labels))
    davies_kmeans.append(davies_bouldin_score(X_scaled, km_labels))
    
    # 2. Agglomerative Hierarchical Clustering (Ward)
    hier = AgglomerativeClustering(n_clusters=k, linkage="ward")
    hier_labels = hier.fit_predict(X_scaled)
    silhouette_hier.append(silhouette_score(X_scaled, hier_labels))
    davies_hier.append(davies_bouldin_score(X_scaled, hier_labels))
    
    # Đánh giá qua 5-Fold CV (fit StandardScaler riêng từng fold)
    fold_km_sil, fold_km_db, fold_hi_sil, fold_hi_db = [], [], [], []
    for tr_idx, _ in cv_5fold.split(X, y_encoded):
        X_fold = StandardScaler().fit_transform(X.iloc[tr_idx])
        km_f = KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init=10).fit_predict(X_fold)
        hi_f = AgglomerativeClustering(n_clusters=k, linkage="ward").fit_predict(X_fold)
        fold_km_sil.append(silhouette_score(X_fold, km_f))
        fold_km_db.append(davies_bouldin_score(X_fold, km_f))
        fold_hi_sil.append(silhouette_score(X_fold, hi_f))
        fold_hi_db.append(davies_bouldin_score(X_fold, hi_f))
    km_sil_cv_str.append(f"{np.mean(fold_km_sil):.4f} ± {np.std(fold_km_sil):.4f}")
    km_db_cv_str.append(f"{np.mean(fold_km_db):.4f} ± {np.std(fold_km_db):.4f}")
    hi_sil_cv_str.append(f"{np.mean(fold_hi_sil):.4f} ± {np.std(fold_hi_sil):.4f}")
    hi_db_cv_str.append(f"{np.mean(fold_hi_db):.4f} ± {np.std(fold_hi_db):.4f}")

df_clustering_eval = pd.DataFrame({
    "So_cum_k": k_range,
    "KMeans_Inertia": np.round(inertias, 2),
    "KMeans_Silhouette": np.round(silhouette_kmeans, 4),
    "KMeans_DaviesBouldin": np.round(davies_kmeans, 4),
    "Hierarchical_Silhouette": np.round(silhouette_hier, 4),
    "Hierarchical_DaviesBouldin": np.round(davies_hier, 4),
    "KMeans_Silhouette_CV5": km_sil_cv_str,
    "KMeans_DB_CV5": km_db_cv_str,
    "Hierarchical_Silhouette_CV5": hi_sil_cv_str,
    "Hierarchical_DB_CV5": hi_db_cv_str,
})
df_clustering_eval.to_csv("ket_qua/B_danh_gia_gom_cum.csv", index=False)
print("Kết quả đánh giá số cụm k từ 2 đến 10:")
print(df_clustering_eval.to_string(index=False))

# Vẽ biểu đồ Elbow và Silhouette
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

axes[0].plot(k_range, inertias, marker="o", lw=2, color="#8e44ad")
axes[0].set_title("Biểu đồ cùi chỏ (Elbow Method) của K-Means", fontweight="bold")
axes[0].set_xlabel("Số lượng cụm (k)")
axes[0].set_ylabel("Inertia (Tổng bình phương khoảng cách WCSS)")
axes[0].set_xticks(k_range)

axes[1].plot(k_range, silhouette_kmeans, marker="s", lw=2, color="#2980b9", label="K-Means")
axes[1].plot(k_range, silhouette_hier, marker="^", lw=2, color="#e67e22", label="Hierarchical (Ward)")
axes[1].set_title("Hệ số bóng (Silhouette Score) theo số cụm k", fontweight="bold")
axes[1].set_xlabel("Số lượng cụm (k)")
axes[1].set_ylabel("Silhouette Score (càng cao càng tốt)")
axes[1].set_xticks(k_range)
axes[1].legend()

fig.suptitle("Hình 10: Khảo sát lựa chọn số cụm tối ưu cho K-Means và Hierarchical Clustering", fontweight="bold")
plt.tight_layout()
plt.savefig("hinh_anh/Hinh_10_Clustering_Elbow_Silhouette.png", dpi=300)
plt.close()

# ==============================================================================
# B.5: TRẢ LỜI CÂU HỎI NGHIÊN CỨU RIÊNG 1: MẤT CÂN BẰNG LỚP & F1 MACRO VS MICRO
# ==============================================================================
print("\n=== 6. TRẢ LỜI CÂU HỎI 1: PHÂN TÍCH MẤT CÂN BẰNG LỚP VÀ SO SÁNH MACRO VS MICRO F1 ===")
# Huấn luyện mô hình Random Forest cơ sở và mô hình có cân bằng trọng số (class_weight='balanced')
from sklearn.model_selection import cross_val_predict

rf_base = RandomForestClassifier(n_estimators=100, max_depth=12, random_state=RANDOM_STATE)
y_pred_base = cross_val_predict(rf_base, X, y_encoded, cv=cv_5fold)

rf_balanced = RandomForestClassifier(n_estimators=100, max_depth=12, class_weight="balanced", random_state=RANDOM_STATE)
y_pred_balanced = cross_val_predict(rf_balanced, X, y_encoded, cv=cv_5fold)

report_base = classification_report(y_encoded, y_pred_base, target_names=class_labels, output_dict=True)
df_rep_base = pd.DataFrame(report_base).transpose()
df_rep_base.to_csv("ket_qua/B_report_rf_chuan.csv")

report_bal = classification_report(y_encoded, y_pred_balanced, target_names=class_labels, output_dict=True)
df_rep_bal = pd.DataFrame(report_bal).transpose()
df_rep_bal.to_csv("ket_qua/B_report_rf_balanced.csv")

print("--- Báo cáo phân loại chi tiết từng lớp (Random Forest chuẩn) ---")
print(df_rep_base.round(4).to_string())

# So sánh F1 từng lớp giữa RF chuẩn và RF balanced
df_f1_compare = pd.DataFrame({
    "Lop_khuyet_tat": class_labels,
    "So_mau_thuc_te": [sum(y_encoded == i) for i in range(7)],
    "F1_RF_Chuan": [round(report_base[c]["f1-score"], 4) for c in class_labels],
    "Recall_RF_Chuan": [round(report_base[c]["recall"], 4) for c in class_labels],
    "F1_RF_Balanced": [round(report_bal[c]["f1-score"], 4) for c in class_labels],
    "Recall_RF_Balanced": [round(report_bal[c]["recall"], 4) for c in class_labels]
}).sort_values(by="So_mau_thuc_te", ascending=False)
df_f1_compare.to_csv("ket_qua/B_so_sanh_f1_recall_7_lop.csv", index=False)
print("\n--- So sánh F1 và Recall giữa mô hình chuẩn và mô hình class_weight='balanced' ---")
print(df_f1_compare.to_string(index=False))

# Vẽ Ma trận nhầm lẫn (Confusion Matrix) của Random Forest
cm = confusion_matrix(y_encoded, y_pred_base)
plt.figure(figsize=(9, 7))
sns.heatmap(
    cm, annot=True, fmt="d", cmap="Blues",
    xticklabels=class_labels, yticklabels=class_labels
)
plt.title("Hình 11: Ma trận nhầm lẫn (Confusion Matrix) của Random Forest qua 5-Fold CV", fontweight="bold")
plt.xlabel("Nhãn dự đoán (Predicted Label)")
plt.ylabel("Nhãn thực tế (True Label)")
plt.tight_layout()
plt.savefig("hinh_anh/Hinh_11_Confusion_Matrix_RF.png", dpi=300)
plt.close()

# ==============================================================================
# B.6: TRẢ LỜI CÂU HỎI NGHIÊN CỨU RIÊNG 2: CÁC LOẠI KHUYẾT TẬT CÓ TỰ TÁCH CỤM KHÔNG?
# ==============================================================================
print("\n=== 7. TRẢ LỜI CÂU HỎI 2: ĐỐI CHIẾU CỤM VỚI NHÃN THẬT VÀ KIỂM TRA MỨC ĐỘ CHỒNG LẤN ===")
km_7 = KMeans(n_clusters=7, random_state=RANDOM_STATE, n_init=20)
clusters_km7 = km_7.fit_predict(X_scaled)

ari_km7 = adjusted_rand_score(y_encoded, clusters_km7)
nmi_km7 = normalized_mutual_info_score(y_encoded, clusters_km7)
print(f"Chỉ số tương đồng điều chỉnh ARI (Adjusted Rand Index): {ari_km7:.4f}")
print(f"Chỉ số tương hỗ chuẩn hóa NMI (Normalized Mutual Info)  : {nmi_km7:.4f}")

# Lập ma trận chéo giữa Cụm gom được và Nhãn thực tế
cross_tab_cluster = pd.crosstab(
    pd.Series(clusters_km7, name="Cụm gom được (K-Means k=7)"),
    pd.Series(y.values, name="Nhãn thực tế")
)
cross_tab_cluster.to_csv("ket_qua/B_doi_chieu_cum_va_nhan_that.csv")
print("\nBảng đối chiếu số lượng mẫu giữa Cụm K-Means và Nhãn thực tế:")
print(cross_tab_cluster.to_string())

# Giảm chiều PCA xuống 2D để trực quan hóa mức độ chồng lấn giữa Cụm và Nhãn thật
pca = PCA(n_components=2, random_state=RANDOM_STATE)
X_pca_2d = pca.fit_transform(X_scaled)
var_ratio = pca.explained_variance_ratio_

df_pca_plot = pd.DataFrame({
    "PCA1": X_pca_2d[:, 0],
    "PCA2": X_pca_2d[:, 1],
    "True_Label": y.values,
    "KMeans_Cluster": [f"Cụm {c+1}" for c in clusters_km7]
})

fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# Hình bên trái: Tô màu theo nhãn thật
sns.scatterplot(
    data=df_pca_plot, x="PCA1", y="PCA2", hue="True_Label",
    palette="tab10", alpha=0.75, s=45, ax=axes[0]
)
axes[0].set_title(f"Phân bố theo Nhãn khuyết tật thực tế\n(PCA1: {var_ratio[0]*100:.1f}%, PCA2: {var_ratio[1]*100:.1f}%)", fontweight="bold")
axes[0].set_xlabel("Thành phần chính 1 (PCA 1)")
axes[0].set_ylabel("Thành phần chính 2 (PCA 2)")
axes[0].legend(title="Nhãn thực tế", loc="upper right")

# Hình bên phải: Tô màu theo cụm K-Means
sns.scatterplot(
    data=df_pca_plot, x="PCA1", y="PCA2", hue="KMeans_Cluster",
    palette="Set1", alpha=0.75, s=45, ax=axes[1]
)
axes[1].set_title(f"Phân bố theo Cụm K-Means (k=7, ARI = {ari_km7:.3f})\n(Gom cụm thuần túy không dùng nhãn)", fontweight="bold")
axes[1].set_xlabel("Thành phần chính 1 (PCA 1)")
axes[1].set_ylabel("Thành phần chính 2 (PCA 2)")
axes[1].legend(title="Cụm gom được", loc="upper right")

fig.suptitle("Hình 12: Trực quan hóa không gian 2D PCA đối chiếu giữa Nhãn thực tế và Cụm K-Means", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig("hinh_anh/Hinh_12_PCA2D_Clusters_vs_TrueLabels.png", dpi=300)
plt.close()

# Lưu các chỉ số tổng hợp vào file JSON / text để viết báo cáo
with open("ket_qua/B_tong_hop_chi_so.txt", "w", encoding="utf-8") as f:
    f.write(f"ARI_KMeans_7: {ari_km7:.4f}\n")
    f.write(f"NMI_KMeans_7: {nmi_km7:.4f}\n")
    f.write(f"RF_Accuracy: {df_cv_summary.loc[df_cv_summary['Thuat_toan'] == 'Random Forest', 'Accuracy'].values[0]}\n")
    f.write(f"RF_Macro_F1: {df_cv_summary.loc[df_cv_summary['Thuat_toan'] == 'Random Forest', 'Macro_F1'].values[0]}\n")
    f.write(f"RF_Micro_F1: {df_cv_summary.loc[df_cv_summary['Thuat_toan'] == 'Random Forest', 'Micro_F1'].values[0]}\n")

print("\nHoàn tất Phần B! Toàn bộ bảng biểu và đồ thị đã được lưu trữ thành công.")
