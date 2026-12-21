"""
Script huấn luyện sẵn và lưu trữ ngoại tuyến toàn bộ mô hình & cache khám phá
cho Web App DA-04 (Offline-first, zero training inside HTTP GET handlers).
Lớp: 15DHTH07 - Nhóm 11
"""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.impute import KNNImputer
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from data.dien_khuyet import BoDienKhuyetLangGieng, BoDienKhuyetTrungViMot
from data.nap import nap_va_lam_sach_so_bo
from data.tien_xu_ly import ma_hoa_du_lieu_bang
from experiments.cau_hinh import COT_HANG_MUC, COT_MUC_TIEU, COT_SO, MODELS_DIR
from models.giam_chieu import PCATuViet, goc_chinh
from models.knn import KNNClassifierTuViet


def _tao_diem_scatter(Z_2d: np.ndarray, y_sub: np.ndarray, ids_sub: list, df_sub: pd.DataFrame) -> list:
    ket_qua = []
    for pos, row_id in enumerate(ids_sub):
        row = df_sub.iloc[pos]
        hemo_val = None if pd.isna(row.get("hemo")) else round(float(row["hemo"]), 2)
        sc_val = None if pd.isna(row.get("sc")) else round(float(row["sc"]), 2)
        khuyet_cnt = int(row.drop(labels=[COT_MUC_TIEU], errors="ignore").isna().sum())
        ket_qua.append({
            "id": int(row_id),
            "x": round(float(Z_2d[pos, 0]), 4),
            "y": round(float(Z_2d[pos, 1]), 4),
            "nhan": "ckd" if int(y_sub[pos]) == 1 else "notckd",
            "hemo": hemo_val,
            "sc": sc_val,
            "khuyet": khuyet_cnt,
        })
    return ket_qua


