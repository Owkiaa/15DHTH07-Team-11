"""
Thuật toán k láng giềng gần nhất (kNN) tự viết bằng NumPy (B4)
Đề tài DA-04: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn.
Lớp: 15DHTH07 - Nhóm 11
"""

import numpy as np


class KNNClassifierTuViet:
    """
    Phân lớp k-Nearest Neighbors tự viết 100% bằng NumPy.
    Tính toán khoảng cách Euclidean vector hoá theo lô cực nhanh.
    Hỗ trợ hai chế độ trọng số:
        - 'uniform': Bầu chọn đồng đều giữa k láng giềng.
        - 'distance': Trọng số tỉ lệ nghịch với khoảng cách w = 1 / (d + 1e-10).
    """
    def __init__(self, n_neighbors=5, weights="uniform"):
        self.n_neighbors = n_neighbors
        self.weights = weights
        self.X_train_ = None
        self.y_train_ = None
        self.classes_ = None

    def fit(self, X, y):
        """Lưu trữ dữ liệu huấn luyện và danh sách các lớp nhãn."""
        self.X_train_ = np.array(X, dtype=float).copy()
        self.y_train_ = np.array(y).copy()
        self.classes_ = np.unique(self.y_train_)
        return self

    def _tinh_khoang_cach_lo(self, X):
        """
        Tính khoảng cách Euclidean giữa ma trận kiểm tra X (M x p) và X_train (N x p)
        Áp dụng công thức vector hoá:
            ||u - v||^2 = ||u||^2 + ||v||^2 - 2 u @ v.T
        """
        u2 = np.sum(X**2, axis=1, keepdims=True)
        v2 = np.sum(self.X_train_**2, axis=1, keepdims=True).T
        cross = X @ self.X_train_.T
        D2 = np.maximum(u2 + v2 - 2.0 * cross, 0.0)
        return np.sqrt(D2)

    def predict_proba(self, X):
        """Dự đoán xác suất hậu nghiệm cho từng lớp."""
        if self.X_train_ is None:
            raise ValueError("Mô hình kNN chưa được huấn luyện (chưa gọi fit)!")
        
        X_arr = np.array(X, dtype=float)
        D = self._tinh_khoang_cach_lo(X_arr)
        
        n_queries = len(X_arr)
        n_classes = len(self.classes_)
        class_to_idx = {c: idx for idx, c in enumerate(self.classes_)}
        y_train_idx = np.array([class_to_idx[y] for y in self.y_train_])
        
        probs = np.zeros((n_queries, n_classes))
        k = min(self.n_neighbors, len(self.X_train_))
        
        for i in range(n_queries):
            row_dists = D[i]
            # Sắp xếp lấy k láng giềng gần nhất
            nn_indices = np.argsort(row_dists)[:k]
            nn_dists = row_dists[nn_indices]
            nn_classes = y_train_idx[nn_indices]
            
            if self.weights == "distance":
                w = 1.0 / np.maximum(nn_dists, 1e-10)
            else:
                w = np.ones(k)
                
            for j in range(k):
                probs[i, nn_classes[j]] += w[j]
                
            tong_w = np.sum(w)
            if tong_w > 0:
                probs[i] /= tong_w
            else:
                probs[i] = 1.0 / n_classes
                
        return probs

    def predict(self, X):
        """Dự đoán nhãn lớp cho các mẫu kiểm tra."""
        probs = self.predict_proba(X)
        best_indices = np.argmax(probs, axis=1)
        return self.classes_[best_indices]

    def score(self, X, y):
        """Tính độ chính xác (accuracy) trên tập mẫu kiểm tra."""
        y_pred = self.predict(X)
        return np.mean(y_pred == y)
