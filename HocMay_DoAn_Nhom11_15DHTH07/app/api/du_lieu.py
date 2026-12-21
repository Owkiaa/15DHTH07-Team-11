"""
API Màn hình 1: Dữ liệu & Kiểm kê bộ dữ liệu CKD
Đề tài DA-04 - Nhóm 11 - 15DHTH07
"""

import sys
from pathlib import Path
from fastapi import APIRouter
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from data.nap import nap_va_lam_sach_so_bo, kiem_ke_du_lieu
from experiments.cau_hinh import COT_SO, COT_HANG_MUC, COT_MUC_TIEU

router = APIRouter(prefix="/api", tags=["Dữ liệu"])


def _safe_float(val):
    if val is None or pd.isna(val):
        return None
    return float(val)


@router.get("/thong_ke")
def lay_thong_ke_du_lieu():
    """Lấy số liệu kiểm kê toàn diện 24 đặc trưng của bộ dữ liệu CKD (B1 & Màn hình 1)."""
    df = nap_va_lam_sach_so_bo()
    thong_ke = kiem_ke_du_lieu(df)

    tom_tat_so = {}
    for col in COT_SO:
        valid_vals = df[col].dropna()
        tom_tat_so[col] = {
            "min": round(float(valid_vals.min()), 4),
            "max": round(float(valid_vals.max()), 4),
            "mean": round(float(valid_vals.mean()), 4),
            "median": round(float(valid_vals.median()), 4),
            "std": round(float(valid_vals.std()), 4),
        }

    chi_tiet_24_cot = []
    feature_cols = [c for c in df.columns if c != COT_MUC_TIEU]
    for col in feature_cols:
        khuyet_cnt = int(df[col].isna().sum())
        ty_le_khuyet = round(khuyet_cnt / len(df) * 100.0, 2)
        if col in COT_SO:
            s = df[col].dropna()
            chi_tiet_24_cot.append({
                "ten_cot": col,
                "loai": "Số thực",
                "khuyet": khuyet_cnt,
                "ty_le_khuyet_pct": ty_le_khuyet,
                "min": round(float(s.min()), 2),
                "median": round(float(s.median()), 2),
                "mean": round(float(s.mean()), 2),
                "std": round(float(s.std()), 2),
                "max": round(float(s.max()), 2),
                "mode": None,
                "so_nhom": None,
            })
        else:
            s = df[col].dropna().astype(str)
            mode_val = str(s.mode().iloc[0]) if len(s) > 0 else "N/A"
            chi_tiet_24_cot.append({
                "ten_cot": col,
                "loai": "Hạng mục",
                "khuyet": khuyet_cnt,
                "ty_le_khuyet_pct": ty_le_khuyet,
                "min": None,
                "median": None,
                "mean": None,
                "std": None,
                "max": None,
                "mode": mode_val,
                "so_nhom": int(s.nunique()),
            })

    return {
        "so_dong": thong_ke["so_dong"],
        "so_cot": thong_ke["so_cot"],
        "tong_o_khuyet": thong_ke["tong_o_khuyet"],
        "so_trung_lap": thong_ke["so_trung_lap"],
        "phan_bo_lop": thong_ke["phan_bo_lop"],
        "so_o_khuyet_theo_cot": thong_ke["so_o_khuyet_theo_cot"],
        "danh_sach_cot_so": COT_SO,
        "danh_sach_cot_hang_muc": COT_HANG_MUC,
        "tom_tat_so": tom_tat_so,
        "chi_tiet_24_cot": chi_tiet_24_cot,
    }


@router.get("/mau")
def lay_danh_sach_mau_benh_nhan():
    """Lấy 5 mẫu bệnh nhân thực tế (3 ckd gồm cả ca khuyết nhiều ô, 2 notckd)."""
    df = nap_va_lam_sach_so_bo()
    feature_cols = [c for c in df.columns if c != COT_MUC_TIEU]
    so_khuyet = df[feature_cols].isna().sum(axis=1)

    idx_ckd = df[df[COT_MUC_TIEU] == "ckd"].index
    # Chọn đa dạng: 1 ca đầu ckd, 1 ca khuyết ít, 1 ca khuyết nhiều (>=5 ô)
    ca_nhieu_khuyet = df.loc[idx_ckd][so_khuyet.loc[idx_ckd] >= 5].index.tolist()
    ca_binh_thuong = [i for i in idx_ckd.tolist() if i not in ca_nhieu_khuyet[:1]]
    sel_ckd = (ca_binh_thuong[:2] + ca_nhieu_khuyet[:1])[:3]
    sel_notckd = df[df[COT_MUC_TIEU] == "notckd"].index[:2].tolist()
    mau_indices = sel_ckd + sel_notckd

    danh_sach_mau = []
    for idx in mau_indices:
        row = df.loc[idx].to_dict()
        row_clean = {}
        for k, v in row.items():
            if pd.isna(v):
                row_clean[k] = None
            elif isinstance(v, str):
                row_clean[k] = v.strip()
            else:
                row_clean[k] = _safe_float(v)
        cnt_miss = int(df.loc[idx, feature_cols].isna().sum())
        nhan = str(row_clean.get(COT_MUC_TIEU, "unknown"))
        danh_sach_mau.append({
            "id_benh_nhan": int(idx),
            "chan_doan_thuc_te": nhan,
            "so_o_khuyet": cnt_miss,
            "chi_so": row_clean,
        })

    return danh_sach_mau
