"""
Bộ điền khuyết tự viết bằng NumPy (B4, B3 & Phần mở rộng Hướng chiều sâu)
Đề tài DA-04: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn.
Bao gồm:
1. BoDienKhuyetLangGieng (KNNImputer from scratch với khoảng cách nan-Euclidean, hỗ trợ chuan_hoa=True/False)
2. BoDienKhuyetTrungViMot (Median/Mode Imputer)
3. BoDienKhuyetLap (Iterative Imputer tự viết: Ridge tuyến tính + Logistic nhị phân)
4. BoDienKhuyetDaLan (Multiple Imputation M bản điền + quy tắc gộp Rubin)
"""

import numpy as np


def _thong_ke_du_phong(X_arr, cot_hang_muc_indices):
    """Tính trung vị (cột số) và mốt (cột hạng mục) trên tập huấn luyện."""
    n_features = X_arr.shape[1]
    vals_fill = np.zeros(n_features, dtype=float)
    for j in range(n_features):
        col_valid = X_arr[~np.isnan(X_arr[:, j]), j]
        if len(col_valid) > 0:
            if j in cot_hang_muc_indices:
                vals, counts = np.unique(col_valid, return_counts=True)
                vals_fill[j] = vals[np.argmax(counts)]
            else:
                vals_fill[j] = np.median(col_valid)
        else:
            vals_fill[j] = 0.0
    return vals_fill


def _tinh_mean_scale_fit(X_arr):
    """Học mean và std theo cột từ X_train (bỏ qua NaN), tránh chia 0."""
    n_features = X_arr.shape[1]
    mean = np.zeros(n_features, dtype=float)
    scale = np.ones(n_features, dtype=float)
    for j in range(n_features):
        col = X_arr[~np.isnan(X_arr[:, j]), j]
        if len(col) > 0:
            mean[j] = float(np.mean(col))
            s = float(np.std(col))
            scale[j] = s if s > 1e-10 else 1.0
    return mean, scale


class BoDienKhuyetLangGieng:
    """
    Bộ điền khuyết theo k láng giềng gần nhất (KNN Imputer) tự viết bằng NumPy.
    Sử dụng khoảng cách nan-Euclidean theo chuẩn scikit-learn:
        d(x, y) = sqrt( (p / p_present) * sum_{j in present} (x_j - y_j)^2 )
    Khi chuan_hoa=True, khoảng cách được tính trên không gian chuẩn hóa Z-score (học từ X_train)
    nhưng giá trị điền trả về vẫn giữ đúng thang đo gốc của X_train.
    Tách biệt nghiêm ngặt fit() và transform() để ngăn ngừa rò rỉ dữ liệu.
    """

    def __init__(self, n_neighbors=5, weights="uniform", cot_hang_muc_indices=None, chuan_hoa=False):
        self.n_neighbors = n_neighbors
        self.weights = weights
        self.cot_hang_muc_indices = set(cot_hang_muc_indices) if cot_hang_muc_indices is not None else set()
        self.chuan_hoa = chuan_hoa
        self.X_train_ = None
        self.X_train_scaled_ = None
        self.mean_ = None
        self.scale_ = None
        self.cot_trung_vi_ = None

    def fit(self, X, y=None):
        """Học và lưu trữ ma trận tập huấn luyện và giá trị trung vị dự phòng."""
        X_arr = np.array(X, dtype=float).copy()
        self.X_train_ = X_arr
        self.cot_trung_vi_ = _thong_ke_du_phong(X_arr, self.cot_hang_muc_indices)

        if self.chuan_hoa:
            self.mean_, self.scale_ = _tinh_mean_scale_fit(X_arr)
            self.X_train_scaled_ = (X_arr - self.mean_) / self.scale_
        else:
            self.mean_ = np.zeros(X_arr.shape[1], dtype=float)
            self.scale_ = np.ones(X_arr.shape[1], dtype=float)
            self.X_train_scaled_ = X_arr
        return self

    def _tinh_khoang_cach_nan_euclid(self, X_query, X_ref):
        """Tính khoảng cách nan-Euclidean vector hóa giữa X_query (M x p) và X_ref (N x p)."""
        p = X_query.shape[1]
        Mx = ~np.isnan(X_query)
        My = ~np.isnan(X_ref)

        X0 = np.nan_to_num(X_query, nan=0.0)
        Y0 = np.nan_to_num(X_ref, nan=0.0)

        C = Mx.astype(float) @ My.astype(float).T
        S = (X0**2 @ My.astype(float).T) + (Mx.astype(float) @ (Y0**2).T) - 2.0 * (X0 @ Y0.T)
        S = np.maximum(S, 0.0)

        scale = np.zeros_like(C)
        valid = C > 0
        scale[valid] = p / C[valid]

        D2 = np.full_like(C, np.inf)
        D2[valid] = scale[valid] * S[valid]
        return np.sqrt(D2)

    def transform(self, X):
        """Điền khuyết cho ma trận X dựa trên tập huấn luyện đã fit."""
        if self.X_train_ is None:
            raise ValueError("Bộ điền khuyết chưa được fit trên dữ liệu huấn luyện!")

        X_out = np.array(X, dtype=float).copy()
        X_query_scaled = (X_out - self.mean_) / self.scale_ if self.chuan_hoa else X_out
        D = self._tinh_khoang_cach_nan_euclid(X_query_scaled, self.X_train_scaled_)

        n_queries = X_out.shape[0]
        for i in range(n_queries):
            nan_indices = np.where(np.isnan(X_out[i]))[0]
            if len(nan_indices) == 0:
                continue

            for m in nan_indices:
                valid_train_rows = np.where(~np.isnan(self.X_train_[:, m]))[0]
                if len(valid_train_rows) == 0:
                    X_out[i, m] = self.cot_trung_vi_[m]
                    continue

                dists_m = D[i, valid_train_rows]
                k = min(self.n_neighbors, len(valid_train_rows))
                sorted_idx = np.argsort(dists_m)[:k]
                k_closest_rows = valid_train_rows[sorted_idx]
                k_dists = dists_m[sorted_idx]
                k_values = self.X_train_[k_closest_rows, m]

                if m in self.cot_hang_muc_indices:
                    vals, counts = np.unique(k_values, return_counts=True)
                    X_out[i, m] = vals[np.argmax(counts)]
                else:
                    if self.weights == "distance":
                        w = 1.0 / np.maximum(k_dists, 1e-10)
                        X_out[i, m] = np.sum(w * k_values) / np.sum(w)
                    else:
                        X_out[i, m] = np.mean(k_values)

        return X_out

    def fit_transform(self, X, y=None):
        return self.fit(X, y).transform(X)


