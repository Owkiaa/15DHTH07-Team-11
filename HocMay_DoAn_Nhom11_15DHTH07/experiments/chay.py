"""
Thí nghiệm chính toàn diện (B6, B7 & Mở rộng Hướng chiều sâu)
Đề tài DA-04: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn.
Lớp: 15DHTH07 - Nhóm 11

Bao gồm 6 cụm thí nghiệm chuẩn phương pháp luận (5-fold CV lặp 10 lần = 50 lần đo):
1. Thí nghiệm 3 nhánh điền khuyết x quét số chiều k = 2..24 qua RepeatedStratifiedKFold (5 x 10).
2. Đo góc chính giữa 3 hệ trục PCA (Drop vs Median, Drop vs KNN Z-score, Median vs KNN Z-score).
3. Thí nghiệm đối chứng chân lý gốc (158 dòng): Xóa thêm 5%..20%, RMSE chuẩn hóa theo std & ảnh hưởng từng cột.
4. Hướng mở rộng chiều sâu: Mô phỏng 3 cơ chế MCAR/MAR/MNAR x 3 bộ điền (Median, KNN, Lặp) + Đa lần (M=5).
5. So sánh 8 Baseline bắt buộc (gồm Median 24D, Sklearn KNNImputer+KNN, Decision Tree, cô lập Hemo) + Wilcoxon (n=50).
6. Gom cụm K-Means, tính ARI/Silhouette và phân tích cơ chế MNAR trên nhóm khuyết >= 5 ô.
"""

import argparse
import sys
import time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon
from sklearn.cluster import KMeans
from sklearn.impute import KNNImputer as SklearnKNNImputer
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from experiments.cau_hinh import (
    HAT_GIONG, SO_LAN_CHAY, SO_LAN_LAP, RESULTS_DIR, COT_HANG_MUC, COT_SO
)
from data.nap import nap_va_lam_sach_so_bo
from data.tien_xu_ly import ma_hoa_du_lieu_bang, ap_dung_duong_ong_tien_xu_ly
from data.dien_khuyet import (
    BoDienKhuyetLangGieng,
    BoDienKhuyetTrungViMot,
    BoDienKhuyetLap,
    BoDienKhuyetDaLan,
    gop_rubin,
)
from models.knn import KNNClassifierTuViet
from models.giam_chieu import PCATuViet, goc_chinh
from models.doi_chieu import MajorityClassBaseline, tinh_toan_cac_do_do

RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def _tao_mat_na_co_che(X_clean, ti_le, co_che, feature_names, rng):
    """
    Sinh mặt nạ xóa ô theo 3 cơ chế chuẩn thống kê:
    - MCAR: xác suất xóa đồng đều trên toàn ma trận.
    - MAR: xác suất xóa phụ thuộc biến quan sát được (hemo thấp hoặc age cao làm tăng tỉ lệ thiếu).
    - MNAR: xác suất xóa phụ thuộc trực tiếp vào mức độ cực trị của chính giá trị bị che.
    Đảm bảo tỉ lệ xóa trung bình gần đúng ti_le và mỗi hàng giữ ít nhất 1 ô hợp lệ.
    """
    n, p = X_clean.shape
    if co_che == "MCAR":
        mask = rng.random((n, p)) < ti_le
    elif co_che == "MAR":
        idx_hemo = feature_names.index("hemo")
        idx_age = feature_names.index("age")
        z_hemo = (X_clean[:, idx_hemo] - np.mean(X_clean[:, idx_hemo])) / max(np.std(X_clean[:, idx_hemo]), 1e-6)
        z_age = (X_clean[:, idx_age] - np.mean(X_clean[:, idx_age])) / max(np.std(X_clean[:, idx_age]), 1e-6)
        score = np.clip(-0.8 * z_hemo + 0.4 * z_age, -2.0, 2.5)
        raw_prob = np.exp(score)
        probs_row = np.clip(ti_le * raw_prob / np.mean(raw_prob), 0.01, 0.85)
        mask = rng.random((n, p)) < probs_row[:, None]
        # Không xóa chính 2 cột điều phối để giữ đúng giả định MAR (phụ thuộc biến đã biết)
        mask[:, idx_hemo] = False
        mask[:, idx_age] = False
    elif co_che == "MNAR":
        means = np.mean(X_clean, axis=0)
        stds = np.maximum(np.std(X_clean, axis=0), 1e-6)
        z_abs = np.clip(np.abs((X_clean - means) / stds), 0.0, 3.0)
        raw_prob = np.exp(1.1 * z_abs)
        probs = np.clip(ti_le * raw_prob / np.mean(raw_prob), 0.01, 0.85)
        mask = rng.random((n, p)) < probs
    else:
        raise ValueError(f"Cơ chế không hợp lệ: {co_che}")

    for i in range(n):
        if mask[i].all():
            mask[i, rng.integers(0, p)] = False
    return mask