def huan_luyen_va_luu_toan_bo():
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    print(">> Đang nạp dữ liệu CKD cho Web App...")
    df = nap_va_lam_sach_so_bo()
    X, y, danh_sach_dac_trung = ma_hoa_du_lieu_bang(df)
    cot_hm_indices = [danh_sach_dac_trung.index(c) for c in COT_HANG_MUC if c in danh_sach_dac_trung]

    # 1. Bộ điền khuyết KNN tự viết có chuẩn hóa Z-score trước khi tính khoảng cách nan-Euclidean
    print(">> Fitting BoDienKhuyetLangGieng (k=5, chuan_hoa=True)...")
    imputer = BoDienKhuyetLangGieng(
        n_neighbors=5,
        weights="uniform",
        cot_hang_muc_indices=cot_hm_indices,
        chuan_hoa=True,
    )
    X_imputed = imputer.fit_transform(X)
    np.savez(
        MODELS_DIR / "imputer.npz",
        X_train=imputer.X_train_,
        X_train_scaled=imputer.X_train_scaled_,
        cot_trung_vi=imputer.cot_trung_vi_,
        n_neighbors=np.array(imputer.n_neighbors, dtype=np.int64),
        cot_hang_muc_indices=np.array(cot_hm_indices, dtype=np.int64),
        mean_pre=imputer.mean_,
        scale_pre=imputer.scale_,
    )

    # 2. Chuẩn hóa Z-score sau điền khuyết
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_imputed)
    np.savez(MODELS_DIR / "scaler.npz", mean=scaler.mean_, scale=scaler.scale_)

    # 3. PCA tự viết toàn bộ 24 thành phần (hỗ trợ thanh trượt k = 1..24 tức thời)
    n_comp = len(danh_sach_dac_trung)
    pca_full = PCATuViet(n_components=n_comp)
    Z_all = pca_full.fit_transform(X_scaled)
    np.savez(
        MODELS_DIR / "pca.npz",
        components=pca_full.components_,
        mean=pca_full.mean_,
        explained_variance_ratio=pca_full.explained_variance_ratio_,
        singular_values=pca_full.singular_values_,
    )

    # 4. kNN tự viết 24 chiều gốc
    knn_raw = KNNClassifierTuViet(n_neighbors=5, weights="uniform").fit(X_scaled, y)
    np.savez(
        MODELS_DIR / "knn_raw.npz",
        X_train=knn_raw.X_train_,
        y_train=knn_raw.y_train_,
        classes=knn_raw.classes_,
        n_neighbors=np.array(knn_raw.n_neighbors, dtype=np.int64),
    )

    # 5. kNN tự viết + PCA k=5 chiều
    knn_pca = KNNClassifierTuViet(n_neighbors=5, weights="uniform").fit(Z_all[:, :5], y)
    np.savez(
        MODELS_DIR / "knn_pca.npz",
        X_train=knn_pca.X_train_,
        y_train=knn_pca.y_train_,
        classes=knn_pca.classes_,
        n_neighbors=np.array(knn_pca.n_neighbors, dtype=np.int64),
    )

    # 6. Pipeline đối chiếu Sklearn KNNImputer + KNeighborsClassifier (khác biệt rõ với knn_pca)
    print(">> Fitting Sklearn Baseline Pipeline (KNNImputer + StandardScaler + KNeighborsClassifier)...")
    sklearn_pipe = Pipeline([
        ("pre_scaler", StandardScaler()),
        ("imputer", KNNImputer(n_neighbors=5)),
        ("scaler", StandardScaler()),
        ("clf", KNeighborsClassifier(n_neighbors=5)),
    ])
    sklearn_pipe.fit(X, y)
    with open(MODELS_DIR / "knn_sklearn.pkl", "wb") as f:
        pickle.dump(sklearn_pipe, f)

    # 7. Cache phục vụ Màn hình 4 (/api/pca) không cần fit lại trên HTTP GET
    ratios = pca_full.explained_variance_ratio_
    cum = np.cumsum(ratios)
    scree_data = [
        {
            "pc": f"PC{i + 1}",
            "phuong_sai_rieng": round(float(ratios[i] * 100.0), 2),
            "phuong_sai_tich_luy": round(float(cum[i] * 100.0), 2),
        }
        for i in range(n_comp)
    ]
    loadings_top10 = {
        feat: [round(float(v), 5) for v in pca_full.components_[:10, idx]]
        for idx, feat in enumerate(danh_sach_dac_trung)
    }
    points_pca = []
    for i in range(len(df)):
        row = df.iloc[i]
        points_pca.append({
            "id": int(i),
            "nhan": "ckd" if int(y[i]) == 1 else "notckd",
            "so_khuyet": int(row.drop(labels=[COT_MUC_TIEU], errors="ignore").isna().sum()),
            "hemo": None if pd.isna(row.get("hemo")) else round(float(row["hemo"]), 2),
            "sc": None if pd.isna(row.get("sc")) else round(float(row["sc"]), 2),
            "z": [round(float(v), 4) for v in Z_all[i, :10]],
        })
    with open(MODELS_DIR / "pca_cache.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "scree_data": scree_data,
                "loadings": loadings_top10,
                "points": points_pca,
                "feature_names": danh_sach_dac_trung,
            },
            f,
            ensure_ascii=False,
        )

    # 8. Cache phục vụ Màn hình 6 (/api/dac_thu) & mô phỏng xóa thêm trên 158 ca đầy đủ
    print(">> Generating Screen 6 exploratory & 3-branch PCA k=2 cache...")
    missing_mat = np.isnan(X).astype(int).tolist()
    thong_tin_bn = []
    id_khuyet_nhieu = []
    for i in range(len(df)):
        cnt = int(np.isnan(X[i]).sum())
        if cnt >= 5:
            id_khuyet_nhieu.append(int(i))
        row_df = df.iloc[i]
        gia_tri = {}
        cac_cot_khuyet = []
        for col in danh_sach_dac_trung:
            val = row_df.get(col)
            if pd.isna(val):
                gia_tri[col] = None
                cac_cot_khuyet.append(col)
            elif col in COT_SO:
                gia_tri[col] = round(float(val), 2)
            else:
                s_val = str(val).strip()
                if col in ("al", "su"):
                    try:
                        s_val = str(int(float(s_val)))
                    except Exception:
                        pass
                gia_tri[col] = s_val
        thong_tin_bn.append({
            "id": int(i),
            "phan_lop": "ckd" if int(y[i]) == 1 else "notckd",
            "so_o_khuyet": cnt,
            "cac_cot_khuyet": cac_cot_khuyet,
            "gia_tri": gia_tri,
        })

    # Ba nhánh ở k=2 (đồng bộ chiều dấu trục PC1/PC2 theo nhánh KNN để chồng 3 đám mây trực quan)
    pca_knn_2 = PCATuViet(n_components=2).fit(X_scaled)
    Z_knn_2 = pca_knn_2.transform(X_scaled)

    def _dong_bo_dau(Z_mat, V_mat, V_ref):
        Z_out = Z_mat.copy()
        for ax in range(min(Z_out.shape[1], V_ref.shape[0])):
            if float(np.dot(V_mat[ax], V_ref[ax])) < 0:
                Z_out[:, ax] *= -1.0
        return Z_out

    mask_complete = ~np.isnan(X).any(axis=1)
    X_drop = X[mask_complete]
    y_drop = y[mask_complete]
    ids_drop = np.where(mask_complete)[0].tolist()
    X_drop_sc = StandardScaler().fit_transform(X_drop)
    pca_drop = PCATuViet(n_components=2).fit(X_drop_sc)
    Z_drop = _dong_bo_dau(pca_drop.transform(X_drop_sc), pca_drop.components_, pca_knn_2.components_)

    X_med = BoDienKhuyetTrungViMot(cot_hang_muc_indices=cot_hm_indices).fit_transform(X)
    X_med_sc = StandardScaler().fit_transform(X_med)
    pca_med = PCATuViet(n_components=2).fit(X_med_sc)
    Z_med = _dong_bo_dau(pca_med.transform(X_med_sc), pca_med.components_, pca_knn_2.components_)

    goc_dm = goc_chinh(pca_drop.components_[:2], pca_med.components_[:2])
    goc_dk = goc_chinh(pca_drop.components_[:2], pca_knn_2.components_[:2])
    goc_mk = goc_chinh(pca_med.components_[:2], pca_knn_2.components_[:2])

    pca_drop_5 = PCATuViet(n_components=5).fit(X_drop_sc)
    idx_num_arr = np.array([danh_sach_dac_trung.index(c) for c in COT_SO if c in danh_sach_dac_trung], dtype=np.int64)

    dac_thu_cache = {
        "feature_names": danh_sach_dac_trung,
        "ma_tran_khuyet": missing_mat,
        "thong_tin_benh_nhan": thong_tin_bn,
        "cac_id_khuyet_nhieu": id_khuyet_nhieu,
        "goc_lech_k2": {
            "drop_vs_median": round(float(goc_dm), 2),
            "drop_vs_knn": round(float(goc_dk), 2),
            "median_vs_knn": round(float(goc_mk), 2),
        },
        "diem_3_nhanh": {
            "drop": _tao_diem_scatter(Z_drop, y_drop, ids_drop, df.iloc[ids_drop]),
            "median": _tao_diem_scatter(Z_med, y, list(range(len(df))), df),
            "knn": _tao_diem_scatter(Z_knn_2, y, list(range(len(df))), df),
        },
    }
    with open(MODELS_DIR / "dac_thu_cache.json", "w", encoding="utf-8") as f:
        json.dump(dac_thu_cache, f, ensure_ascii=False)

    np.savez(
        MODELS_DIR / "dac_thu_sim_ref.npz",
        X_complete=X_drop,
        V_ref_k2=pca_drop.components_[:2],
        V_ref_k5=pca_drop_5.components_[:5],
        cot_hang_muc_indices=np.array(cot_hm_indices, dtype=np.int64),
        cot_so_indices=idx_num_arr,
    )

    # 9. metadata.json
    meta = {
        "ten_de_tai": "DA-04: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn (Chronic Kidney Disease)",
        "nhom": "Nhóm 11 - Lớp 15DHTH07",
        "danh_sach_dac_trung": danh_sach_dac_trung,
        "cot_so": COT_SO,
        "cot_hang_muc": COT_HANG_MUC,
        "so_dong": int(len(df)),
        "so_cot": int(len(danh_sach_dac_trung)),
        "ty_le_ckd": round(float(np.mean(y)), 4),
        "pca_k": 5,
        "pca_variance_sum": round(float(np.sum(ratios[:5])), 6),
        "pca_variance_all": [round(float(r), 6) for r in ratios],
        "loadings": {
            feat: [float(v) for v in pca_full.components_[:5, idx]]
            for idx, feat in enumerate(danh_sach_dac_trung)
        },
    }
    with open(MODELS_DIR / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print(f">> Thành công! Đã lưu toàn bộ mô hình & cache vào {MODELS_DIR}")
    print(f"   PC1 = {ratios[0]*100:.2f}%, PC2 = {ratios[1]*100:.2f}%, Top-5 PCA = {cum[4]*100:.2f}%")
    print(f"   k=2 Principal angles: drop-med={goc_dm:.2f}°, drop-knn={goc_dk:.2f}°, med-knn={goc_mk:.2f}°")


if __name__ == "__main__":
    huan_luyen_va_luu_toan_bo()