class BoDienKhuyetTrungViMot:
    """
    Bộ điền khuyết theo Trung vị (cột số) và Mốt (cột hạng mục).
    Khớp chỉ trên tập huấn luyện (fit), sau đó áp dụng cho tập kiểm tra (transform).
    """

    def __init__(self, cot_hang_muc_indices=None):
        self.cot_hang_muc_indices = set(cot_hang_muc_indices) if cot_hang_muc_indices is not None else set()
        self.thong_ke_dien_ = None

    def fit(self, X, y=None):
        X_arr = np.array(X, dtype=float)
        self.thong_ke_dien_ = _thong_ke_du_phong(X_arr, self.cot_hang_muc_indices)
        return self

    def transform(self, X):
        if self.thong_ke_dien_ is None:
            raise ValueError("Bộ điền khuyết chưa được fit!")
        X_out = np.array(X, dtype=float).copy()
        for j in range(X_out.shape[1]):
            nan_mask = np.isnan(X_out[:, j])
            X_out[nan_mask, j] = self.thong_ke_dien_[j]
        return X_out

    def fit_transform(self, X, y=None):
        return self.fit(X, y).transform(X)


class BoDienKhuyetLap:
    """
    Bộ điền khuyết lặp theo hồi quy vòng tròn (Iterative Imputer) tự viết bằng NumPy.
    - Cột số/thứ tự: Hồi quy tuyến tính Ridge (giải nghiệm đóng trên Z-score chuẩn hóa).
    - Cột nhị phân {0, 1}: Hồi quy Logistic có điều chuẩn L2 bằng gradient descent.
    Mọi thống kê và hệ số hồi quy chỉ học trong fit(X_train).
    """

    def __init__(self, max_iter=8, reg_alpha=1.0, tol=1e-3, cot_hang_muc_indices=None):
        self.max_iter = max_iter
        self.reg_alpha = reg_alpha
        self.tol = tol
        self.cot_hang_muc_indices = set(cot_hang_muc_indices) if cot_hang_muc_indices is not None else set()
        self.init_fill_ = None
        self.mean_ = None
        self.scale_ = None
        self.models_ = {}
        self.binary_cols_ = set()
        self.ordinal_levels_ = {}
        self.feature_order_ = []

    @staticmethod
    def _sigmoid(z):
        z_clip = np.clip(z, -20.0, 20.0)
        return 1.0 / (1.0 + np.exp(-z_clip))

    def _fit_ridge(self, X_p, y_t):
        """Giải nghiệm đóng Ridge Linear Regression kèm hệ số chặn."""
        n = X_p.shape[0]
        X_aug = np.column_stack([np.ones(n), X_p])
        d = X_aug.shape[1]
        reg = np.eye(d) * self.reg_alpha
        reg[0, 0] = 0.0
        w = np.linalg.solve(X_aug.T @ X_aug + reg, X_aug.T @ y_t)
        pred = X_aug @ w
        res_std = float(np.std(y_t - pred)) if n > d else float(np.std(y_t))
        return {"loai": "ridge", "w": w, "res_std": max(res_std, 1e-6)}

    def _fit_logistic(self, X_p, y_bin):
        """Huấn luyện Logistic Regression có L2 bằng gradient descent trên NumPy."""
        n = X_p.shape[0]
        X_aug = np.column_stack([np.ones(n), X_p])
        w = np.zeros(X_aug.shape[1], dtype=float)
        lr = 0.25
        for _ in range(120):
            p_hat = self._sigmoid(X_aug @ w)
            grad = (X_aug.T @ (p_hat - y_bin)) / n
            grad[1:] += (self.reg_alpha / n) * w[1:]
            w -= lr * grad
            if np.linalg.norm(grad) < 1e-4:
                break
        return {"loai": "logistic", "w": w, "res_std": 0.0}

    def _predict_col(self, model_info, X_work_scaled, col_idx, rng=None):
        pred_cols = [k for k in range(X_work_scaled.shape[1]) if k != col_idx]
        X_p = X_work_scaled[:, pred_cols]
        X_aug = np.column_stack([np.ones(len(X_p)), X_p])
        if model_info["loai"] == "constant":
            val = np.full(len(X_p), model_info["val"], dtype=float)
            return val, None
        if model_info["loai"] == "logistic":
            prob = self._sigmoid(X_aug @ model_info["w"])
            if rng is not None:
                return (rng.random(len(prob)) < prob).astype(float), prob
            return (prob >= 0.5).astype(float), prob
        # Ridge trên không gian Z-score
        pred_z = X_aug @ model_info["w"]
        if rng is not None and model_info["res_std"] > 0:
            pred_z = pred_z + rng.normal(0.0, model_info["res_std"], size=len(pred_z))
        pred_orig = pred_z * self.scale_[col_idx] + self.mean_[col_idx]
        if col_idx in self.ordinal_levels_:
            levels = self.ordinal_levels_[col_idx]
            idx_nearest = np.argmin(np.abs(pred_orig[:, None] - levels[None, :]), axis=1)
            pred_orig = levels[idx_nearest]
        return pred_orig, None

    def fit(self, X, y=None):
        X_arr = np.array(X, dtype=float)
        n_samples, n_features = X_arr.shape
        self.init_fill_ = _thong_ke_du_phong(X_arr, self.cot_hang_muc_indices)
        self.mean_, self.scale_ = _tinh_mean_scale_fit(X_arr)

        obs_mask = ~np.isnan(X_arr)
        X_curr = X_arr.copy()
        for j in range(n_features):
            X_curr[~obs_mask[:, j], j] = self.init_fill_[j]

        # Xác định cột nhị phân và cột thứ tự rời rạc
        self.binary_cols_ = set()
        self.ordinal_levels_ = {}
        for j in self.cot_hang_muc_indices:
            uniq = np.unique(X_arr[obs_mask[:, j], j])
            if len(uniq) == 2 and set(np.round(uniq, 6)) == {0.0, 1.0}:
                self.binary_cols_.add(j)
            elif len(uniq) > 0:
                self.ordinal_levels_[j] = np.sort(uniq)

        # Điền từ cột khuyết ít nhất đến nhiều nhất
        nan_counts = np.sum(~obs_mask, axis=0)
        self.feature_order_ = [int(j) for j in np.argsort(nan_counts)]

        for _ in range(self.max_iter):
            X_prev = X_curr.copy()
            X_work_s = (X_curr - self.mean_) / self.scale_
            iter_models = {}
            for j in self.feature_order_:
                rows_obs = np.where(obs_mask[:, j])[0]
                pred_cols = [k for k in range(n_features) if k != j]
                if len(rows_obs) < 5:
                    iter_models[j] = {"loai": "constant", "val": self.init_fill_[j], "res_std": 0.0}
                    continue
                if j in self.binary_cols_:
                    y_obs = X_curr[rows_obs, j]
                    if len(np.unique(y_obs)) < 2:
                        iter_models[j] = {"loai": "constant", "val": float(y_obs[0]), "res_std": 0.0}
                    else:
                        iter_models[j] = self._fit_logistic(X_work_s[rows_obs][:, pred_cols], y_obs)
                else:
                    y_obs_z = X_work_s[rows_obs, j]
                    iter_models[j] = self._fit_ridge(X_work_s[rows_obs][:, pred_cols], y_obs_z)

                miss_rows = np.where(~obs_mask[:, j])[0]
                if len(miss_rows) > 0:
                    pred_vals, _ = self._predict_col(iter_models[j], X_work_s[miss_rows], j)
                    X_curr[miss_rows, j] = pred_vals
                    X_work_s[miss_rows, j] = (pred_vals - self.mean_[j]) / self.scale_[j]

            self.models_ = iter_models
            max_delta = np.max(np.abs((X_curr - X_prev) / self.scale_))
            if max_delta < self.tol:
                break
        return self

    def transform(self, X, rng=None):
        if self.init_fill_ is None:
            raise ValueError("BoDienKhuyetLap chưa được fit!")
        X_arr = np.array(X, dtype=float)
        obs_mask = ~np.isnan(X_arr)
        X_curr = X_arr.copy()
        for j in range(X_arr.shape[1]):
            X_curr[~obs_mask[:, j], j] = self.init_fill_[j]

        for it in range(self.max_iter):
            X_prev = X_curr.copy()
            X_work_s = (X_curr - self.mean_) / self.scale_
            # Chỉ thêm nhiễu đa lần ở vòng lặp cuối để giữ phân phối điều kiện ổn định
            cur_rng = rng if (rng is not None and it == self.max_iter - 1) else None
            for j in self.feature_order_:
                miss_rows = np.where(~obs_mask[:, j])[0]
                if len(miss_rows) == 0 or j not in self.models_:
                    continue
                pred_vals, _ = self._predict_col(self.models_[j], X_work_s[miss_rows], j, rng=cur_rng)
                X_curr[miss_rows, j] = pred_vals
                X_work_s[miss_rows, j] = (pred_vals - self.mean_[j]) / self.scale_[j]
            if cur_rng is None and np.max(np.abs((X_curr - X_prev) / self.scale_)) < self.tol:
                if rng is None:
                    break
        return X_curr

    def fit_transform(self, X, y=None):
        return self.fit(X, y).transform(X)