def chay_thi_nghiem_3_nhanh(X, y, feature_names):
    """
    Thí nghiệm 1: So sánh 3 nhánh (drop, median, knn Z-score) qua 11 mốc k_pca
    trên RepeatedStratifiedKFold(5 folds x 10 repeats = 50 lần chạy).
    """
    print("\n" + "=" * 72)
    print(f"  [1/6] THÍ NGHIỆM 3 NHÁNH X QUÉT SỐ CHIỀU k ({SO_LAN_CHAY}-FOLD x {SO_LAN_LAP} LẦN = {SO_LAN_CHAY*SO_LAN_LAP} LẦN ĐO)")
    print("=" * 72)

    cac_nhanh = ["drop", "median", "knn"]
    cac_k = [2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 24]
    idx_hm = [i for i, c in enumerate(feature_names) if c in COT_HANG_MUC]

    rskf = RepeatedStratifiedKFold(n_splits=SO_LAN_CHAY, n_repeats=SO_LAN_LAP, random_state=HAT_GIONG)
    splits = list(rskf.split(X, y))

    ket_qua = []
    for nhanh in cac_nhanh:
        t_branch = time.time()
        fold_metrics = {k: {"acc": [], "f1": [], "prec": [], "rec": [], "auc": []} for k in cac_k}
        t_imput_pca = 0.0

        for train_idx, test_idx in splits:
            X_tr_raw, y_tr_raw = X[train_idx], y[train_idx]
            X_te_raw, y_te_raw = X[test_idx], y[test_idx]

            t0 = time.time()
            if nhanh == "drop":
                mask_tr = ~np.isnan(X_tr_raw).any(axis=1)
                mask_te = ~np.isnan(X_te_raw).any(axis=1)
                if np.sum(mask_tr) < 10 or np.sum(mask_te) < 2:
                    continue
                X_tr_imp, y_tr = X_tr_raw[mask_tr], y_tr_raw[mask_tr]
                X_te_imp, y_te = X_te_raw[mask_te], y_te_raw[mask_te]
            elif nhanh == "median":
                imp = BoDienKhuyetTrungViMot(cot_hang_muc_indices=idx_hm).fit(X_tr_raw)
                X_tr_imp = imp.transform(X_tr_raw)
                X_te_imp = imp.transform(X_te_raw)
                y_tr, y_te = y_tr_raw, y_te_raw
            else:
                imp = BoDienKhuyetLangGieng(
                    n_neighbors=5, weights="uniform", cot_hang_muc_indices=idx_hm, chuan_hoa=True
                ).fit(X_tr_raw)
                X_tr_imp = imp.transform(X_tr_raw)
                X_te_imp = imp.transform(X_te_raw)
                y_tr, y_te = y_tr_raw, y_te_raw

            scaler = StandardScaler().fit(X_tr_imp)
            X_tr_s = scaler.transform(X_tr_imp)
            X_te_s = scaler.transform(X_te_imp)

            pca_full = PCATuViet(n_components=24).fit(X_tr_s)
            Z_tr_full = pca_full.transform(X_tr_s)
            Z_te_full = pca_full.transform(X_te_s)
            t_imput_pca += time.time() - t0

            for k in cac_k:
                clf = KNNClassifierTuViet(n_neighbors=5, weights="uniform").fit(Z_tr_full[:, :k], y_tr)
                y_pred = clf.predict(Z_te_full[:, :k])
                y_prob = clf.predict_proba(Z_te_full[:, :k])
                m = tinh_toan_cac_do_do(y_te, y_pred, y_prob)
                fold_metrics[k]["acc"].append(m["accuracy"])
                fold_metrics[k]["f1"].append(m["f1"])
                fold_metrics[k]["prec"].append(m["precision"])
                fold_metrics[k]["rec"].append(m["recall"])
                fold_metrics[k]["auc"].append(m["auc"])

        tg_tb = (time.time() - t_branch) / len(cac_k)
        print(f">> Nhánh {nhanh.upper()} ({len(splits)} lượt):")
        for k in cac_k:
            fm = fold_metrics[k]
            row = {
                "nhanh": nhanh,
                "k_pca": k,
                "so_lan_do": len(fm["f1"]),
                "accuracy_mean": float(np.mean(fm["acc"])),
                "accuracy_std": float(np.std(fm["acc"])),
                "f1_mean": float(np.mean(fm["f1"])),
                "f1_std": float(np.std(fm["f1"])),
                "precision_mean": float(np.mean(fm["prec"])),
                "precision_std": float(np.std(fm["prec"])),
                "recall_mean": float(np.mean(fm["rec"])),
                "recall_std": float(np.std(fm["rec"])),
                "auc_mean": float(np.mean(fm["auc"])),
                "auc_std": float(np.std(fm["auc"])),
                "thoi_gian_giay": float(tg_tb),
            }
            ket_qua.append(row)
            if k in (2, 3, 5, 10, 24):
                print(f"  k={k:2d} | F1: {row['f1_mean']:.4f} ± {row['f1_std']:.4f} | Acc: {row['accuracy_mean']*100:.2f}% ± {row['accuracy_std']*100:.2f}%")

    df_res = pd.DataFrame(ket_qua)
    out_file = RESULTS_DIR / "ba_nhanh_quet_k.csv"
    df_res.to_csv(out_file, index=False, encoding="utf-8-sig")
    print(f">> Đã lưu kết quả 50 lần chạy vào: {out_file}")
    return df_res


