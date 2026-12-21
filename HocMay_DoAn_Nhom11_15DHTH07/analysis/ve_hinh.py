"""
Sinh toàn bộ hình ảnh và đồ thị thực nghiệm từ kết quả results/ (B8 & Phần mở rộng)
Đề tài DA-04: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn.
Lớp: 15DHTH07 - Nhóm 11
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from experiments.cau_hinh import RESULTS_DIR, FIGURES_DIR, COT_HANG_MUC

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI"]
plt.rcParams["axes.unicode_minus"] = False
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def ve_hinh_tu_ket_qua():
    print(">> Đang sinh các đồ thị thực nghiệm từ kết quả results/...")

    # -----------------------------------------------------------------
    # 1. Đường cong F1 và Accuracy theo số chiều k của 3 nhánh (50 lần chạy)
    # -----------------------------------------------------------------
    file_3n = RESULTS_DIR / "ba_nhanh_quet_k.csv"
    if file_3n.exists():
        df_3n = pd.read_csv(file_3n)
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))

        mau_nhanh = {"drop": "#e76f51", "median": "#2a9d8f", "knn": "#1d3557"}
        ten_nhanh = {
            "drop": "Nhánh 1: Bỏ dòng khuyết (Drop)",
            "median": "Nhánh 2: Điền trung vị/mốt (Median)",
            "knn": "Nhánh 3: Điền láng giềng (KNN Z-score)"
        }

        for nh, grp in df_3n.groupby("nhanh"):
            c = mau_nhanh.get(nh, "#333")
            axes[0].plot(grp["k_pca"], grp["f1_mean"], marker="o", label=ten_nhanh.get(nh, nh), color=c, linewidth=2.5)
            axes[0].fill_between(
                grp["k_pca"], grp["f1_mean"] - grp["f1_std"],
                np.minimum(1.005, grp["f1_mean"] + grp["f1_std"]), color=c, alpha=0.14
            )
        axes[0].set_title("(a) F1-score lớp CKD theo số chiều k (50 lần đo)", fontsize=11, fontweight="bold")
        axes[0].set_xlabel("Số thành phần chính k (PCA)", fontsize=10)
        axes[0].set_ylabel("F1-score (Trung bình ± Độ lệch chuẩn)", fontsize=10)
        axes[0].set_ylim(0.83, 1.02)
        axes[0].grid(True, linestyle="--", alpha=0.5)
        axes[0].legend(fontsize=9)

        for nh, grp in df_3n.groupby("nhanh"):
            c = mau_nhanh.get(nh, "#333")
            axes[1].plot(grp["k_pca"], grp["accuracy_mean"], marker="s", label=ten_nhanh.get(nh, nh), color=c, linewidth=2.5)
            axes[1].fill_between(
                grp["k_pca"], grp["accuracy_mean"] - grp["accuracy_std"],
                np.minimum(1.005, grp["accuracy_mean"] + grp["accuracy_std"]), color=c, alpha=0.14
            )
        axes[1].set_title("(b) Độ chính xác (Accuracy) theo số chiều k (50 lần đo)", fontsize=11, fontweight="bold")
        axes[1].set_xlabel("Số thành phần chính k (PCA)", fontsize=10)
        axes[1].set_ylabel("Accuracy (Trung bình ± Độ lệch chuẩn)", fontsize=10)
        axes[1].set_ylim(0.90, 1.02)
        axes[1].grid(True, linestyle="--", alpha=0.5)
        axes[1].legend(fontsize=9)

        knn_k5 = df_3n[(df_3n["nhanh"] == "knn") & (df_3n["k_pca"] == 5)].iloc[0]
        plt.suptitle(
            f"HÌNH 8: HIỆU NĂNG 3 NHÁNH ĐIỀN KHUYẾT THEO SỐ CHIỀU k (5-FOLD × 10 LẦN)\n"
            f"(Nhận xét: KNN + PCA(k=5) đạt F1 = {knn_k5['f1_mean']:.3f} ± {knn_k5['f1_std']:.3f}; số chiều cao tích lũy nhiễu làm giảm nhẹ hiệu năng)",
            fontsize=11.5, fontweight="bold"
        )
        plt.tight_layout()
        h8 = FIGURES_DIR / "08_do_chinh_xac_f1_theo_k_3_nhanh.png"
        plt.savefig(h8, dpi=300)
        plt.close()
        print(f" [1/8] Đã lưu: {h8}")

    # -----------------------------------------------------------------
    # 2. Scree plot (HÌNH 9 trong báo cáo)
    # -----------------------------------------------------------------
    file_scree = RESULTS_DIR / "phuong_sai_tich_luy.csv"
    if file_scree.exists():
        df_scree = pd.read_csv(file_scree).head(10)
        fig, ax = plt.subplots(figsize=(10, 5))
        x_bars = np.arange(1, len(df_scree) + 1)
        ax.bar(x_bars, df_scree["phuong_sai_giai_thich"] * 100, color="#457b9d", alpha=0.85, edgecolor="#1d3557", label="Phương sai riêng từng thành phần (%)")
        ax.plot(x_bars, df_scree["phuong_sai_tich_luy"] * 100, color="#e63946", marker="o", linewidth=2.5, label="Phương sai tích lũy (%)")
        ax.axhline(80, color="#2a9d8f", linestyle="--", alpha=0.8, label="Mốc 80% phương sai")
        ax.axhline(90, color="#e76f51", linestyle=":", alpha=0.8, label="Mốc 90% phương sai")

        cum_5 = float(df_scree.iloc[4]["phuong_sai_tich_luy"]) * 100
        ax.set_title(
            f"HÌNH 9: PHƯƠNG SAI GIẢI THÍCH VÀ PHƯƠNG SAI TÍCH LŨY (SCREE PLOT)\n"
            f"(Nhận xét: 5 thành phần chính đầu tiên giải thích {cum_5:.2f}% tổng phương sai chuẩn hóa)",
            fontsize=11, fontweight="bold", pad=12
        )
        ax.set_xlabel("Thành phần chính (PC1–PC10)", fontsize=10)
        ax.set_ylabel("Tỉ lệ phương sai (%)", fontsize=10)
        ax.set_xticks(x_bars)
        ax.set_xticklabels(df_scree["thanh_phan"], rotation=30)
        ax.set_ylim(0, 105)
        ax.legend()
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        plt.tight_layout()
        h14 = FIGURES_DIR / "14_phuong_sai_tich_luy_scree.png"
        plt.savefig(h14, dpi=300)
        plt.close()
        print(f" [2/8] Đã lưu: {h14}")

    # -----------------------------------------------------------------
    # 3. Góc chính giữa 3 hệ trục theo k = 1..10 (HÌNH 10 trong báo cáo)
    # -----------------------------------------------------------------
    file_gc = RESULTS_DIR / "goc_chinh_3_nhanh.csv"
    if file_gc.exists():
        df_gc = pd.read_csv(file_gc)
        plt.figure(figsize=(10, 6))
        plt.plot(df_gc["k"], df_gc["goc_drop_median"], marker="o", linewidth=2.5, color="#e63946", label="Bỏ dòng vs Điền trung vị")
        plt.plot(df_gc["k"], df_gc["goc_drop_knn"], marker="s", linewidth=2.5, color="#457b9d", label="Bỏ dòng vs Điền KNN (Z-score)")
        plt.plot(df_gc["k"], df_gc["goc_median_knn"], marker="^", linewidth=2.5, color="#2a9d8f", label="Điền trung vị vs Điền KNN (Z-score)")

        k5_row = df_gc[df_gc["k"] == 5].iloc[0]
        plt.title(
            f"HÌNH 10: GÓC CHÍNH LỚN NHẤT GIỮA CÁC HỆ TRỤC PCA THEO SỐ CHIỀU k\n"
            f"(Nhận xét: Tại k=1 góc lệch < 9°; tại k=5 Drop vs KNN lệch {k5_row['goc_drop_knn']:.1f}°, Median vs KNN lệch {k5_row['goc_median_knn']:.1f}°)",
            fontsize=11, fontweight="bold", pad=12
        )
        plt.xlabel("Số chiều không gian con k", fontsize=10, fontweight="bold")
        plt.ylabel("Góc chính lớn nhất (độ °)", fontsize=10, fontweight="bold")
        plt.xticks(df_gc["k"])
        plt.ylim(0, 95)
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.legend(fontsize=10)
        plt.tight_layout()
        h9 = FIGURES_DIR / "09_goc_chinh_theo_k.png"
        plt.savefig(h9, dpi=300)
        plt.close()
        print(f" [3/8] Đã lưu: {h9}")

    # -----------------------------------------------------------------
    # 4. Đối chiếu 3 hệ trục PCA chồng nhau trên mặt phẳng 2D (HÌNH 11)
    # -----------------------------------------------------------------
    file_gc_dat = RESULTS_DIR / "gom_cum_va_khuyet.csv"
    if file_gc_dat.exists():
        df_gc_dat = pd.read_csv(file_gc_dat)
        from sklearn.preprocessing import StandardScaler
        from data.nap import nap_va_lam_sach_so_bo
        from data.tien_xu_ly import ma_hoa_du_lieu_bang
        from data.dien_khuyet import BoDienKhuyetLangGieng, BoDienKhuyetTrungViMot
        from models.giam_chieu import PCATuViet, goc_chinh

        df_raw = nap_va_lam_sach_so_bo()
        X_raw, y_raw, feat_names = ma_hoa_du_lieu_bang(df_raw)
        idx_hm = [i for i, c in enumerate(feat_names) if c in COT_HANG_MUC]

        mask_full = ~np.isnan(X_raw).any(axis=1)
        V_drop = PCATuViet(n_components=2).fit(StandardScaler().fit_transform(X_raw[mask_full])).components_.copy()

        X_med = BoDienKhuyetTrungViMot(cot_hang_muc_indices=idx_hm).fit_transform(X_raw)
        V_med = PCATuViet(n_components=2).fit(StandardScaler().fit_transform(X_med)).components_.copy()

        X_knn = BoDienKhuyetLangGieng(n_neighbors=5, cot_hang_muc_indices=idx_hm, chuan_hoa=True).fit_transform(X_raw)
        X_knn_s = StandardScaler().fit_transform(X_knn)
        V_knn = PCATuViet(n_components=2).fit(X_knn_s).components_.copy()

        for V in (V_drop, V_med):
            for ax_i in range(2):
                if np.dot(V[ax_i], V_knn[ax_i]) < 0:
                    V[ax_i] *= -1.0

        Z_knn = X_knn_s @ V_knn.T
        Z_med = X_knn_s @ V_med.T
        Z_drop = X_knn_s @ V_drop.T

        ang_dm = goc_chinh(V_drop, V_med)
        ang_dk = goc_chinh(V_drop, V_knn)
        ang_mk = goc_chinh(V_med, V_knn)

        fig, axes = plt.subplots(1, 2, figsize=(15, 6.5))
        axes[0].scatter(Z_drop[:, 0], Z_drop[:, 1], marker="^", s=32, alpha=0.45, color="#e76f51", label="Chiếu qua trục Drop (158 dòng)")
        axes[0].scatter(Z_med[:, 0], Z_med[:, 1], marker="s", s=26, alpha=0.40, color="#2a9d8f", label="Chiếu qua trục Median/Mode")
        axes[0].scatter(Z_knn[:, 0], Z_knn[:, 1], marker="o", s=22, alpha=0.45, color="#1d3557", label="Chiếu qua trục KNN Z-score (Tham chiếu)")
        axes[0].set_title("(a) Chồng 3 đám mây điểm sau khi chiếu qua 3 hệ trục PCA\n(Cùng dữ liệu đầu vào, căn chỉnh dấu trục PC1 & PC2)", fontsize=10.5, fontweight="bold")
        axes[0].set_xlabel("Thành phần chính 1 (PC1 - Z-score)", fontsize=10)
        axes[0].set_ylabel("Thành phần chính 2 (PC2 - Z-score)", fontsize=10)
        axes[0].legend(fontsize=8.5, loc="upper right")
        axes[0].grid(True, linestyle="--", alpha=0.5)

        for lbl, name_lbl, col_lbl, mk_lbl in [(1, "Mắc bệnh (ckd)", "#e63946", "o"), (0, "Không bệnh (notckd)", "#2a9d8f", "s")]:
            m = (y_raw == lbl)
            axes[1].scatter(Z_knn[m, 0], Z_knn[m, 1], c=col_lbl, marker=mk_lbl, s=42, alpha=0.45, label=name_lbl)

        scale = 4.6
        offsets = [
            (V_knn, "Trục KNN", "#1d3557", "-", (0.15, 0.35), (0.20, 0.25)),
            (V_med, "Trục Median", "#e07a5f", "--", (0.15, -0.05), (0.20, -0.15)),
            (V_drop, "Trục Drop", "#9b2226", "-.", (0.15, -0.45), (0.20, -0.55)),
        ]
        for V_b, name_b, col_b, ls_b, off1, off2 in offsets:
            p1 = [np.dot(V_b[0], V_knn[0]) * scale, np.dot(V_b[0], V_knn[1]) * scale]
            p2 = [np.dot(V_b[1], V_knn[0]) * scale, np.dot(V_b[1], V_knn[1]) * scale]
            axes[1].annotate("", xy=p1, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=col_b, lw=2.3, ls=ls_b))
            axes[1].annotate("", xy=p2, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=col_b, lw=2.0, ls=ls_b))
            axes[1].text(p1[0] + off1[0], p1[1] + off1[1], f"{name_b} (PC1)", color=col_b, fontsize=8.5, fontweight="bold")
            axes[1].text(p2[0] + off2[0], p2[1] + off2[1], f"{name_b} (PC2)", color=col_b, fontsize=8.5, fontweight="bold")

        axes[1].set_xlim(-4.5, 9.2)
        axes[1].set_ylim(-8.5, 5.8)
        axes[1].set_title(f"(b) Độ xoay các vector trục chính (k=2)\nGóc chính: Drop–Med={ang_dm:.1f}°, Drop–KNN={ang_dk:.1f}°, Med–KNN={ang_mk:.1f}°", fontsize=10.5, fontweight="bold")
        axes[1].set_xlabel("Trục tham chiếu PC1 (KNN)", fontsize=10)
        axes[1].set_ylabel("Trục tham chiếu PC2 (KNN)", fontsize=10)
        axes[1].legend(fontsize=8.5, loc="upper left")
        axes[1].grid(True, linestyle="--", alpha=0.5)

        plt.suptitle("HÌNH 11: ĐỐI CHIẾU 3 HỆ TRỤC PCA CHỒNG NHAU VÀ PHÂN TÁCH LỚP TRÊN MẶT PHẲNG 2D", fontsize=12, fontweight="bold")
        plt.tight_layout()
        h12 = FIGURES_DIR / "12_pca_3_he_truc_chong_nhau.png"
        plt.savefig(h12, dpi=300)
        plt.close()
        print(f" [4/8] Đã lưu: {h12}")

    # -----------------------------------------------------------------
    # 5. Góc lệch trục & RMSE chuẩn hóa khi xóa thêm 5%..20% ô (HÌNH 12)
    # -----------------------------------------------------------------
    file_xt = RESULTS_DIR / "xoa_them_o.csv"
    if file_xt.exists():
        df_xt = pd.read_csv(file_xt)
        fig, ax1 = plt.subplots(figsize=(10, 6))

        color1 = "#e63946"
        ax1.set_xlabel("Tỉ lệ ô xóa thêm ngẫu nhiên trên dữ liệu hoàn chỉnh (%)", fontsize=10, fontweight="bold")
        ax1.set_ylabel("Góc lệch hệ trục chính so với chuẩn (độ °)", color=color1, fontsize=10, fontweight="bold")
        l1 = ax1.plot(df_xt["ti_le_xoa"] * 100, df_xt["goc_lech_truc_chinh_do"], marker="o", color=color1, linewidth=2.5, label="Góc lệch hệ trục (độ °)")
        ax1.fill_between(
            df_xt["ti_le_xoa"] * 100,
            np.maximum(0, df_xt["goc_lech_truc_chinh_do"] - df_xt["goc_lech_std"]),
            df_xt["goc_lech_truc_chinh_do"] + df_xt["goc_lech_std"],
            color=color1, alpha=0.14
        )
        ax1.tick_params(axis="y", labelcolor=color1)
        ax1.set_ylim(0, 85)
        ax1.grid(True, linestyle="--", alpha=0.4)

        ax2 = ax1.twinx()
        color2 = "#1d3557"
        ax2.set_ylabel("RMSE chuẩn hóa cột số (độ lệch chuẩn σ)", color=color2, fontsize=10, fontweight="bold")
        l2 = ax2.plot(df_xt["ti_le_xoa"] * 100, df_xt["rmse_cot_so"], marker="s", linestyle="--", color=color2, linewidth=2.5, label="RMSE chuẩn hóa cột số (σ)")
        ax2.tick_params(axis="y", labelcolor=color2)
        ax2.set_ylim(0, 1.3)

        lines_all = l1 + l2
        labels_all = [l.get_label() for l in lines_all]
        ax1.legend(lines_all, labels_all, loc="upper left", fontsize=9.5)

        ang5 = float(df_xt[df_xt["ti_le_xoa"] == 0.05]["goc_lech_truc_chinh_do"].iloc[0])
        ang20 = float(df_xt[df_xt["ti_le_xoa"] == 0.20]["goc_lech_truc_chinh_do"].iloc[0])
        nrmse20 = float(df_xt[df_xt["ti_le_xoa"] == 0.20]["rmse_cot_so"].iloc[0])
        plt.title(
            f"HÌNH 12: ĐỐI CHỨNG CHÂN LÝ GỐC KHI XÓA 5%–20% Ô (158 DÒNG, LẶP 10 LẦN)\n"
            f"(Nhận xét: Góc lệch trục tăng từ {ang5:.1f}° lên {ang20:.1f}°; NRMSE cột số ở 20% = {nrmse20:.3f} σ)",
            fontsize=11, fontweight="bold", pad=12
        )
        fig.tight_layout()
        h10 = FIGURES_DIR / "10_goc_lech_khi_xoa_them_o.png"
        plt.savefig(h10, dpi=300)
        plt.close()
        print(f" [5/8] Đã lưu: {h10}")

    # -----------------------------------------------------------------
    # 6. Biểu đồ cột so sánh 8 Baselines và cô lập Hemoglobin (HÌNH 13)
    # -----------------------------------------------------------------
    file_bl = RESULTS_DIR / "so_sanh_baselines.csv"
    if file_bl.exists():
        df_bl = pd.read_csv(file_bl)
        plt.figure(figsize=(13, 6.2))
        x_indices = np.arange(len(df_bl))
        width = 0.36

        bars1 = plt.bar(
            x_indices - width/2, df_bl["f1_mean"], width, yerr=df_bl["f1_std"],
            label="F1-score (CKD)", color="#2a9d8f", capsize=4, edgecolor="#1d3557", alpha=0.9
        )
        bars2 = plt.bar(
            x_indices + width/2, df_bl["accuracy_mean"], width, yerr=df_bl["accuracy_std"],
            label="Accuracy", color="#e76f51", capsize=4, edgecolor="#1d3557", alpha=0.9
        )

        for bar in bars1:
            h = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., h + 0.015, f"{h:.3f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold")
        for bar in bars2:
            h = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., h + 0.015, f"{h:.3f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold")

        plt.xticks(x_indices, [m.split(". ", 1)[-1] for m in df_bl["mo_hinh"]], rotation=22, ha="right", fontsize=8.8)
        plt.ylabel("Điểm hiệu năng (0.0 – 1.0)", fontsize=10, fontweight="bold")
        plt.ylim(0.55, 1.07)

        f1_only = float(df_bl[df_bl["mo_hinh"].str.contains("CHỈ DÙNG")]["f1_mean"].iloc[0])
        f1_pca = float(df_bl[df_bl["mo_hinh"].str.contains("PCA")]["f1_mean"].iloc[0])
        plt.title(
            f"HÌNH 13: SO SÁNH 8 BASELINE BẮT BUỘC VÀ ĐỐI CHỨNG HEMOGLOBIN (n=50 LƯỢT)\n"
            f"(Nhận xét: Chỉ dùng Hemoglobin đạt F1={f1_only:.3f}; kNN + PCA(5) đạt đỉnh F1={f1_pca:.3f}, p=3.54e-7)",
            fontsize=11, fontweight="bold", pad=12
        )
        plt.legend(loc="lower right")
        plt.grid(axis="y", linestyle="--", alpha=0.5)
        plt.tight_layout()
        h11 = FIGURES_DIR / "11_so_sanh_baselines_bar.png"
        plt.savefig(h11, dpi=300)
        plt.close()
        print(f" [6/8] Đã lưu: {h11}")

    # -----------------------------------------------------------------
    # 7. Vị trí các bệnh nhân khuyết >= 5 ô trên mặt phẳng PCA (HÌNH 14)
    # -----------------------------------------------------------------
    if file_gc_dat.exists():
        plt.figure(figsize=(10, 6.8))
        plt.scatter(df_gc_dat[~df_gc_dat["khuyet_nhieu"]]["pc1"], df_gc_dat[~df_gc_dat["khuyet_nhieu"]]["pc2"],
                    c="#a8dadc", s=50, alpha=0.65, label="Ít ô khuyết (< 5 ô)", edgecolor="#457b9d")
        plt.scatter(df_gc_dat[df_gc_dat["khuyet_nhieu"]]["pc1"], df_gc_dat[df_gc_dat["khuyet_nhieu"]]["pc2"],
                    c="#e63946", s=100, marker="X", alpha=0.9, label="Khuyết nhiều (>= 5 ô) [93.8% ckd]", edgecolor="#1d3557")

        plt.title(
            "HÌNH 14: VỊ TRÍ BỆNH NHÂN KHUYẾT NHIỀU (>= 5 Ô) TRÊN MẶT PHẲNG PCA 2D\n"
            "(Phát hiện MNAR: 90/96 bệnh nhân khuyết nhiều thuộc nhóm CKD nặng)",
            fontsize=11, fontweight="bold", pad=12
        )
        plt.xlabel("Thành phần chính 1 (PC1 - Z-score)", fontsize=10)
        plt.ylabel("Thành phần chính 2 (PC2 - Z-score)", fontsize=10)
        plt.legend(fontsize=10)
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.tight_layout()
        h13 = FIGURES_DIR / "13_pca_benh_nhan_khuyet_nhieu.png"
        plt.savefig(h13, dpi=300)
        plt.close()
        print(f" [7/8] Đã lưu: {h13}")

    # -----------------------------------------------------------------
    # 8. Hướng mở rộng chiều sâu: 3 cơ chế (MCAR/MAR/MNAR) x 3 bộ điền + Đa lần (HÌNH 15)
    # -----------------------------------------------------------------
    file_mr = RESULTS_DIR / "mo_rong_3_co_che.csv"
    if file_mr.exists():
        df_mr = pd.read_csv(file_mr)
        fig, axes = plt.subplots(1, 2, figsize=(15, 6.2))
        colors_cc = {"MCAR": "#2a9d8f", "MAR": "#e9c46a", "MNAR": "#e63946"}
        ls_pp = {"median": ":", "knn": "-", "iterative": "--"}
        lbl_pp = {"median": "Median/Mode", "knn": "KNN Z-score", "iterative": "Lặp tự viết (Ridge/Logit)"}

        # Trái: Góc lệch theo tỉ lệ che dưới MCAR / MAR / MNAR cho KNN vs Iterative
        for cc in ["MCAR", "MAR", "MNAR"]:
            for pp in ["knn", "iterative"]:
                sub = df_mr[(df_mr["co_che"] == cc) & (df_mr["phuong_phap"] == pp)]
                axes[0].plot(
                    sub["ti_le_xoa"] * 100, sub["goc_lech_mean"],
                    marker="o" if pp == "knn" else "s",
                    color=colors_cc[cc], linestyle=ls_pp[pp], linewidth=2.2,
                    label=f"{cc} - {lbl_pp[pp]}"
                )
        axes[0].set_title("(a) Góc lệch trục PCA (k=5) theo 3 cơ chế khuyết", fontsize=11, fontweight="bold")
        axes[0].set_xlabel("Tỉ lệ ô che dấu (%)", fontsize=10)
        axes[0].set_ylabel("Góc lệch so với chân lý gốc (độ °)", fontsize=10)
        axes[0].set_ylim(10, 95)
        axes[0].grid(True, linestyle="--", alpha=0.5)
        axes[0].legend(fontsize=8.2, ncol=2)

        # Phải: NRMSE cột số của 4 phương pháp (kèm khoảng bất định Đa lần MI-5 trên MNAR vs MCAR)
        colors_pp = {"median": "#e76f51", "knn": "#1d3557", "iterative": "#2a9d8f", "multiple_mi5": "#8b5cf6"}
        names_pp = {"median": "Median/Mode", "knn": "KNN (Z-score)", "iterative": "Điền lặp (Ridge/Logit)", "multiple_mi5": "Đa lần MI (M=5)"}
        for cc, ls_c, alpha_c in [("MCAR", "-", 1.0), ("MNAR", "--", 0.85)]:
            for pp in ["knn", "iterative", "median"]:
                sub = df_mr[(df_mr["co_che"] == cc) & (df_mr["phuong_phap"] == pp)]
                axes[1].plot(
                    sub["ti_le_xoa"] * 100, sub["nrmse_mean"],
                    marker="o" if cc == "MCAR" else "^",
                    color=colors_pp[pp], linestyle=ls_c, linewidth=2.2, alpha=alpha_c,
                    label=f"{cc} - {names_pp[pp]}"
                )
        axes[1].set_title("(b) Sai số điền khuyết NRMSE cột số (MCAR vs MNAR)", fontsize=11, fontweight="bold")
        axes[1].set_xlabel("Tỉ lệ ô che dấu (%)", fontsize=10)
        axes[1].set_ylabel("NRMSE chuẩn hóa (đơn vị độ lệch chuẩn σ)", fontsize=10)
        axes[1].grid(True, linestyle="--", alpha=0.5)
        axes[1].legend(fontsize=8.2, ncol=2)

        plt.suptitle(
            "HÌNH 15: MỞ RỘNG CHIỀU SÂU – SO SÁNH 3 CƠ CHẾ (MCAR/MAR/MNAR) VÀ ĐIỀN KHUYẾT LẶP/ĐA LẦN\n"
            "(Nhận xét: KNN Z-score đạt NRMSE thấp nhất ở MCAR; dưới MNAR góc lệch tăng vọt lên > 80°)",
            fontsize=11.5, fontweight="bold"
        )
        plt.tight_layout()
        h15 = FIGURES_DIR / "15_mo_rong_3_co_che_va_da_lan.png"
        plt.savefig(h15, dpi=300)
        plt.close()
        print(f" [8/8] Đã lưu: {h15}")

    print(">> ĐÃ HOÀN TẤT SINH MỌI BIỂU ĐỒ THỰC NGHIỆM VÀO results/hinh/!")


if __name__ == "__main__":
    ve_hinh_tu_ket_qua()
