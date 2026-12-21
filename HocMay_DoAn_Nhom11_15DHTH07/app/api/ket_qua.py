"""
API Màn hình 5: Bảng Tổng kết So sánh Mô hình & Xuất báo cáo CSV (có bảo vệ Path Traversal)
Đề tài DA-04 - Nhóm 11 - 15DHTH07
"""

import sys
from pathlib import Path

import pandas as pd
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from experiments.cau_hinh import RESULTS_DIR

router = APIRouter(prefix="/api", tags=["Kết quả"])

ALLOWED_CSV_FILES = {
    "ba_nhanh_quet_k.csv",
    "so_sanh_baselines.csv",
    "xoa_them_o.csv",
    "goc_chinh_3_nhanh.csv",
    "phuong_sai_tich_luy.csv",
    "sai_so_theo_cot.csv",
    "mo_rong_3_co_che.csv",
    "tong_hop_ma_tran_nham_lan.csv",
    "gom_cum_va_khuyet.csv",
}


def _doc_csv_an_toan(filename: str) -> list:
    p = RESULTS_DIR / filename
    if p.exists():
        return pd.read_csv(p).fillna(0).to_dict(orient="records")
    return []


@router.get("/results")
def lay_tat_ca_ket_qua():
    """Tổng hợp toàn bộ bảng kết quả 50 lượt CV, 8 Baselines, Wilcoxon và phần mở rộng."""
    co_san = sorted([f for f in ALLOWED_CSV_FILES if (RESULTS_DIR / f).exists()])
    return {
        "ba_nhanh": _doc_csv_an_toan("ba_nhanh_quet_k.csv"),
        "baselines": _doc_csv_an_toan("so_sanh_baselines.csv"),
        "xoa_them": _doc_csv_an_toan("xoa_them_o.csv"),
        "mo_rong": _doc_csv_an_toan("mo_rong_3_co_che.csv"),
        "sai_so_cot": _doc_csv_an_toan("sai_so_theo_cot.csv"),
        "ma_tran_nham_lan": _doc_csv_an_toan("tong_hop_ma_tran_nham_lan.csv"),
        "danh_sach_csv": co_san,
    }


@router.get("/download_csv")
def tai_tep_csv(ten_tep: str = "so_sanh_baselines.csv"):
    """Tải tệp kết quả CSV hợp lệ từ results/ với kiểm tra Path Traversal nghiêm ngặt."""
    clean_name = Path(ten_tep).name
    if clean_name != ten_tep or clean_name not in ALLOWED_CSV_FILES:
        raise HTTPException(status_code=400, detail="Tên tệp CSV không hợp lệ hoặc không nằm trong danh mục cho phép.")
    file_path = (RESULTS_DIR / clean_name).resolve()
    if file_path.parent != RESULTS_DIR.resolve() or not file_path.exists():
        raise HTTPException(status_code=404, detail="Không tìm thấy tệp kết quả.")
    return FileResponse(path=file_path, filename=clean_name, media_type="text/csv")