def chay_thi_nghiem_goc_chinh(X, feature_names):
    """Thí nghiệm 2: Đo góc chính giữa 3 hệ trục PCA k = 1..10 (KNN dùng chuẩn hóa Z-score)."""
    print("\n" + "=" * 72)
    print("  [2/6] ĐO GÓC CHÍNH GIỮA 3 HỆ TRỤC PCA (KNN CÓ CHUẨN HÓA Z-SCORE)")
    print("=" * 72)

    idx_hm = [i for i, c in enumerate(feature_names) if c in COT_HANG_MUC]

    mask_complete = ~np.isnan(X).any(axis=1)
    X_drop_s = StandardScaler().fit_transform(X[mask_complete])
    V_drop = PCATuViet(n_components=10).fit(X_drop_s).components_

    X_med = BoDienKhuyetTrungViMot(cot_hang_muc_indices=idx_hm).fit_transform(X)
    V_med = PCATuViet(n_components=10).fit(StandardScaler().fit_transform(X_med)).components_

    X_knn = BoDienKhuyetLangGieng(
        n_neighbors=5, cot_hang_muc_indices=idx_hm, chuan_hoa=True
    ).fit_transform(X)
    pca_knn = PCATuViet(n_components=24).fit(StandardScaler().fit_transform(X_knn))
    V_knn = pca_knn.components_[:10]

    ket_qua_goc = []
    print(f"{'Số chiều k':<10} | {'Drop vs Median':<16} | {'Drop vs KNN':<16} | {'Median vs KNN':<16}")
    print("-" * 68)
    for k in range(1, 11):
        dm = goc_chinh(V_drop[:k], V_med[:k])
        dk = goc_chinh(V_drop[:k], V_knn[:k])
        mk = goc_chinh(V_med[:k], V_knn[:k])
        ket_qua_goc.append({
            "k": k,
            "goc_drop_median": dm,
            "goc_drop_knn": dk,
            "goc_median_knn": mk,
        })
        print(f"k = {k:<6} | {dm:<15.2f}° | {dk:<15.2f}° | {mk:<15.2f}°")

    df_goc = pd.DataFrame(ket_qua_goc)
    df_goc.to_csv(RESULTS_DIR / "goc_chinh_3_nhanh.csv", index=False, encoding="utf-8-sig")

    df_var = pd.DataFrame({
        "thanh_phan": [f"PC{i+1}" for i in range(len(pca_knn.explained_variance_ratio_))],
        "phuong_sai_giai_thich": pca_knn.explained_variance_ratio_,
        "phuong_sai_tich_luy": np.cumsum(pca_knn.explained_variance_ratio_),
    })
    df_var.to_csv(RESULTS_DIR / "phuong_sai_tich_luy.csv", index=False, encoding="utf-8-sig")
    print(f">> Đã lưu góc chính và Scree Plot vào: {RESULTS_DIR}")
    return df_goc


