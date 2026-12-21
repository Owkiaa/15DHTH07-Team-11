"""
Cấu hình tập trung cho toàn bộ đề tài DA-04:
Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn.
Lớp: 15DHTH07 - Nhóm 11
"""

import os
from pathlib import Path

# Thư mục gốc
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_PATH = DATA_DIR / "raw" / "kidney_disease.csv"
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = RESULTS_DIR / "hinh"
MODELS_DIR = BASE_DIR / "app" / "models"

# Hạt giống ngẫu nhiên chuẩn hóa toàn hệ thống
HAT_GIONG = 20262027
SO_LAN_CHAY = 5   # Số fold trong StratifiedKFold
SO_LAN_LAP = 10   # Lặp 10 lần x 5 folds = 50 lần đo (chuẩn DA-04)
TY_LE_KIEM_TRA = 0.2

# Danh sách thuộc tính
COT_ID = "id"
COT_MUC_TIEU = "classification"

COT_SO = [
    "age", "bp", "bgr", "bu", "sc", 
    "sod", "pot", "hemo", "pcv", "wc", "rc"
]

COT_HANG_MUC = [
    "sg", "al", "su", "rbc", "pc", 
    "pcc", "ba", "htn", "dm", "cad", 
    "appet", "pe", "ane"
]

TAT_CA_DAC_TRUNG = COT_SO + COT_HANG_MUC

# Nhãn phân lớp
NHAN_DUONG = "ckd"     # 1
NHAN_AM = "notckd"     # 0
