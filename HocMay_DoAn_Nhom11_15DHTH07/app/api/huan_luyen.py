"""
API Màn hình 3: Huấn luyện lại & Kiểm thử mô hình từ giao diện (hỗ trợ nút Dừng + P/R/F1 từng lớp)
Đề tài DA-04 - Nhóm 11 - 15DHTH07
"""

import sys
import threading
import time
from pathlib import Path

import numpy as np
from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel, Field
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import StratifiedKFold

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from data.nap import nap_va_lam_sach_so_bo
from data.tien_xu_ly import ap_dung_duong_ong_tien_xu_ly, ma_hoa_du_lieu_bang
from models.doi_chieu import tinh_toan_cac_do_do
from models.knn import KNNClassifierTuViet

router = APIRouter(prefix="/api", tags=["Huấn luyện"])

_STATE_LOCK = threading.Lock()
_STOP_EVENT = threading.Event()

TRANG_THAI_HUAN_LUYEN = {
    "dang_chay": False,
    "tien_do": 0,
    "thong_bao": "Sẵn sàng huấn luyện khi người dùng nhấn Bắt đầu.",
    "nhat_ky": [],
    "ket_qua": None,
}


class CauHinhHuanLuyen(BaseModel):
    n_neighbors: int = Field(default=5, ge=1, le=25)
    weights: str = "uniform"
    chien_luoc_dien: str = "knn"
    k_pca: int = Field(default=5, ge=1, le=24)
    test_size: float = Field(default=0.2, ge=0.1, le=0.4)


def _cap_nhat_trang_thai(tien_do=None, thong_bao=None, log_line=None, dang_chay=None, ket_qua=None):
    with _STATE_LOCK:
        if tien_do is not None:
            TRANG_THAI_HUAN_LUYEN["tien_do"] = int(tien_do)
        if thong_bao is not None:
            TRANG_THAI_HUAN_LUYEN["thong_bao"] = thong_bao
        if log_line is not None:
            TRANG_THAI_HUAN_LUYEN["nhat_ky"].append(log_line)
        if dang_chay is not None:
            TRANG_THAI_HUAN_LUYEN["dang_chay"] = bool(dang_chay)
        if ket_qua is not None:
            TRANG_THAI_HUAN_LUYEN["ket_qua"] = ket_qua


def _tinh_per_class(cm: np.ndarray) -> list:
    """Tính Precision, Recall, F1 và Support cho từng lớp từ ma trận nhầm lẫn [[TN, FP], [FN, TP]]."""
    tn, fp, fn, tp = int(cm[0, 0]), int(cm[0, 1]), int(cm[1, 0]), int(cm[1, 1])

    def _safe_div(num, den):
        return round(float(num / den * 100.0), 2) if den > 0 else 0.0

    p0 = _safe_div(tn, tn + fn)
    r0 = _safe_div(tn, tn + fp)
    f0 = round(2 * p0 * r0 / (p0 + r0), 2) if (p0 + r0) > 0 else 0.0

    p1 = _safe_div(tp, tp + fp)
    r1 = _safe_div(tp, tp + fn)
    f1 = round(2 * p1 * r1 / (p1 + r1), 2) if (p1 + r1) > 0 else 0.0

    return [
        {"lop": "Không bệnh (Not CKD)", "precision": p0, "recall": r0, "f1": f0, "support": tn + fp},
        {"lop": "Mắc bệnh (CKD)", "precision": p1, "recall": r1, "f1": f1, "support": fn + tp},
    ]


