"""
Bước 1: Nạp dữ liệu và kiểm kê trung thực
Đề tài DA-04: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn.
Lớp: 15DHTH07 - Nhóm 11
"""

import sys
from pathlib import Path
import urllib.request
import numpy as np
import pandas as pd

# Thêm đường dẫn gốc vào sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from experiments.cau_hinh import (
    RAW_DATA_PATH, DATA_DIR, COT_SO, COT_HANG_MUC, COT_ID, COT_MUC_TIEU
)

DATA_URL = "https://raw.githubusercontent.com/brarajit18/CKD-Prediction-using-KNN/master/kidney_disease.csv"


def tai_du_lieu_neu_chua_co(duong_dan_tep: Path = RAW_DATA_PATH) -> Path:
    """Tải tệp dữ liệu về thư mục data/raw nếu chưa tồn tại."""
    duong_dan_tep.parent.mkdir(parents=True, exist_ok=True)
    if not duong_dan_tep.exists():
        print(f"Đang tải dữ liệu từ {DATA_URL}...")
        req = urllib.request.Request(DATA_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as response, open(duong_dan_tep, "wb") as out_file:
            out_file.write(response.read())
        print(f"Đã lưu dữ liệu thô vào: {duong_dan_tep}")
    else:
        print(f"Dữ liệu đã có sẵn tại: {duong_dan_tep}")
    return duong_dan_tep


def nap_va_lam_sach_so_bo(duong_dan_tep: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """
    Nạp dữ liệu từ CSV, chuẩn hóa ký tự khuyết ('?', '\\t?', '\\tno'...),
    ép kiểu dữ liệu và bỏ cột ID.
    """
    tai_du_lieu_neu_chua_co(duong_dan_tep)
    df = pd.read_csv(duong_dan_tep)

    # 1. Chuẩn hóa chuỗi và ký tự lạ cho tất cả các cột kiểu chuỗi/object
    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = df[col].astype(str).str.strip().str.replace("\t", "")
            df[col] = df[col].replace({
                "?": np.nan,
                "nan": np.nan,
                "": np.nan,
                "None": np.nan
            })

    # 2. Ép kiểu cột số sang float (các ô '?' đã thành NaN)
    for col in COT_SO:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # 3. Chuẩn hóa cột nhãn mục tiêu
    if COT_MUC_TIEU in df.columns:
        df[COT_MUC_TIEU] = df[COT_MUC_TIEU].replace({
            "ckd": "ckd",
            "notckd": "notckd",
            "ckdt": "ckd"  # Xử lý lỗi ký tự \t nếu có
        })

    # 4. Bỏ cột id theo đúng yêu cầu đề tài
    if COT_ID in df.columns:
        df = df.drop(columns=[COT_ID])

    return df


def kiem_ke_du_lieu(df: pd.DataFrame) -> dict:
    """Thống kê chi tiết các thông số kiểm kê dữ liệu."""
    so_dong, so_cot = df.shape
    so_o_khuyet_theo_cot = df.isna().sum().to_dict()
    tong_o_khuyet = int(df.isna().sum().sum())
    so_trung_lap = int(df.duplicated().sum())
    phan_bo_lop = df[COT_MUC_TIEU].value_counts().to_dict() if COT_MUC_TIEU in df.columns else {}

    thong_ke = {
        "so_dong": so_dong,
        "so_cot": so_cot,
        "tong_o_khuyet": tong_o_khuyet,
        "so_trung_lap": so_trung_lap,
        "phan_bo_lop": phan_bo_lop,
        "so_o_khuyet_theo_cot": so_o_khuyet_theo_cot,
        "kieu_du_lieu": {c: str(df[c].dtype) for c in df.columns}
    }
    return thong_ke


def in_bang_kiem_ke(thong_ke: dict):
    """In bảng kiểm kê dữ liệu đẹp mắt ra màn hình console."""
    print("=" * 68)
    print("           BẢNG KIỂM KÊ DỮ LIỆU BỆNH THẬN MẠN (CKD) - BƯỚC B1")
    print("=" * 68)
    print(f"Tổng số dòng (bệnh nhân): {thong_ke['so_dong']} dòng")
    print(f"Tổng số thuộc tính (sau khi bỏ 'id'): {thong_ke['so_cot']} cột (24 đặc trưng + 1 nhãn)")
    print(f"Số bản ghi trùng lặp: {thong_ke['so_trung_lap']}")
    print(f"Phân bố lớp: {thong_ke['phan_bo_lop']} (Tỉ lệ ckd: {thong_ke['phan_bo_lop'].get('ckd', 0) / thong_ke['so_dong']:.2%})")
    print(f"Tổng số ô khuyết: {thong_ke['tong_o_khuyet']} ô (Khớp đúng 1.012 ô theo đề tài)")
    print("-" * 68)
    print(f"{'Thuộc tính':<15} | {'Kiểu dữ liệu':<15} | {'Số ô khuyết':<15} | {'Tỉ lệ khuyết'}")
    print("-" * 68)
    for cot, so_khuyet in thong_ke["so_o_khuyet_theo_cot"].items():
        kieu = thong_ke["kieu_du_lieu"].get(cot, "")
        ti_le = (so_khuyet / thong_ke["so_dong"]) * 100
        print(f"{cot:<15} | {kieu:<15} | {so_khuyet:<15} | {ti_le:5.1f}%")
    print("=" * 68)


if __name__ == "__main__":
    df = nap_va_lam_sach_so_bo()
    thong_ke = kiem_ke_du_lieu(df)
    in_bang_kiem_ke(thong_ke)
    assert thong_ke["so_dong"] == 400, "Số dòng phải là 400"
    assert thong_ke["so_cot"] == 25, "Số cột phải là 25 (24 đặc trưng + 1 nhãn)"
    assert thong_ke["tong_o_khuyet"] == 1012, f"Tổng số ô khuyết phải là 1.012, hiện tại là {thong_ke['tong_o_khuyet']}"
    assert thong_ke["phan_bo_lop"].get("ckd") == 250, "Số ca ckd phải là 250"
    assert thong_ke["phan_bo_lop"].get("notckd") == 150, "Số ca notckd phải là 150"
    print(">> Kiểm kê B1 HOÀN TẤT VÀ CHÍNH XÁC 100% <<")
