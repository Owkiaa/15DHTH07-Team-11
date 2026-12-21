"""
Các mô hình đối chiếu và Baseline chuẩn theo quy định đề tài (B4, B7)
Đề tài DA-04: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn.
Lớp: 15DHTH07 - Nhóm 11
"""

import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.decomposition import PCA
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, roc_auc_score


class MajorityClassBaseline:
    """
    Baseline tầm thường bắt buộc: Luôn dự đoán lớp phổ biến nhất (ckd: 62.5%).
    Dùng để chứng minh rằng accuracy cao không đồng nghĩa mô hình hoạt động tốt.
    """
    def __init__(self):
        self.majority_class_ = None
        self.classes_ = None

    def fit(self, X, y):
        vals, counts = np.unique(y, return_counts=True)
        self.majority_class_ = vals[np.argmax(counts)]
        self.classes_ = vals
        return self

    def predict(self, X):
        return np.full(len(X), self.majority_class_)

    def predict_proba(self, X):
        probs = np.zeros((len(X), len(self.classes_)))
        maj_idx = np.where(self.classes_ == self.majority_class_)[0][0]
        probs[:, maj_idx] = 1.0
        return probs


def tinh_toan_cac_do_do(y_true, y_pred, y_prob=None, pos_label=1):
    """
    Tính toán đầy đủ các chỉ số đánh giá: Accuracy, Precision, Recall, F1-score, ROC-AUC và Ma trận nhầm lẫn.
    """
    acc = float(accuracy_score(y_true, y_pred))
    prec = float(precision_score(y_true, y_pred, pos_label=pos_label, zero_division=0))
    rec = float(recall_score(y_true, y_pred, pos_label=pos_label, zero_division=0))
    f1 = float(f1_score(y_true, y_pred, pos_label=pos_label, zero_division=0))
    cm = confusion_matrix(y_true, y_pred).tolist()
    
    auc = None
    if y_prob is not None:
        try:
            if y_prob.ndim == 2:
                prob_pos = y_prob[:, 1] if y_prob.shape[1] > 1 else y_prob[:, 0]
            else:
                prob_pos = y_prob
            auc = float(roc_auc_score(y_true, prob_pos))
        except Exception:
            auc = 0.5
            
    return {
        "accuracy": acc,
        "precision": prec,
        "recall": rec,
        "f1": f1,
        "auc": auc,
        "confusion_matrix": cm
    }
