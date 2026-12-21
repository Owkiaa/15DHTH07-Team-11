"""
API Màn hình 6 (Đặc thù Đề tài DA-04): Khám phá Ô Khuyết & So sánh 3 Nhánh Tiền Xử Lý
GET /api/dac_thu đọc cache ngoại tuyến 100%; POST /api/mo_phong_xoa_them chạy đối chứng nhanh trên 158 ca hoàn chỉnh.
Đề tài DA-04 - Nhóm 11 - 15DHTH07
"""

import json
import sys
from pathlib import Path

import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from data.dien_khuyet import BoDienKhuyetLangGieng, BoDienKhuyetTrungViMot
from experiments.cau_hinh import HAT_GIONG, MODELS_DIR
from models.giam_chieu import PCATuViet, goc_chinh

router = APIRouter(prefix="/api", tags=["Đặc thù Đề tài DA-04"])

_DAC_THU_CACHE = None
_SIM_REF = None


def _nap_dac_thu_cache():
    global _DAC_THU_CACHE
    if _DAC_THU_CACHE is None:
        cache_path = MODELS_DIR / "dac_thu_cache.json"
        if not cache_path.exists():
            raise HTTPException(status_code=503, detail="Chưa có dac_thu_cache.json. Hãy chạy python app/huan_luyen_luu_tru.py.")
        with open(cache_path, "r", encoding="utf-8") as f:
            _DAC_THU_CACHE = json.load(f)
    return _DAC_THU_CACHE


def _nap_sim_ref():
    global _SIM_REF
    if _SIM_REF is None:
        npz_path = MODELS_DIR / "dac_thu_sim_ref.npz"
        if not npz_path.exists():
            raise HTTPException(status_code=503, detail="Chưa có dac_thu_sim_ref.npz. Hãy chạy python app/huan_luyen_luu_tru.py.")
        d = np.load(npz_path)
        _SIM_REF = {k: d[k] for k in d.files}
    return _SIM_REF


@router.get("/dac_thu")
def lay_du_lieu_dac_thu():
    """Phục vụ bản đồ ô khuyết 400x24 và PCA k=2 của 3 nhánh từ cache ngoại tuyến."""
    return _nap_dac_thu_cache()


class YeuCauXoaThem(BaseModel):
    ti_le_xoa: float = Field(default=0.05, ge=0.0, le=0.4)
    phuong_phap: str = "knn"


@router.post("/mo_phong_xoa_them")
def mo_phong_xoa_them(yc: YeuCauXoaThem):
    """Mô phỏng xóa ngẫu nhiên ti_le_xoa (%) trên 158 ca hoàn chỉnh và đo góc lệch PCA (k=5) + Normalized RMSE."""
    ref = _nap_sim_ref()
    X_clean = ref["X_complete"]
    cot_hm_idx = ref["cot_hang_muc_indices"].tolist()
    cot_num_idx = ref["cot_so_indices"].tolist()

    if yc.ti_le_xoa <= 0.0:
        return {
            "ti_le_xoa": 0.0,
            "goc_lech_do": 0.0,
            "rmse_chuan_hoa": 0.0,
            "ti_le_sai_hm_pct": 0.0,
            "so_o_bi_xoa": 0,
        }

    rng = np.random.default_rng(HAT_GIONG)
    mask_xoa = rng.random(X_clean.shape) < yc.ti_le_xoa
    X_corrupt = X_clean.copy()
    X_corrupt[mask_xoa] = np.nan

    if yc.phuong_phap == "median":
        X_imp = BoDienKhuyetTrungViMot(cot_hang_muc_indices=cot_hm_idx).fit_transform(X_corrupt)
    else:
        X_imp = BoDienKhuyetLangGieng(n_neighbors=5, cot_hang_muc_indices=cot_hm_idx, chuan_hoa=True).fit_transform(X_corrupt)

    std_num = np.maximum(np.std(X_clean[:, cot_num_idx], axis=0), 1e-6)
    mask_num = mask_xoa[:, cot_num_idx]
    if np.any(mask_num):
        diff_norm = (X_imp[:, cot_num_idx] - X_clean[:, cot_num_idx]) / std_num
        nrmse = float(np.sqrt(np.mean(diff_norm[mask_num] ** 2)))
    else:
        nrmse = 0.0

    mask_hm = mask_xoa[:, cot_hm_idx]
    if np.any(mask_hm):
        sai_hm = float(np.mean(X_imp[:, cot_hm_idx][mask_hm] != X_clean[:, cot_hm_idx][mask_hm]) * 100.0)
    else:
        sai_hm = 0.0

    X_imp_sc = StandardScaler().fit_transform(X_imp)
    V_imp = PCATuViet(n_components=5).fit(X_imp_sc).components_
    goc = goc_chinh(ref["V_ref_k5"], V_imp)

    return {
        "ti_le_xoa": round(float(yc.ti_le_xoa), 4),
        "goc_lech_do": round(float(goc), 2),
        "rmse_chuan_hoa": round(float(nrmse), 4),
        "ti_le_sai_hm_pct": round(float(sai_hm), 2),
        "so_o_bi_xoa": int(mask_xoa.sum()),
    }
