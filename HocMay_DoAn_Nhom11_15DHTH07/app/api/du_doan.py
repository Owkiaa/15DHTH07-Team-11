"""
API Màn hình 2: Dự đoán lâm sàng trên bệnh nhân mới (24 đặc trưng, 4 mô hình đối chiếu)
Sử dụng chung logic mã hóa từ data/tien_xu_ly.py và bộ điền khuyết Z-score từ data/dien_khuyet.py.
Đề tài DA-04 - Nhóm 11 - 15DHTH07
"""

import json
import pickle
import sys
import time
from pathlib import Path
from typing import Any, Dict

import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from data.dien_khuyet import BoDienKhuyetLangGieng
from data.tien_xu_ly import ma_hoa_mot_mau
from experiments.cau_hinh import MODELS_DIR
from models.knn import KNNClassifierTuViet

router = APIRouter(prefix="/api", tags=["Dự đoán"])

_CACHE_MODELS = {}


def nap_cac_mo_hinh():
    """Nạp các mô hình ngoại tuyến đã huấn luyện (tái sử dụng cho mọi request suy luận)."""
    if _CACHE_MODELS:
        return _CACHE_MODELS

    req_files = ["metadata.json", "imputer.npz", "scaler.npz", "pca.npz", "knn_raw.npz", "knn_pca.npz", "knn_sklearn.pkl"]
    for fname in req_files:
        if not (MODELS_DIR / fname).exists():
            raise RuntimeError(f"Thiếu tệp mô hình ngoại tuyến: {MODELS_DIR / fname}. Hãy chạy python app/huan_luyen_luu_tru.py trước.")

    with open(MODELS_DIR / "metadata.json", "r", encoding="utf-8") as f:
        metadata = json.load(f)

    imp_npz = np.load(MODELS_DIR / "imputer.npz")
    scaler_npz = np.load(MODELS_DIR / "scaler.npz")
    pca_npz = np.load(MODELS_DIR / "pca.npz")
    knn_raw_npz = np.load(MODELS_DIR / "knn_raw.npz")
    knn_pca_npz = np.load(MODELS_DIR / "knn_pca.npz")
    with open(MODELS_DIR / "knn_sklearn.pkl", "rb") as f:
        knn_sklearn = pickle.load(f)

    # Khôi phục đúng đối tượng BoDienKhuyetLangGieng (chuan_hoa=True) đã fit trước đó
    cot_hm_idx = imp_npz["cot_hang_muc_indices"].tolist()
    imputer = BoDienKhuyetLangGieng(
        n_neighbors=int(imp_npz["n_neighbors"]),
        weights="uniform",
        cot_hang_muc_indices=cot_hm_idx,
        chuan_hoa=True,
    )
    imputer.X_train_ = imp_npz["X_train"]
    imputer.X_train_scaled_ = imp_npz["X_train_scaled"]
    imputer.mean_ = imp_npz["mean_pre"]
    imputer.scale_ = imp_npz["scale_pre"]
    imputer.cot_trung_vi_ = imp_npz["cot_trung_vi"]

    knn_raw = KNNClassifierTuViet(n_neighbors=int(knn_raw_npz["n_neighbors"]))
    knn_raw.X_train_ = knn_raw_npz["X_train"]
    knn_raw.y_train_ = knn_raw_npz["y_train"]
    knn_raw.classes_ = knn_raw_npz["classes"]

    knn_pca = KNNClassifierTuViet(n_neighbors=int(knn_pca_npz["n_neighbors"]))
    knn_pca.X_train_ = knn_pca_npz["X_train"]
    knn_pca.y_train_ = knn_pca_npz["y_train"]
    knn_pca.classes_ = knn_pca_npz["classes"]

    _CACHE_MODELS["metadata"] = metadata
    _CACHE_MODELS["imputer"] = imputer
    _CACHE_MODELS["scaler_mean"] = scaler_npz["mean"]
    _CACHE_MODELS["scaler_scale"] = scaler_npz["scale"]
    _CACHE_MODELS["pca_components_k5"] = pca_npz["components"][: int(metadata["pca_k"])]
    _CACHE_MODELS["pca_mean"] = pca_npz["mean"]
    _CACHE_MODELS["knn_raw"] = knn_raw
    _CACHE_MODELS["knn_pca"] = knn_pca
    _CACHE_MODELS["knn_sklearn"] = knn_sklearn
    return _CACHE_MODELS


