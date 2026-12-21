"""
Bước B3: Tiền xử lý và chia dữ liệu không rò rỉ
Đề tài DA-04: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn.
Lớp: 15DHTH07 - Nhóm 11
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from experiments.cau_hinh import (
    HAT_GIONG, TY_LE_KIEM_TRA, COT_SO, COT_HANG_MUC, COT_MUC_TIEU,
    NHAN_DUONG, NHAN_AM
)
from data.nap import nap_va_lam_sach_so_bo
from data.dien_khuyet import BoDienKhuyetLangGieng, BoDienKhuyetTrungViMot, BoDienKhuyetLap
from models.giam_chieu import PCATuViet

# Từ điển ánh xạ các biến nhị phân
ANH_XA_HANG_MUC = {
    "rbc": {"normal": 0.0, "abnormal": 1.0},
    "pc": {"normal": 0.0, "abnormal": 1.0},
    "pcc": {"notpresent": 0.0, "present": 1.0},
    "ba": {"notpresent": 0.0, "present": 1.0},
    "htn": {"no": 0.0, "yes": 1.0},
    "dm": {"no": 0.0, "yes": 1.0},
    "cad": {"no": 0.0, "yes": 1.0},
    "appet": {"good": 0.0, "poor": 1.0},
    "pe": {"no": 0.0, "yes": 1.0},
    "ane": {"no": 0.0, "yes": 1.0}
}


def ma_hoa_du_lieu_bang(df: pd.DataFrame) -> (np.ndarray, np.ndarray, list):
    """
    Mã hóa 13 cột hạng mục sang số thực, ép kiểu các cột số và mã hoá nhãn mục tiêu:
    ckd -> 1, notckd -> 0.
    Trả về ma trận X (400 x 24), vector nhãn y (400,) và danh sách tên đặc trưng.
    """
    df_clean = df.copy()

    # Mã hoá 10 biến nhị phân dạng chuỗi
    for col, mp in ANH_XA_HANG_MUC.items():
        if col in df_clean.columns:
            # Strip khoảng trắng thừa
            series_str = df_clean[col].astype(str).str.replace("\t", "").str.strip().str.lower()
            df_clean[col] = series_str.map(mp)
            df_clean[col] = pd.to_numeric(df_clean[col], errors="coerce")

    # Các cột sg, al, su là số/thứ tự
    for col in ["sg", "al", "su"] + COT_SO:
        if col in df_clean.columns:
            df_clean[col] = pd.to_numeric(df_clean[col], errors="coerce")

    # Tách X và y
    danh_sach_dac_trung = [c for c in df_clean.columns if c != COT_MUC_TIEU]
    X = df_clean[danh_sach_dac_trung].values.astype(float)

    # Mã hoá nhãn: ckd = 1, notckd = 0 (nếu thiếu cột nhãn vẫn trả mảng 0 an toàn cho suy luận 1 mẫu)
    if COT_MUC_TIEU in df_clean.columns:
        y_raw = df_clean[COT_MUC_TIEU].values
        y = np.array([1 if str(val).strip().lower() in ["ckd", "1", "ckdt"] else 0 for val in y_raw], dtype=int)
    else:
        y = np.zeros(len(df_clean), dtype=int)

    return X, y, danh_sach_dac_trung


def ma_hoa_mot_mau(chi_so: dict, danh_sach_cot: list) -> np.ndarray:
    """Mã hóa một hồ sơ bệnh nhân (dict) theo đúng thứ tự cột huấn luyện."""
    ban_ghi = {col: (np.nan if chi_so.get(col) in [None, "", "?"] else chi_so.get(col)) for col in danh_sach_cot}
    df_1 = pd.DataFrame([ban_ghi], columns=danh_sach_cot)
    X_1, _, _ = ma_hoa_du_lieu_bang(df_1)
    return X_1


def chia_du_lieu_phan_tang(X, y, test_size=TY_LE_KIEM_TRA, random_state=HAT_GIONG):
    """
    Chia dữ liệu phân tầng Stratified 80/20.
    CHIA TRƯỚC, mọi phép biến đổi khớp SAU và chỉ trên tập huấn luyện!
    """
    return train_test_split(X, y, test_size=test_size, stratify=y, random_state=random_state)


def ap_dung_duong_ong_tien_xu_ly(
    X_train, 
    X_test, 
    chien_luoc="knn", 
    k_impute=5, 
    chuan_hoa=True, 
    n_pca=None,
    danh_sach_dac_trung=None
):
    """
    Áp dụng đường ống xử lý hoàn chỉnh đảm bảo KHÔNG RÒ RỈ DỮ LIỆU:
    1. Điền khuyết (drop / median / knn) -> fit CHỈ trên X_train, transform X_test.
    2. Chuẩn hoá StandardScaler -> fit CHỈ trên X_train đã điền, transform X_test.
    3. Giảm chiều PCA -> fit CHỈ trên X_train đã chuẩn hoá, transform X_test.
    
    Trả về: (X_tr_cuoi, X_te_cuoi, bo_dien_khuyet, bo_chuan_hoa, bo_pca)
    """
    # Xác định vị trí các cột hạng mục
    if danh_sach_dac_trung is not None:
        idx_hang_muc = [i for i, c in enumerate(danh_sach_dac_trung) if c in COT_HANG_MUC]
    else:
        idx_hang_muc = []

    bo_dien = None
    if chien_luoc == "drop":
        # Nhánh 1: Bỏ dòng khuyết
        mask_tr = ~np.isnan(X_train).any(axis=1)
        mask_te = ~np.isnan(X_test).any(axis=1)
        X_tr_imp = X_train[mask_tr].copy()
        X_te_imp = X_test[mask_te].copy()
    elif chien_luoc == "median":
        # Nhánh 2: Điền trung vị / mốt
        bo_dien = BoDienKhuyetTrungViMot(cot_hang_muc_indices=idx_hang_muc)
        bo_dien.fit(X_train)
        X_tr_imp = bo_dien.transform(X_train)
        X_te_imp = bo_dien.transform(X_test)
    elif chien_luoc == "knn":
        # Nhánh 3: Điền theo láng giềng gần nhất trên không gian chuẩn hóa Z-score (chống lệch thang đo)
        bo_dien = BoDienKhuyetLangGieng(
            n_neighbors=k_impute, weights="uniform",
            cot_hang_muc_indices=idx_hang_muc, chuan_hoa=True
        )
        bo_dien.fit(X_train)
        X_tr_imp = bo_dien.transform(X_train)
        X_te_imp = bo_dien.transform(X_test)
    elif chien_luoc == "iterative":
        # Mở rộng chiều sâu: Điền khuyết lặp hồi quy vòng tròn tự viết
        bo_dien = BoDienKhuyetLap(cot_hang_muc_indices=idx_hang_muc)
        bo_dien.fit(X_train)
        X_tr_imp = bo_dien.transform(X_train)
        X_te_imp = bo_dien.transform(X_test)
    else:
        raise ValueError(f"Chiến lược không hợp lệ: {chien_luoc}")

    # Chuẩn hoá Z-score
    bo_chuan = None
    if chuan_hoa and len(X_tr_imp) > 0:
        bo_chuan = StandardScaler()
        X_tr_norm = bo_chuan.fit_transform(X_tr_imp)
        X_te_norm = bo_chuan.transform(X_te_imp)
    else:
        X_tr_norm = X_tr_imp
        X_te_norm = X_te_imp

    # Giảm chiều PCA
    bo_pca = None
    if n_pca is not None and len(X_tr_norm) > 0:
        bo_pca = PCATuViet(n_components=n_pca)
        X_tr_pca = bo_pca.fit_transform(X_tr_norm)
        X_te_pca = bo_pca.transform(X_te_norm)
        return X_tr_pca, X_te_pca, bo_dien, bo_chuan, bo_pca

    return X_tr_norm, X_te_norm, bo_dien, bo_chuan, bo_pca
