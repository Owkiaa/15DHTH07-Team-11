"""
Giảm chiều dữ liệu PCA qua SVD và Phép đo Góc chính (B5)
Đề tài DA-04: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn.
Lớp: 15DHTH07 - Nhóm 11
"""

import numpy as np


class PCATuViet:
    """
    Phân tích thành phần chính (PCA) tự viết bằng phân rã giá trị kỳ dị (SVD).
    Quy trình:
        1. Căn giữa dữ liệu (trừ vector trung bình mean_).
        2. Phân rã SVD: X_c = U @ diag(S) @ Vt.
        3. Các hàng của Vt chính là các vector riêng của ma trận hiệp phương sai.
        4. Phương sai giải thích: S^2 / (n - 1).
    """
    def __init__(self, n_components=None):
        self.n_components = n_components
        self.mean_ = None
        self.components_ = None
        self.explained_variance_ = None
        self.explained_variance_ratio_ = None
        self.singular_values_ = None
        self.n_samples_ = 0
        self.n_features_ = 0

    def fit(self, X, y=None):
        """Khớp mô hình PCA trên dữ liệu X (chỉ trên tập huấn luyện)."""
        X_arr = np.array(X, dtype=float)
        self.n_samples_, self.n_features_ = X_arr.shape
        
        k = self.n_components if self.n_components is not None else min(self.n_samples_ - 1, self.n_features_)
        k = min(k, self.n_samples_, self.n_features_)
        
        # 1. Trừ trung bình (căn giữa)
        self.mean_ = np.mean(X_arr, axis=0)
        Xc = X_arr - self.mean_
        
        # 2. SVD trên ma trận căn giữa
        U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
        
        self.singular_values_ = S[:k]
        self.components_ = Vt[:k]  # k hàng đầu tiên là cơ sở trực chuẩn
        
        # 3. Phương sai giải thích
        variance = (S ** 2) / (self.n_samples_ - 1)
        self.explained_variance_ = variance[:k]
        total_variance = np.sum(variance)
        if total_variance > 0:
            self.explained_variance_ratio_ = self.explained_variance_ / total_variance
        else:
            self.explained_variance_ratio_ = np.zeros(k)
            
        return self

    def transform(self, X):
        """Chiếu dữ liệu X lên không gian con k chiều của các thành phần chính."""
        if self.mean_ is None or self.components_ is None:
            raise ValueError("PCA chưa được huấn luyện (chưa gọi fit)!")
        X_arr = np.array(X, dtype=float)
        Xc = X_arr - self.mean_
        return Xc @ self.components_.T

    def fit_transform(self, X, y=None):
        """Khớp và chiếu dữ liệu đồng thời."""
        return self.fit(X, y).transform(X)

    def inverse_transform(self, Z):
        """Tái dựng lại dữ liệu từ không gian con k chiều về không gian ban đầu."""
        if self.mean_ is None or self.components_ is None:
            raise ValueError("PCA chưa được huấn luyện!")
        Z_arr = np.array(Z, dtype=float)
        return Z_arr @ self.components_ + self.mean_


def goc_chinh(V1, V2):
    """
    Đo góc chính (Principal Angles) giữa hai không gian con k chiều được tạo bởi
    hai ma trận trực chuẩn V1 (k x p) và V2 (k x p).
    
    Theo định lý đại số tuyến tính:
        Các giá trị kỳ dị của ma trận V1 @ V2.T chính là cosin của các góc chính:
        sigma_i = cos(theta_i)
        
    Trả về:
        goc_lon_nhat: Góc chính lớn nhất tính bằng độ (degree), trong đoạn [0, 90].
    """
    V1_arr = np.array(V1, dtype=float)
    V2_arr = np.array(V2, dtype=float)
    
    # Đảm bảo số chiều k bằng nhau
    k = min(len(V1_arr), len(V2_arr))
    V1_k = V1_arr[:k]
    V2_k = V2_arr[:k]
    
    # Tính SVD của ma trận tương giao
    s = np.linalg.svd(V1_k @ V2_k.T, compute_uv=False)
    
    # Clip vào [-1, 1] để tránh lỗi số học khi cos xấp xỉ 1
    s_clipped = np.clip(s, -1.0, 1.0)
    goc_do = np.degrees(np.arccos(s_clipped))
    
    # Góc lớn nhất phản ánh độ lệch tối đa giữa hai hệ trục
    return float(np.max(goc_do))


def tat_ca_goc_chinh(V1, V2):
    """Trả về toàn bộ danh sách các góc chính giữa hai không gian con tính bằng độ."""
    V1_arr = np.array(V1, dtype=float)
    V2_arr = np.array(V2, dtype=float)
    k = min(len(V1_arr), len(V2_arr))
    s = np.linalg.svd(V1_arr[:k] @ V2_arr[:k].T, compute_uv=False)
    s_clipped = np.clip(s, -1.0, 1.0)
    return np.degrees(np.arccos(s_clipped))