class HoSoBenhNhan(BaseModel):
    chi_so: Dict[str, Any]
    mo_hinh: str = "knn_pca"


def _canh_bao_lam_sang(chi_so: Dict[str, Any], so_o_da_dien: int) -> list:
    canh_bao = []
    if so_o_da_dien > 0:
        canh_bao.append(f"Hồ sơ có {so_o_da_dien}/24 chỉ số bị khuyết ('?'): Đã tự động nội suy bằng 5 láng giềng gần nhất (Z-score KNN).")

    def _to_num(k):
        val = chi_so.get(k)
        if val in [None, "", "?"]:
            return None
        try:
            return float(val)
        except (TypeError, ValueError):
            return None

    hemo = _to_num("hemo")
    if hemo is not None and hemo < 13.0:
        canh_bao.append(f"Hemoglobin thấp ({hemo} g/dL < 13.0): Dấu hiệu thiếu máu thận mạn điển hình.")
    sc = _to_num("sc")
    if sc is not None and sc > 1.2:
        canh_bao.append(f"Serum Creatinine tăng ({sc} mg/dL > 1.2): Suy giảm mức lọc cầu thận.")
    bu = _to_num("bu")
    if bu is not None and bu > 40.0:
        canh_bao.append(f"Blood Urea tăng ({bu} mg/dL > 40): Tích tụ sản phẩm chuyển hóa đạm.")
    al = _to_num("al")
    if al is not None and al >= 1.0:
        canh_bao.append(f"Albumin niệu dương tính (Mức {int(al)}): Tổn thương màng lọc cầu thận.")
    sg = _to_num("sg")
    if sg is not None and sg <= 1.010:
        canh_bao.append(f"Tỉ trọng nước tiểu thấp ({sg} <= 1.010): Giảm khả năng cô đặc nước tiểu.")
    bp = _to_num("bp")
    if bp is not None and bp >= 90.0:
        canh_bao.append(f"Huyết áp tâm trương cao ({bp:.0f} mmHg >= 90): Nguy cơ tổn thương mạch máu thận.")
    if str(chi_so.get("htn", "")).strip().lower() == "yes":
        canh_bao.append("Tiền sử Tăng huyết áp (htn = yes): Yếu tố nguy cơ song hành hàng đầu.")
    if str(chi_so.get("dm", "")).strip().lower() == "yes":
        canh_bao.append("Tiền sử Đái tháo đường (dm = yes): Nguyên nhân phổ biến gây bệnh thận mạn.")
    if not canh_bao:
        canh_bao.append("Các chỉ số xét nghiệm hiện tại nằm trong vùng an toàn sinh lý.")
    return canh_bao