def chay_thi_nghiem_xoa_them_o(X, feature_names):
    """
    Thí nghiệm 3: Đối chứng chân lý gốc trên 158 dòng hoàn chỉnh (xóa 5%..20% x 10 lần).
    Tính RMSE CHUẨN HÓA theo độ lệch chuẩn từng cột (Normalized RMSE), tỉ lệ sai hạng mục,
    góc lệch trục chính PCA (k=5) và định lượng cột chịu ảnh hưởng nặng nhất (sai_so_theo_cot.csv).
    """
    print("\n" + "=" * 72)
    print("  [3/6] THÍ NGHIỆM ĐỐI CHỨNG CHÂN LÝ GỐC (RMSE CHUẨN HÓA & PHÂN TÍCH TỪNG CỘT)")
    print("=" * 72)

    mask_complete = ~np.isnan(X).any(axis=1)
    X_clean = X[mask_complete].copy()

    idx_hm = [i for i, c in enumerate(feature_names) if c in COT_HANG_MUC]
    idx_num = [i for i, c in enumerate(feature_names) if c in COT_SO]
    std_num = np.maximum(np.std(X_clean[:, idx_num], axis=0), 1e-6)
    std_all = np.maximum(np.std(X_clean, axis=0), 1e-6)

    V_goc = PCATuViet(n_components=5).fit(StandardScaler().fit_transform(X_clean)).components_

    ti_le_xoa_list = [0.0, 0.05, 0.10, 0.15, 0.20]
    ket_qua_xoa = []
    rng = np.random.default_rng(HAT_GIONG)

    # Tích lũy sai số từng cột ở mức 20%
    col_sq_err_sum = np.zeros(len(feature_names))
    col_cnt = np.zeros(len(feature_names), dtype=int)

    for tl in ti_le_xoa_list:
        if tl == 0.0:
            ket_qua_xoa.append({
                "ti_le_xoa": 0.0,
                "goc_lech_truc_chinh_do": 0.0,
                "goc_lech_std": 0.0,
                "rmse_cot_so": 0.0,
                "rmse_std": 0.0,
                "ti_le_sai_hang_muc_pct": 0.0,
                "sai_hm_std": 0.0,
            })
            continue

        goc_runs, rmse_runs, sai_hm_runs = [], [], []
        for _ in range(SO_LAN_LAP):
            mask_delete = _tao_mat_na_co_che(X_clean, tl, "MCAR", feature_names, rng)
            X_corrupted = X_clean.copy()
            X_corrupted[mask_delete] = np.nan

            imputer = BoDienKhuyetLangGieng(
                n_neighbors=5, cot_hang_muc_indices=idx_hm, chuan_hoa=True
            )
            X_filled = imputer.fit_transform(X_corrupted)

            num_mask = mask_delete[:, idx_num]
            if np.sum(num_mask) > 0:
                diff_norm = (X_filled[:, idx_num] - X_clean[:, idx_num]) / std_num
                rmse_norm = float(np.sqrt(np.mean((diff_norm[num_mask]) ** 2)))
            else:
                rmse_norm = 0.0

            hm_mask = mask_delete[:, idx_hm]
            if np.sum(hm_mask) > 0:
                sai_hm = float(np.mean(X_filled[:, idx_hm][hm_mask] != X_clean[:, idx_hm][hm_mask]) * 100.0)
            else:
                sai_hm = 0.0

            if abs(tl - 0.20) < 1e-9:
                for j in range(len(feature_names)):
                    mj = mask_delete[:, j]
                    if np.any(mj):
                        col_sq_err_sum[j] += float(np.sum(((X_filled[mj, j] - X_clean[mj, j]) / std_all[j]) ** 2))
                        col_cnt[j] += int(np.sum(mj))

            V_new = PCATuViet(n_components=5).fit(StandardScaler().fit_transform(X_filled)).components_
            goc_runs.append(goc_chinh(V_goc, V_new))
            rmse_runs.append(rmse_norm)
            sai_hm_runs.append(sai_hm)

        ket_qua_xoa.append({
            "ti_le_xoa": tl,
            "goc_lech_truc_chinh_do": float(np.mean(goc_runs)),
            "goc_lech_std": float(np.std(goc_runs)),
            "rmse_cot_so": float(np.mean(rmse_runs)),
            "rmse_std": float(np.std(rmse_runs)),
            "ti_le_sai_hang_muc_pct": float(np.mean(sai_hm_runs)),
            "sai_hm_std": float(np.std(sai_hm_runs)),
        })
        print(
            f"Xóa {tl*100:4.0f}% | Góc lệch: {np.mean(goc_runs):5.2f}° ± {np.std(goc_runs):4.2f}° "
            f"| RMSE chuẩn hóa: {np.mean(rmse_runs):.4f} ± {np.std(rmse_runs):.4f} "
            f"| Sai HM: {np.mean(sai_hm_runs):5.2f}%"
        )

    df_xoa = pd.DataFrame(ket_qua_xoa)
    df_xoa.to_csv(RESULTS_DIR / "xoa_them_o.csv", index=False, encoding="utf-8-sig")

    # Phân tích riêng từng cột (xóa 20% trên từng cột riêng lẻ để đo độ xoay trục riêng)
    col_rows = []
    X_clean_s = StandardScaler().fit_transform(X_clean)
    pc_loadings = np.abs(V_goc).max(axis=0)
    for j, col in enumerate(feature_names):
        nrmse_20 = float(np.sqrt(col_sq_err_sum[j] / max(col_cnt[j], 1)))
        ang_cols = []
        for r_idx in range(5):
            Xc_col = X_clean.copy()
            del_j = rng.random(len(X_clean)) < 0.20
            Xc_col[del_j, j] = np.nan
            Xf_col = BoDienKhuyetLangGieng(
                n_neighbors=5, cot_hang_muc_indices=idx_hm, chuan_hoa=True
            ).fit_transform(Xc_col)
            V_c = PCATuViet(n_components=5).fit(StandardScaler().fit_transform(Xf_col)).components_
            ang_cols.append(goc_chinh(V_goc, V_c))
        col_rows.append({
            "thuoc_tinh": col,
            "nhom": "Số" if col in COT_SO else "Hạng mục",
            "phuong_sai_goc": float(np.var(X_clean[:, j])),
            "do_lech_chuan_goc": float(np.std(X_clean[:, j])),
            "loading_toi_da_pc1_pc5": float(pc_loadings[j]),
            "nrmse_xoa_20pct": nrmse_20,
            "goc_lech_truc_khi_xoa_rieng_20pct": float(np.mean(ang_cols)),
            "ti_le_khuyet_that_pct": float(np.isnan(X[:, j]).mean() * 100.0),
        })
    df_col = pd.DataFrame(col_rows).sort_values("nrmse_xoa_20pct", ascending=False)
    df_col.to_csv(RESULTS_DIR / "sai_so_theo_cot.csv", index=False, encoding="utf-8-sig")
    top_col = df_col.iloc[0]
    print(
        f">> Cột có NRMSE cao nhất khi xóa 20%: {top_col['thuoc_tinh']} "
        f"(NRMSE={top_col['nrmse_xoa_20pct']:.4f}, phương sai gốc={top_col['phuong_sai_goc']:.2f})"
    )
    return df_xoa