def tien_trinh_huan_luyen(cfg: CauHinhHuanLuyen):
    t_start = time.time()
    try:
        _cap_nhat_trang_thai(
            dang_chay=True,
            tien_do=5,
            thong_bao="Đang nạp và mã hóa dữ liệu lâm sàng (400 x 24)...",
            log_line=f"[Khởi tạo] K_nn={cfg.n_neighbors}, weights={cfg.weights}, điền={cfg.chien_luoc_dien}, k_PCA={cfg.k_pca}",
        )
        df = nap_va_lam_sach_so_bo()
        X, y, feature_names = ma_hoa_du_lieu_bang(df)

        if _STOP_EVENT.is_set():
            _cap_nhat_trang_thai(dang_chay=False, thong_bao="Đã dừng huấn luyện trước khi chạy CV.", log_line="[DỪNG] Người dùng hủy tiến trình.")
            return

        n_splits = max(3, min(10, int(round(1.0 / cfg.test_size)))) if cfg.test_size > 0 else 5
        skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=20262027)

        y_true_all, y_pred_all, y_prob_all = [], [], []
        acc_folds, f1_folds = [], []

        for fold_idx, (tr_idx, te_idx) in enumerate(skf.split(X, y), start=1):
            if _STOP_EVENT.is_set():
                _cap_nhat_trang_thai(
                    dang_chay=False,
                    thong_bao=f"Đã dừng huấn luyện tại Fold {fold_idx}/{n_splits} theo yêu cầu.",
                    log_line=f"[DỪNG] Tiến trình kết thúc sớm tại Fold {fold_idx}/{n_splits}.",
                )
                return

            X_tr_raw, y_tr_raw = X[tr_idx], y[tr_idx]
            X_te_raw, y_te_raw = X[te_idx], y[te_idx]

            X_tr_proc, X_te_proc, _, _, _ = ap_dung_duong_ong_tien_xu_ly(
                X_tr_raw,
                X_te_raw,
                chien_luoc=cfg.chien_luoc_dien,
                k_impute=cfg.n_neighbors,
                chuan_hoa=True,
                n_pca=cfg.k_pca,
                danh_sach_dac_trung=feature_names,
            )
            if cfg.chien_luoc_dien == "drop":
                y_tr = y_tr_raw[~np.isnan(X_tr_raw).any(axis=1)]
                y_te = y_te_raw[~np.isnan(X_te_raw).any(axis=1)]
            else:
                y_tr, y_te = y_tr_raw, y_te_raw

            clf = KNNClassifierTuViet(n_neighbors=cfg.n_neighbors, weights=cfg.weights)
            clf.fit(X_tr_proc, y_tr)
            y_pred = clf.predict(X_te_proc)
            y_prob = clf.predict_proba(X_te_proc)

            m = tinh_toan_cac_do_do(y_te, y_pred, y_prob)
            acc_folds.append(m["accuracy"])
            f1_folds.append(m["f1"])
            y_true_all.extend(y_te.tolist())
            y_pred_all.extend(y_pred.tolist())
            y_prob_all.extend(y_prob.tolist())

            pct = 15 + int(80 * fold_idx / n_splits)
            _cap_nhat_trang_thai(
                tien_do=pct,
                thong_bao=f"Đang đánh giá Fold {fold_idx}/{n_splits}...",
                log_line=f"[Fold {fold_idx}/{n_splits}] Acc={m['accuracy']*100:.2f}%, F1={m['f1']*100:.2f}%",
            )

        y_true_arr = np.array(y_true_all)
        y_pred_arr = np.array(y_pred_all)
        y_prob_arr = np.array(y_prob_all)
        tong_m = tinh_toan_cac_do_do(y_true_arr, y_pred_arr, y_prob_arr)
        cm = confusion_matrix(y_true_arr, y_pred_arr, labels=[0, 1])

        elapsed = round(time.time() - t_start, 2)
        ket_qua = {
            "accuracy": round(tong_m["accuracy"] * 100.0, 2),
            "f1": round(tong_m["f1"] * 100.0, 2),
            "precision": round(tong_m["precision"] * 100.0, 2),
            "recall": round(tong_m["recall"] * 100.0, 2),
            "auc": round(tong_m["auc"] * 100.0, 2),
            "confusion_matrix": cm.tolist(),
            "per_class_metrics": _tinh_per_class(cm),
            "n_folds": n_splits,
            "thoi_gian_giay": elapsed,
        }
        _cap_nhat_trang_thai(
            dang_chay=False,
            tien_do=100,
            thong_bao=f"Hoàn tất {n_splits}-Fold CV trong {elapsed}s! F1={ket_qua['f1']}%, Acc={ket_qua['accuracy']}%.",
            log_line=f"[Hoàn tất] F1 tổng hợp = {ket_qua['f1']}%, Thời gian = {elapsed}s.",
            ket_qua=ket_qua,
        )
    except Exception as exc:
        _cap_nhat_trang_thai(
            dang_chay=False,
            thong_bao=f"Lỗi huấn luyện: {exc}",
            log_line=f"[LỖI] {exc}",
        )


@router.post("/train")
def bat_dau_huan_luyen(cfg: CauHinhHuanLuyen, background_tasks: BackgroundTasks):
    """Khởi chạy quy trình Stratified CV phi rò rỉ trong nền."""
    with _STATE_LOCK:
        if TRANG_THAI_HUAN_LUYEN["dang_chay"]:
            return {"trang_thai": "running", "thong_bao": "Đang có tiến trình huấn luyện chạy ngầm."}
        _STOP_EVENT.clear()
        TRANG_THAI_HUAN_LUYEN["dang_chay"] = True
        TRANG_THAI_HUAN_LUYEN["tien_do"] = 1
        TRANG_THAI_HUAN_LUYEN["nhat_ky"] = []
        TRANG_THAI_HUAN_LUYEN["ket_qua"] = None
        TRANG_THAI_HUAN_LUYEN["thong_bao"] = "Đang khởi tạo pipeline..."

    background_tasks.add_task(tien_trinh_huan_luyen, cfg)
    return {"trang_thai": "started", "thong_bao": "Đã khởi chạy huấn luyện mô hình trong nền."}


@router.post("/train/stop")
def dung_huan_luyen():
    """Gửi tín hiệu dừng tiến trình huấn luyện đang chạy."""
    with _STATE_LOCK:
        if not TRANG_THAI_HUAN_LUYEN["dang_chay"]:
            return {"trang_thai": "idle", "thong_bao": "Không có tiến trình huấn luyện nào đang chạy."}
        _STOP_EVENT.set()
        TRANG_THAI_HUAN_LUYEN["thong_bao"] = "Đang dừng tiến trình huấn luyện..."
    return {"trang_thai": "stopping", "thong_bao": "Đã gửi lệnh dừng an toàn tới tiến trình huấn luyện."}


@router.get("/train/status")
def kiem_tra_trang_thai_huan_luyen():
    with _STATE_LOCK:
        return dict(TRANG_THAI_HUAN_LUYEN)