class BoDienKhuyetDaLan:
    """
    Điền khuyết đa lần (Multiple Imputation - M bản điền) dựa trên BoDienKhuyetLap,
    cộng nhiễu phần dư học từ tập huấn luyện để định lượng phương sai trong/giữa các bản điền.
    """

    def __init__(self, n_imputations=5, max_iter=6, reg_alpha=1.0, cot_hang_muc_indices=None, seed=20262027):
        self.n_imputations = n_imputations
        self.seed = seed
        self.base_imputer = BoDienKhuyetLap(
            max_iter=max_iter, reg_alpha=reg_alpha, cot_hang_muc_indices=cot_hang_muc_indices
        )

    def fit(self, X, y=None):
        self.base_imputer.fit(X, y)
        return self

    def transform_nhieu(self, X):
        """Sinh danh sách M ma trận đã điền khuyết độc lập."""
        rng = np.random.default_rng(self.seed)
        return [self.base_imputer.transform(X, rng=rng) for _ in range(self.n_imputations)]

    def transform(self, X):
        """Trả về trung bình của M bản điền."""
        mats = self.transform_nhieu(X)
        return np.mean(np.stack(mats, axis=0), axis=0)


def gop_rubin(cac_gia_tri, cac_phuong_sai_trong=None):
    """
    Gộp kết quả qua M lần điền theo quy tắc Rubin (Rubin's Rules):
    Total Variance T = Within (W) + (1 + 1/M) * Between (B).
    """
    arr = np.asarray(cac_gia_tri, dtype=float)
    M = len(arr)
    q_bar = float(np.mean(arr))
    between_var = float(np.var(arr, ddof=1)) if M > 1 else 0.0
    within_var = float(np.mean(cac_phuong_sai_trong)) if cac_phuong_sai_trong is not None else 0.0
    total_var = within_var + (1.0 + 1.0 / max(M, 1)) * between_var
    return {
        "mean": q_bar,
        "between_std": float(np.sqrt(between_var)),
        "total_std": float(np.sqrt(total_var)),
    }