def chay_mo_rong_3_co_che_va_da_lan(X, y, feature_names):
    """
    Thí nghiệm 4 (Phần mở rộng Hướng chiều sâu - DA-04):
    - So sánh 3 cơ chế khuyết (MCAR, MAR, MNAR) x 4 tỉ lệ (5%, 10%, 15%, 20%)
      x 3 phương pháp điền đơn (Median/Mode, KNN Z-score, Lặp tự viết) + Đa lần (M=5).
    - Báo cáo góc lệch trục chính so với chân lý gốc, RMSE chuẩn hóa cột số, tỉ lệ sai hạng mục
      và độ bất định (between_std) từ quy tắc Rubin của điền khuyết đa lần.
    """
    print("\n" + "=" * 72)
    print("  [4/6] HƯỚNG MỞ RỘNG CHIỀU SÂU: 3 CƠ CHẾ (MCAR/MAR/MNAR) & ĐIỀN LẶP / ĐA LẦN")
    print("=" * 72)

    mask_complete = ~np.isnan(X).any(axis=1)
    X_clean = X[mask_complete].copy()
    idx_hm = [i for i, c in enumerate(feature_names) if c in COT_HANG_MUC]
    idx_num = [i for i, c in enumerate(feature_names) if c in COT_SO]
    std_num = np.maximum(np.std(X_clean[:, idx_num], axis=0), 1e-6)
    V_goc = PCATuViet(n_components=5).fit(StandardScaler().fit_transform(X_clean)).components_

    rng = np.random.default_rng(HAT_GIONG + 99)
    co_che_list = ["MCAR", "MAR", "MNAR"]
    ti_le_list = [0.05, 0.10, 0.15, 0.20]
    phuong_phap_list = ["median", "knn", "iterative", "multiple_mi5"]

    rows = []
    for cc in co_che_list:
        for tl in ti_le_list:
            acc_store = {pp: {"goc": [], "rmse": [], "hm": [], "bet_std": []} for pp in phuong_phap_list}
            for rep in range(5):
                m_del = _tao_mat_na_co_che(X_clean, tl, cc, feature_names, rng)
                X_corr = X_clean.copy()
                X_corr[m_del] = np.nan
                num_m = m_del[:, idx_num]
                hm_m = m_del[:, idx_hm]

                # 1. Median/Mode
                Xf_med = BoDienKhuyetTrungViMot(cot_hang_muc_indices=idx_hm).fit_transform(X_corr)
                # 2. KNN Z-score
                Xf_knn = BoDienKhuyetLangGieng(n_neighbors=5, cot_hang_muc_indices=idx_hm, chuan_hoa=True).fit_transform(X_corr)
                # 3. Iterative Lặp
                Xf_it = BoDienKhuyetLap(max_iter=8, reg_alpha=1.0, cot_hang_muc_indices=idx_hm).fit_transform(X_corr)

                for pp_name, Xf in [("median", Xf_med), ("knn", Xf_knn), ("iterative", Xf_it)]:
                    rmse_n = float(np.sqrt(np.mean((((Xf[:, idx_num] - X_clean[:, idx_num]) / std_num)[num_m]) ** 2))) if np.any(num_m) else 0.0
                    hm_e = float(np.mean(Xf[:, idx_hm][hm_m] != X_clean[:, idx_hm][hm_m]) * 100.0) if np.any(hm_m) else 0.0
                    Vn = PCATuViet(n_components=5).fit(StandardScaler().fit_transform(Xf)).components_
                    acc_store[pp_name]["goc"].append(goc_chinh(V_goc, Vn))
                    acc_store[pp_name]["rmse"].append(rmse_n)
                    acc_store[pp_name]["hm"].append(hm_e)
                    acc_store[pp_name]["bet_std"].append(0.0)

                # 4. Multiple Imputation (M=5)
                da_lan = BoDienKhuyetDaLan(
                    n_imputations=5, max_iter=6, reg_alpha=1.0,
                    cot_hang_muc_indices=idx_hm, seed=HAT_GIONG + rep * 17 + int(tl * 100)
                ).fit(X_corr)
                mats = da_lan.transform_nhieu(X_corr)
                gocs_m, rmses_m, hms_m = [], [], []
                for Xm in mats:
                    rn = float(np.sqrt(np.mean((((Xm[:, idx_num] - X_clean[:, idx_num]) / std_num)[num_m]) ** 2))) if np.any(num_m) else 0.0
                    he = float(np.mean(Xm[:, idx_hm][hm_m] != X_clean[:, idx_hm][hm_m]) * 100.0) if np.any(hm_m) else 0.0
                    Vm = PCATuViet(n_components=5).fit(StandardScaler().fit_transform(Xm)).components_
                    gocs_m.append(goc_chinh(V_goc, Vm))
                    rmses_m.append(rn)
                    hms_m.append(he)
                rub_goc = gop_rubin(gocs_m)
                acc_store["multiple_mi5"]["goc"].append(rub_goc["mean"])
                acc_store["multiple_mi5"]["rmse"].append(float(np.mean(rmses_m)))
                acc_store["multiple_mi5"]["hm"].append(float(np.mean(hms_m)))
                acc_store["multiple_mi5"]["bet_std"].append(rub_goc["between_std"])

            for pp in phuong_phap_list:
                d = acc_store[pp]
                rows.append({
                    "co_che": cc,
                    "ti_le_xoa": tl,
                    "phuong_phap": pp,
                    "goc_lech_mean": float(np.mean(d["goc"])),
                    "goc_lech_std": float(np.std(d["goc"])),
                    "nrmse_mean": float(np.mean(d["rmse"])),
                    "nrmse_std": float(np.std(d["rmse"])),
                    "sai_hm_pct": float(np.mean(d["hm"])),
                    "rubin_between_std_goc": float(np.mean(d["bet_std"])),
                })
        sub = [r for r in rows if r["co_che"] == cc and r["ti_le_xoa"] == 0.20]
        msg = " | ".join(f"{r['phuong_phap']}: góc={r['goc_lech_mean']:.1f}°, NRMSE={r['nrmse_mean']:.3f}" for r in sub)
        print(f"  [{cc} @ 20%] {msg}")

    df_mr = pd.DataFrame(rows)
    df_mr.to_csv(RESULTS_DIR / "mo_rong_3_co_che.csv", index=False, encoding="utf-8-sig")
    print(f">> Đã lưu kết quả mở rộng 3 cơ chế vào: {RESULTS_DIR / 'mo_rong_3_co_che.csv'}")
    return df_mr