@router.post("/du_doan")
def du_doan_benh_nhan(ho_so: HoSoBenhNhan):
    """Chẩn đoán bệnh thận mạn & so sánh song song 4 mô hình (Majority, kNN 24D, Sklearn, kNN+PCA k=5)."""
    t0 = time.perf_counter()
    try:
        cache = nap_cac_mo_hinh()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    cols = cache["metadata"]["danh_sach_dac_trung"]
    x_raw = ma_hoa_mot_mau(ho_so.chi_so, cols)
    so_o_da_dien = int(np.isnan(x_raw).sum())

    # 1. Điền khuyết & chuẩn hóa Z-score bằng mô hình tự viết
    x_imp = cache["imputer"].transform(x_raw)
    x_scaled = (x_imp - cache["scaler_mean"]) / cache["scaler_scale"]
    z_pca = (x_scaled - cache["pca_mean"]) @ cache["pca_components_k5"].T

    # 2. Dự đoán với 4 mô hình
    prob_raw = cache["knn_raw"].predict_proba(x_scaled)[0]
    classes_raw = list(cache["knn_raw"].classes_)
    p_ckd_raw = float(prob_raw[classes_raw.index(1)]) * 100.0
    lbl_raw = "ckd" if p_ckd_raw >= 50.0 else "notckd"

    prob_pca = cache["knn_pca"].predict_proba(z_pca)[0]
    classes_pca = list(cache["knn_pca"].classes_)
    p_ckd_pca = float(prob_pca[classes_pca.index(1)]) * 100.0
    lbl_pca = "ckd" if p_ckd_pca >= 50.0 else "notckd"

    pipe_sk = cache["knn_sklearn"]
    prob_sk = pipe_sk.predict_proba(x_raw)[0]
    classes_sk = list(pipe_sk.classes_)
    p_ckd_sk = float(prob_sk[classes_sk.index(1)]) * 100.0
    lbl_sk = "ckd" if p_ckd_sk >= 50.0 else "notckd"

    ty_le_da_so = float(cache["metadata"]["ty_le_ckd"]) * 100.0
    so_sanh = {
        "baseline_da_so": {
            "ten": "1. Đoán lớp đa số (Majority Baseline)",
            "ket_qua": "ckd",
            "xac_suat_ckd": round(ty_le_da_so, 1),
        },
        "knn_goc_24_chieu": {
            "ten": "2. kNN tự viết (24 chiều gốc, Z-score KNN)",
            "ket_qua": lbl_raw,
            "xac_suat_ckd": round(p_ckd_raw, 1),
        },
        "knn_sklearn": {
            "ten": "3. Sklearn KNNImputer + KNeighbors (24D)",
            "ket_qua": lbl_sk,
            "xac_suat_ckd": round(p_ckd_sk, 1),
        },
        "knn_pca_5_chieu": {
            "ten": "4. kNN tự viết + PCA (k=5, Z-score KNN)",
            "ket_qua": lbl_pca,
            "xac_suat_ckd": round(p_ckd_pca, 1),
        },
    }

    chon_map = {
        "da_so": ("1. Đoán lớp đa số (Majority Baseline)", "ckd", round(ty_le_da_so, 1)),
        "knn_raw": ("2. kNN tự viết (24 chiều gốc, Z-score KNN)", lbl_raw, round(p_ckd_raw, 1)),
        "knn_sklearn": ("3. Sklearn KNNImputer + KNeighbors (24D)", lbl_sk, round(p_ckd_sk, 1)),
        "knn_pca": ("4. kNN tự viết + PCA (k=5, Z-score KNN)", lbl_pca, round(p_ckd_pca, 1)),
    }
    ten_chon, ket_qua_chon, xs_ckd_chon = chon_map.get(ho_so.mo_hinh, chon_map["knn_pca"])

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    return {
        "mo_hinh_duoc_chon": ten_chon,
        "ket_qua": ket_qua_chon,
        "chan_doan_tieng_viet": (
            "NGUY CƠ CAO MẮC BỆNH THẬN MẠN (CKD)"
            if ket_qua_chon == "ckd"
            else "BÌNH THƯỜNG — KHÔNG PHÁT HIỆN CKD (Not CKD)"
        ),
        "xac_suat_ckd": xs_ckd_chon,
        "xac_suat_notckd": round(100.0 - xs_ckd_chon, 1),
        "thoi_gian_suy_luan_ms": elapsed_ms,
        "so_o_da_dien": so_o_da_dien,
        "canh_bao_lam_sang": _canh_bao_lam_sang(ho_so.chi_so, so_o_da_dien),
        "so_sanh_canh_nhau": so_sanh,
    }
