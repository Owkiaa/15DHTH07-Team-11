"""
API Màn hình 4: Khám phá giảm chiều PCA & Biến động Không gian Con
Phục vụ 100% từ cache ngoại tuyến (pca_cache.json) + kết quả CV (zero fitting trên GET).
Đề tài DA-04 - Nhóm 11 - 15DHTH07
"""

import json
import sys
from pathlib import Path

import pandas as pd
from fastapi import APIRouter, HTTPException

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from experiments.cau_hinh import MODELS_DIR, RESULTS_DIR

router = APIRouter(prefix="/api", tags=["Giảm chiều & PCA"])

_PCA_CACHE = None


def _nap_pca_cache():
    global _PCA_CACHE
    if _PCA_CACHE is None:
        cache_path = MODELS_DIR / "pca_cache.json"
        if not cache_path.exists():
            raise HTTPException(status_code=503, detail="Chưa có tệp pca_cache.json. Hãy chạy python app/huan_luyen_luu_tru.py.")
        with open(cache_path, "r", encoding="utf-8") as f:
            _PCA_CACHE = json.load(f)
    return _PCA_CACHE


@router.get("/pca")
def lay_du_lieu_pca(k: int = 5):
    """Lấy Scree Plot 24 thành phần, PC loadings, Scatter 2D và đường cong hiệu năng theo k từ cache."""
    cache = _nap_pca_cache()
    scree_data = cache["scree_data"]
    n_max = len(scree_data)
    k = max(1, min(k, n_max))

    phuong_sai_pc1 = scree_data[0]["phuong_sai_rieng"]
    phuong_sai_pc2 = scree_data[1]["phuong_sai_rieng"] if n_max > 1 else 0.0
    tong_phuong_sai_k = scree_data[k - 1]["phuong_sai_tich_luy"]

    k_loadings = min(k, 10)
    loadings_list = []
    for feat, vec in cache["loadings"].items():
        v_slice = vec[:k_loadings]
        loadings_list.append({
            "dac_trung": feat,
            "pc1": round(v_slice[0], 4),
            "pc2": round(v_slice[1], 4) if len(v_slice) > 1 else 0.0,
            "do_lon_pc1": round(abs(v_slice[0]), 4),
            "vector_k": [round(val, 4) for val in v_slice],
        })
    loadings_list.sort(key=lambda r: r["do_lon_pc1"], reverse=True)

    diem_scatter = [
        {
            "id": pt["id"],
            "x": pt["z"][0],
            "y": pt["z"][1] if k >= 2 and len(pt["z"]) > 1 else 0.0,
            "nhan": pt["nhan"],
            "hemo": pt["hemo"],
            "sc": pt["sc"],
            "so_khuyet": pt["so_khuyet"],
        }
        for pt in cache["points"]
    ]

    # Nạp đường cong F1/Accuracy quét theo k từ kết quả CV (results/ba_nhanh_quet_k.csv)
    perf_curve = []
    csv_path = RESULTS_DIR / "ba_nhanh_quet_k.csv"
    if csv_path.exists():
        df_q = pd.read_csv(csv_path)
        for k_val in sorted(df_q["k_pca"].unique()):
            sub = df_q[df_q["k_pca"] == k_val].set_index("nhanh")
            perf_curve.append({
                "k": int(k_val),
                "drop_f1": round(float(sub.loc["drop", "f1_mean"]) * 100.0, 2) if "drop" in sub.index else None,
                "median_f1": round(float(sub.loc["median", "f1_mean"]) * 100.0, 2) if "median" in sub.index else None,
                "knn_f1": round(float(sub.loc["knn", "f1_mean"]) * 100.0, 2) if "knn" in sub.index else None,
                "knn_acc": round(float(sub.loc["knn", "accuracy_mean"]) * 100.0, 2) if "knn" in sub.index else None,
                "knn_f1_std": round(float(sub.loc["knn", "f1_std"]) * 100.0, 2) if "knn" in sub.index else None,
            })

    return {
        "k_duoc_chon": k,
        "phuong_sai_pc1": phuong_sai_pc1,
        "phuong_sai_pc2": phuong_sai_pc2,
        "tong_phuong_sai_k": tong_phuong_sai_k,
        "scree_data": scree_data,
        "loadings": loadings_list,
        "diem_scatter": diem_scatter,
        "perf_curve": perf_curve,
    }


@router.get("/goc_chinh")
def lay_bang_goc_chinh():
    """Lấy bảng góc chính giữa không gian con PCA của 3 nhánh tiền xử lý."""
    csv_path = RESULTS_DIR / "goc_chinh_3_nhanh.csv"
    if csv_path.exists():
        return pd.read_csv(csv_path).to_dict(orient="records")
    return []