def chay_thi_nghiem_baselines_va_hemo(X, y, feature_names):
    """
    Thí nghiệm 5: So sánh đủ 8 mô hình Baseline bắt buộc & đối chứng Hemoglobin
    qua RepeatedStratifiedKFold(5 folds x 10 repeats = 50 lần đo) + kiểm định Wilcoxon.
    """
    print("\n" + "=" * 72)
    print(f"  [5/6] SO SÁNH 8 BASELINE BẮT BUỘC, CÔ LẬP HEMOGLOBIN & WILCOXON (n={SO_LAN_CHAY*SO_LAN_LAP})")
    print("=" * 72)

    rskf = RepeatedStratifiedKFold(n_splits=SO_LAN_CHAY, n_repeats=SO_LAN_LAP, random_state=HAT_GIONG)
    idx_hemo = feature_names.index("hemo")
    idx_hm = [i for i, c in enumerate(feature_names) if c in COT_HANG_MUC]

    mo_hinh_names = [
        "1. Đoán lớp đa số (ckd)",
        "2. kNN tự viết (Trung vị, 24 chiều gốc)",
        "3. Sklearn KNNImputer + KNeighbors (24 chiều)",
        "4. kNN tự viết (Điền KNN, 24 chiều gốc)",
        "5. kNN tự viết + PCA (k=5, Điền KNN)",
        "6. Cây quyết định (Decision Tree Gini)",
        "7. Mô hình BỎ Hemoglobin (23 đặc trưng)",
        "8. Mô hình CHỈ DÙNG Hemoglobin (1 đặc trưng)",
    ]
    scores = {name: {"acc": [], "f1": [], "rec": [], "prec": [], "cm": np.zeros((2, 2), dtype=int)} for name in mo_hinh_names}

    for train_idx, test_idx in rskf.split(X, y):
        X_tr, y_tr = X[train_idx], y[train_idx]
        X_te, y_te = X[test_idx], y[test_idx]

        # Pipeline điền Trung vị -> StandardScaler
        X_tr_med, X_te_med, _, _, _ = ap_dung_duong_ong_tien_xu_ly(
            X_tr, X_te, chien_luoc="median", chuan_hoa=True, n_pca=None, danh_sach_dac_trung=feature_names
        )
        # Pipeline điền KNN Z-score tự viết -> StandardScaler
        X_tr_knn, X_te_knn, _, _, _ = ap_dung_duong_ong_tien_xu_ly(
            X_tr, X_te, chien_luoc="knn", k_impute=5, chuan_hoa=True, n_pca=None, danh_sach_dac_trung=feature_names
        )
        # Pipeline Scikit-learn StandardScaler -> KNNImputer -> StandardScaler
        sc_pre = StandardScaler().fit(X_tr)
        sk_imp = SklearnKNNImputer(n_neighbors=5).fit(sc_pre.transform(X_tr))
        X_tr_sk_pre = sc_pre.inverse_transform(sk_imp.transform(sc_pre.transform(X_tr)))
        X_te_sk_pre = sc_pre.inverse_transform(sk_imp.transform(sc_pre.transform(X_te)))
        sc_sk = StandardScaler().fit(X_tr_sk_pre)
        X_tr_sk, X_te_sk = sc_sk.transform(X_tr_sk_pre), sc_sk.transform(X_te_sk_pre)

        def _rec(name, pred):
            m = tinh_toan_cac_do_do(y_te, pred)
            scores[name]["acc"].append(m["accuracy"])
            scores[name]["f1"].append(m["f1"])
            scores[name]["rec"].append(m["recall"])
            scores[name]["prec"].append(m["precision"])
            scores[name]["cm"] += np.array(m["confusion_matrix"], dtype=int)

        # 1. Majority
        _rec("1. Đoán lớp đa số (ckd)", MajorityClassBaseline().fit(X_tr_knn, y_tr).predict(X_te_knn))
        # 2. kNN Median 24D
        _rec("2. kNN tự viết (Trung vị, 24 chiều gốc)", KNNClassifierTuViet(n_neighbors=5).fit(X_tr_med, y_tr).predict(X_te_med))
        # 3. Sklearn KNNImputer + KNeighbors 24D
        _rec("3. Sklearn KNNImputer + KNeighbors (24 chiều)", KNeighborsClassifier(n_neighbors=5).fit(X_tr_sk, y_tr).predict(X_te_sk))
        # 4. kNN Tự viết + Điền KNN 24D
        _rec("4. kNN tự viết (Điền KNN, 24 chiều gốc)", KNNClassifierTuViet(n_neighbors=5).fit(X_tr_knn, y_tr).predict(X_te_knn))
        # 5. kNN Tự viết + PCA k=5
        pca5 = PCATuViet(n_components=5).fit(X_tr_knn)
        _rec("5. kNN tự viết + PCA (k=5, Điền KNN)", KNNClassifierTuViet(n_neighbors=5).fit(pca5.transform(X_tr_knn), y_tr).predict(pca5.transform(X_te_knn)))
        # 6. Decision Tree
        _rec("6. Cây quyết định (Decision Tree Gini)", DecisionTreeClassifier(criterion="gini", max_depth=4, random_state=HAT_GIONG).fit(X_tr_knn, y_tr).predict(X_te_knn))
        # 7. Bỏ Hemoglobin (23 đặc trưng)
        cols_nh = [i for i in range(X.shape[1]) if i != idx_hemo]
        _rec("7. Mô hình BỎ Hemoglobin (23 đặc trưng)", KNNClassifierTuViet(n_neighbors=5).fit(X_tr_knn[:, cols_nh], y_tr).predict(X_te_knn[:, cols_nh]))
        # 8. Chỉ dùng Hemoglobin (1 đặc trưng)
        _rec("8. Mô hình CHỈ DÙNG Hemoglobin (1 đặc trưng)", KNNClassifierTuViet(n_neighbors=5).fit(X_tr_knn[:, [idx_hemo]], y_tr).predict(X_te_knn[:, [idx_hemo]]))

    base_knn_f1 = scores["4. kNN tự viết (Điền KNN, 24 chiều gốc)"]["f1"]
    base_med_f1 = scores["2. kNN tự viết (Trung vị, 24 chiều gốc)"]["f1"]

    def _safe_wilcoxon(a, b):
        diff = np.array(a) - np.array(b)
        if np.all(diff == 0):
            return 1.0
        try:
            _, p = wilcoxon(a, b)
            return float(p)
        except Exception:
            return 1.0

    ket_qua_base, cm_rows = [], []
    for name in mo_hinh_names:
        s = scores[name]
        f1_vals = s["f1"]
        p_vs_knn = _safe_wilcoxon(f1_vals, base_knn_f1)
        p_vs_med = _safe_wilcoxon(f1_vals, base_med_f1)
        cm = s["cm"]
        row = {
            "mo_hinh": name,
            "accuracy_mean": float(np.mean(s["acc"])),
            "accuracy_std": float(np.std(s["acc"])),
            "f1_mean": float(np.mean(f1_vals)),
            "f1_std": float(np.std(f1_vals)),
            "recall_mean": float(np.mean(s["rec"])),
            "recall_std": float(np.std(s["rec"])),
            "precision_mean": float(np.mean(s["prec"])),
            "precision_std": float(np.std(s["prec"])),
            "p_value_wilcoxon": p_vs_knn,
            "p_value_vs_median": p_vs_med,
        }
        ket_qua_base.append(row)
        cm_rows.append({
            "mo_hinh": name,
            "tn_tong_50_lan": int(cm[0, 0]),
            "fp_tong_50_lan": int(cm[0, 1]),
            "fn_tong_50_lan": int(cm[1, 0]),
            "tp_tong_50_lan": int(cm[1, 1]),
            "tn_tb_10_repeats": float(cm[0, 0] / SO_LAN_LAP),
            "fp_tb_10_repeats": float(cm[0, 1] / SO_LAN_LAP),
            "fn_tb_10_repeats": float(cm[1, 0] / SO_LAN_LAP),
            "tp_tb_10_repeats": float(cm[1, 1] / SO_LAN_LAP),
        })
        print(f"{name:<48} | F1: {row['f1_mean']:.4f} ± {row['f1_std']:.4f} | Acc: {row['accuracy_mean']*100:.2f}% | p={p_vs_knn:.2e}")

    pd.DataFrame(ket_qua_base).to_csv(RESULTS_DIR / "so_sanh_baselines.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(cm_rows).to_csv(RESULTS_DIR / "tong_hop_ma_tran_nham_lan.csv", index=False, encoding="utf-8-sig")
    print(f">> Đã lưu so sánh Baselines & ma trận nhầm lẫn vào: {RESULTS_DIR}")
    return pd.DataFrame(ket_qua_base)


def chay_gom_cum_va_phan_tich_khuyet(X, y, feature_names):
    """Thí nghiệm 6: Gom cụm K-Means (k=2) trên PCA 2D & phân tích dòng khuyết >= 5 ô (MNAR)."""
    print("\n" + "=" * 72)
    print("  [6/6] GOM CỤM K-MEANS & PHÂN TÍCH BỆNH NHÂN KHUYẾT NHIỀU (>= 5 Ô)")
    print("=" * 72)

    idx_hm = [i for i, c in enumerate(feature_names) if c in COT_HANG_MUC]
    X_filled = BoDienKhuyetLangGieng(
        n_neighbors=5, cot_hang_muc_indices=idx_hm, chuan_hoa=True
    ).fit_transform(X)
    X_scaled = StandardScaler().fit_transform(X_filled)
    X_pca2 = PCATuViet(n_components=2).fit_transform(X_scaled)

    km = KMeans(n_clusters=2, random_state=HAT_GIONG, n_init=10).fit(X_pca2)
    labels_km = km.labels_
    # Quy ước Cụm 1 luôn là cụm có tỉ lệ mắc bệnh CKD cao hơn
    if np.mean(y[labels_km == 0]) > np.mean(y[labels_km == 1]):
        labels_km = 1 - labels_km

    ari = float(adjusted_rand_score(y, labels_km))
    sil = float(silhouette_score(X_pca2, labels_km))

    so_khuyet_dong = np.isnan(X).sum(axis=1)
    mask_khuyet_nhieu = so_khuyet_dong >= 5
    ti_le_ckd = float(np.mean(y[mask_khuyet_nhieu]) * 100.0)

    print(f">> ARI K-Means k=2 vs nhãn thật: {ari:.4f} | Silhouette: {sil:.4f}")
    print(f">> Bệnh nhân khuyết >= 5 ô: {int(np.sum(mask_khuyet_nhieu))}/400 ({ti_le_ckd:.1f}% mắc ckd)")

    df_cluster = pd.DataFrame({
        "pc1": X_pca2[:, 0],
        "pc2": X_pca2[:, 1],
        "nhan_that": y,
        "nhan_cum_kmeans": labels_km,
        "so_o_khuyet": so_khuyet_dong,
        "khuyet_nhieu": mask_khuyet_nhieu,
    })
    df_cluster.to_csv(RESULTS_DIR / "gom_cum_va_khuyet.csv", index=False, encoding="utf-8-sig")

    pd.DataFrame([{
        "ari": ari,
        "silhouette": sil,
        "so_khuyet_nhieu": int(np.sum(mask_khuyet_nhieu)),
        "ckd_trong_khuyet_nhieu": int(np.sum(y[mask_khuyet_nhieu] == 1)),
        "cum1_trong_khuyet_nhieu": int(np.sum(labels_km[mask_khuyet_nhieu] == 1)),
        "cum1_tong": int(np.sum(labels_km == 1)),
        "cum1_ckd": int(np.sum((labels_km == 1) & (y == 1))),
    }]).to_csv(RESULTS_DIR / "tong_ket_gom_cum.csv", index=False, encoding="utf-8-sig")
    return df_cluster


def chay_tat_ca():
    print(">>> KHỞI ĐỘNG CHUỖI THỰC NGHIỆM ĐỀ TÀI DA-04 (5-FOLD x 10 REPEATS + MỞ RỘNG) <<<")
    df = nap_va_lam_sach_so_bo()
    X, y, feature_names = ma_hoa_du_lieu_bang(df)

    chay_thi_nghiem_3_nhanh(X, y, feature_names)
    chay_thi_nghiem_goc_chinh(X, feature_names)
    chay_thi_nghiem_xoa_them_o(X, feature_names)
    chay_mo_rong_3_co_che_va_da_lan(X, y, feature_names)
    chay_thi_nghiem_baselines_va_hemo(X, y, feature_names)
    chay_gom_cum_va_phan_tich_khuyet(X, y, feature_names)

    print("\n" + "=" * 72)
    print(">>> TOÀN BỘ 6 CỤM THỰC NGHIỆM ĐÃ HOÀN TẤT VÀ LƯU VÀO RESULTS/ <<<")
    print("=" * 72)


def chay_ba_nhanh():
    print(">>> KHỞI ĐỘNG THÍ NGHIỆM 3 NHÁNH & GÓC CHÍNH PCA ĐỀ TÀI DA-04 <<<")
    df = nap_va_lam_sach_so_bo()
    X, y, feature_names = ma_hoa_du_lieu_bang(df)
    chay_thi_nghiem_3_nhanh(X, y, feature_names)
    chay_thi_nghiem_goc_chinh(X, feature_names)
    print("\n" + "=" * 72)
    print(">>> ĐÃ HOÀN TẤT THÍ NGHIỆM 3 NHÁNH & GÓC CHÍNH (results/) <<<")
    print("=" * 72)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chạy chuỗi thực nghiệm đề tài DA-04")
    parser.add_argument("--tat-ca", action="store_true", help="Chạy toàn bộ 6 hạng mục thực nghiệm")
    parser.add_argument("--ba-nhanh", action="store_true", help="Chỉ chạy thí nghiệm 3 nhánh quét k và góc chính PCA")
    args = parser.parse_args()
    if args.ba_nhanh and not args.tat_ca:
        chay_ba_nhanh()
    else:
        chay_tat_ca()
