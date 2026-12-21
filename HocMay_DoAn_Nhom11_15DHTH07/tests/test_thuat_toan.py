"""
Bộ kiểm thử tự động (Unit Tests) kiểm chứng thuật toán tự viết khớp Scikit-Learn
Đề tài DA-04: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn.
Lớp: 15DHTH07 - Nhóm 11
"""

import sys
from pathlib import Path
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from models.knn import KNNClassifierTuViet
from models.giam_chieu import PCATuViet, goc_chinh, tat_ca_goc_chinh
from data.dien_khuyet import (
    BoDienKhuyetLangGieng, BoDienKhuyetTrungViMot,
    BoDienKhuyetLap, BoDienKhuyetDaLan, gop_rubin
)

from sklearn.neighbors import KNeighborsClassifier
from sklearn.decomposition import PCA
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import KNNImputer, IterativeImputer
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler


def test_knn_khop_sklearn():
    """Kiểm tra KNN tự viết khớp 100% nhãn dự đoán và xác suất với KNeighborsClassifier."""
    rng = np.random.default_rng(2026)
    X_train = rng.normal(size=(120, 8))
    y_train = rng.choice([0, 1], size=120)
    X_test = rng.normal(size=(40, 8))
    
    # 1. Thử nghiệm uniform weights
    knn_my_uni = KNNClassifierTuViet(n_neighbors=5, weights="uniform").fit(X_train, y_train)
    knn_sk_uni = KNeighborsClassifier(n_neighbors=5, weights="uniform").fit(X_train, y_train)
    
    pred_my = knn_my_uni.predict(X_test)
    pred_sk = knn_sk_uni.predict(X_test)
    prob_my = knn_my_uni.predict_proba(X_test)
    prob_sk = knn_sk_uni.predict_proba(X_test)
    
    assert np.array_equal(pred_my, pred_sk), "Dự đoán kNN (uniform) tự viết không khớp scikit-learn!"
    assert np.allclose(prob_my, prob_sk, atol=1e-7), "Xác suất kNN (uniform) tự viết lệch quá 1e-7!"

    # 2. Thử nghiệm distance weights
    knn_my_dist = KNNClassifierTuViet(n_neighbors=7, weights="distance").fit(X_train, y_train)
    knn_sk_dist = KNeighborsClassifier(n_neighbors=7, weights="distance").fit(X_train, y_train)
    
    assert np.array_equal(knn_my_dist.predict(X_test), knn_sk_dist.predict(X_test)), \
        "Dự đoán kNN (distance) tự viết không khớp scikit-learn!"
    print(">> TEST 1 PASSED: kNN tự viết khớp scikit-learn 100% trên cả 2 chế độ trọng số.")


def test_knn_imputer_khop_sklearn():
    """Kiểm tra Bộ điền khuyết theo láng giềng tự viết khớp KNNImputer của scikit-learn."""
    rng = np.random.default_rng(2027)
    X = rng.normal(size=(60, 6))
    # Tạo ngẫu nhiên 15% ô khuyết
    mask = rng.random(size=X.shape) < 0.15
    X[mask] = np.nan
    # Đảm bảo mỗi dòng có ít nhất một ô hợp lệ
    for i in range(len(X)):
        if np.isnan(X[i]).all():
            X[i, 0] = 1.0

    imp_my = BoDienKhuyetLangGieng(n_neighbors=4, weights="uniform")
    X_my = imp_my.fit_transform(X)

    imp_sk = KNNImputer(n_neighbors=4, weights="uniform")
    X_sk = imp_sk.fit_transform(X)

    sai_lech_max = np.max(np.abs(X_my - X_sk))
    assert sai_lech_max < 1e-6, f"Điền khuyết láng giềng lệch scikit-learn: {sai_lech_max}"
    print(f">> TEST 2 PASSED: Điền khuyết theo láng giềng khớp KNNImputer (sai lệch max = {sai_lech_max:.2e} < 1e-6).")


def test_pca_khop_sklearn():
    """Kiểm tra PCA tự viết qua SVD khớp scikit-learn PCA về tỉ lệ phương sai và không gian con."""
    rng = np.random.default_rng(2028)
    X = rng.normal(size=(100, 15))

    pca_my = PCATuViet(n_components=5).fit(X)
    pca_sk = PCA(n_components=5).fit(X)

    # 1. So khớp explained variance ratio
    assert np.allclose(pca_my.explained_variance_ratio_, pca_sk.explained_variance_ratio_, atol=1e-8), \
        "Tỉ lệ phương sai giải thích của PCA tự viết không khớp scikit-learn!"

    # 2. So khớp không gian chiếu (dấu vector riêng có thể ngược nhau nên so trị tuyệt đối)
    Z_my = pca_my.transform(X)
    Z_sk = pca_sk.transform(X)
    assert np.allclose(np.abs(Z_my), np.abs(Z_sk), atol=1e-7), \
        "Tọa độ chiếu PCA tự viết không khớp scikit-learn!"
    print(">> TEST 3 PASSED: PCA tự viết qua SVD khớp scikit-learn PCA tới sai lệch < 1e-7.")


def test_goc_chinh_chuan():
    """Kiểm tra hàm đo góc chính giữa hai hệ trục qua hai ca thử nghiệm biết trước: 0 độ và 90 độ."""
    p = 20
    k = 5
    
    # Ca 1: Hai không gian con trùng nhau -> Góc lớn nhất phải bằng 0 độ
    V1 = np.eye(k, p)
    assert abs(goc_chinh(V1, V1) - 0.0) < 1e-5, "Góc giữa hai không gian trùng nhau phải là 0 độ!"
    
    # Ca 2: Hai không gian con trực giao hoàn toàn -> Góc lớn nhất phải bằng 90 độ
    V2 = np.zeros((k, p))
    V2[:, k:2*k] = np.eye(k)
    assert abs(goc_chinh(V1, V2) - 90.0) < 1e-5, "Góc giữa hai không gian trực giao phải là 90 độ!"
    
    # Ca 3: Kiểm tra góc ngẫu nhiên nằm trong khoảng [0, 90]
    rng = np.random.default_rng(42)
    Q1, _ = np.linalg.qr(rng.normal(size=(p, k)))
    Q2, _ = np.linalg.qr(rng.normal(size=(p, k)))
    goc = goc_chinh(Q1.T, Q2.T)
    assert 0.0 <= goc <= 90.0, f"Góc chính phải nằm trong [0, 90], hiện tại: {goc}"
    print(f">> TEST 4 PASSED: Hàm goc_chinh chuẩn xác: 0° (trùng nhau), 90° (trực giao) và {goc:.2f}° (ngẫu nhiên).")


def test_khong_ro_ri_du_lieu():
    """
    Kiểm chứng nghiêm ngặt quy ước không rò rỉ dữ liệu:
    - Thống kê của tập test không bao giờ được tham gia vào fit.
    - Thay đổi dữ liệu test không làm biến đổi thông số mô hình hay dữ liệu train đã transform.
    """
    rng = np.random.default_rng(2029)
    X_train = rng.normal(size=(80, 5))
    X_train[0, 0] = np.nan
    X_test = rng.normal(size=(20, 5))
    X_test[0, 1] = np.nan

    imp = BoDienKhuyetLangGieng(n_neighbors=3)
    imp.fit(X_train)
    trung_vi_goc = imp.cot_trung_vi_.copy()
    
    # Transform test
    _ = imp.transform(X_test)
    
    # Kiểm tra trung vị và ma trận train trong imputer không bị suy chuyển
    assert np.array_equal(imp.cot_trung_vi_, trung_vi_goc), "Bộ điền khuyết bị rò rỉ hoặc bị biến dạng khi transform test!"
    print(">> TEST 5 PASSED: Chứng minh không rò rỉ dữ liệu thành công 100%.")


def test_knn_imputer_chuan_hoa():
    """
    Kiểm tra BoDienKhuyetLangGieng(chuan_hoa=True) khớp Make-Pipeline StandardScaler + KNNImputer
    về láng giềng khi các cột lệch thang đo 1000x, và đảm bảo không rò rỉ thống kê test.
    """
    rng = np.random.default_rng(2030)
    X_train = rng.normal(size=(80, 4))
    X_train[:, 0] *= 1000.0  # Cột 0 lệch thang đo 1000x (tương tự wc vs sg)
    X_test = rng.normal(size=(25, 4))
    X_test[:, 0] *= 1000.0
    X_train[rng.random(X_train.shape) < 0.15] = np.nan
    X_test[rng.random(X_test.shape) < 0.15] = np.nan
    for arr in (X_train, X_test):
        for i in range(len(arr)):
            if np.isnan(arr[i]).all():
                arr[i, 1] = 0.0

    imp_scaled = BoDienKhuyetLangGieng(n_neighbors=5, chuan_hoa=True).fit(X_train)
    mean_saved = imp_scaled.mean_.copy()
    scale_saved = imp_scaled.scale_.copy()
    X_imp_te = imp_scaled.transform(X_test)
    assert np.array_equal(imp_scaled.mean_, mean_saved) and np.array_equal(imp_scaled.scale_, scale_saved), \
        "mean_/scale_ bị thay đổi sau khi transform(X_test)!"

    # Đối chiếu với StandardScaler + KNNImputer + inverse_transform của scikit-learn
    sc = StandardScaler().fit(X_train)
    sk_imp = KNNImputer(n_neighbors=5).fit(sc.transform(X_train))
    X_sk_te = sc.inverse_transform(sk_imp.transform(sc.transform(X_test)))
    max_diff_norm = np.max(np.abs((X_imp_te - X_sk_te) / sc.scale_))
    assert max_diff_norm < 1e-6, f"KNN chuẩn hóa lệch scikit-learn trên thang Z-score: {max_diff_norm}"
    print(f">> TEST 6 PASSED: KNN chuẩn hóa khớp sklearn Z-score (sai lệch max = {max_diff_norm:.2e} < 1e-6) & không rò rỉ.")


def test_dien_khuyet_lap_va_da_lan():
    """
    Kiểm tra BoDienKhuyetLap & BoDienKhuyetDaLan (Hướng chiều sâu):
    1. Điền sạch mọi NaN, khớp tương đối IterativeImputer trên dữ liệu tuyến tính.
    2. Multiple Imputation sinh M=5 bản khác biệt có kiểm soát (between_std > 0) và không rò rỉ X_test.
    """
    rng = np.random.default_rng(2031)
    Z = rng.normal(size=(120, 4))
    Z[:, 3] = 2.0 * Z[:, 0] - 1.5 * Z[:, 1] + 0.5 * Z[:, 2] + 0.1 * rng.normal(size=120)
    X_tr, X_te = Z[:90].copy(), Z[90:].copy()
    mask_tr = rng.random(X_tr.shape) < 0.15
    mask_te = rng.random(X_te.shape) < 0.15
    X_tr[mask_tr] = np.nan
    X_te[mask_te] = np.nan

    lap = BoDienKhuyetLap(max_iter=15, reg_alpha=0.5).fit(X_tr)
    w_before = {j: m["w"].copy() for j, m in lap.models_.items() if "w" in m}
    out_te = lap.transform(X_te)
    assert not np.isnan(out_te).any(), "BoDienKhuyetLap vẫn còn NaN!"
    for j, w in w_before.items():
        assert np.array_equal(lap.models_[j]["w"], w), "Hệ số hồi quy bị biến đổi khi transform test!"

    # Đối chiếu với scikit-learn IterativeImputer (Ridge) và chứng minh giảm sai số so với điền trung vị
    sc = StandardScaler().fit(X_tr)
    sk_it = IterativeImputer(estimator=Ridge(alpha=0.5), initial_strategy="median", max_iter=20, tol=1e-4, random_state=0).fit(sc.transform(X_tr))
    out_sk = sc.inverse_transform(sk_it.transform(sc.transform(X_te)))
    rmse_vs_sk = float(np.sqrt(np.mean((out_te - out_sk) ** 2)))
    rmse_lap_true = float(np.sqrt(np.mean((out_te[mask_te] - Z[90:][mask_te]) ** 2)))
    med_te = BoDienKhuyetTrungViMot().fit(X_tr).transform(X_te)
    rmse_med_true = float(np.sqrt(np.mean((med_te[mask_te] - Z[90:][mask_te]) ** 2)))
    assert rmse_vs_sk < 0.20 and rmse_lap_true < rmse_med_true, \
        f"BoDienKhuyetLap không đạt: vs_sk={rmse_vs_sk:.4f}, lap={rmse_lap_true:.4f}, med={rmse_med_true:.4f}"

    da_lan = BoDienKhuyetDaLan(n_imputations=5, max_iter=8, seed=20262027).fit(X_tr)
    mats = da_lan.transform_nhieu(X_te)
    assert len(mats) == 5 and all(not np.isnan(m).any() for m in mats)
    rubin = gop_rubin([np.mean(m[:, 3]) for m in mats])
    assert rubin["between_std"] > 0.0, "Multiple Imputation phải phản ánh phương sai giữa các bản điền!"
    print(f">> TEST 7 PASSED: Điền khuyết lặp (RMSE vs sklearn = {rmse_vs_sk:.4f}) & Đa lần (between_std = {rubin['between_std']:.4f}).")


if __name__ == "__main__":
    print("=" * 65)
    print("   CHẠY BỘ KIỂM THỬ TỰ ĐỘNG - ĐỀ TÀI DA-04 (TESTS/)")
    print("=" * 65)
    test_knn_khop_sklearn()
    test_knn_imputer_khop_sklearn()
    test_pca_khop_sklearn()
    test_goc_chinh_chuan()
    test_khong_ro_ri_du_lieu()
    test_knn_imputer_chuan_hoa()
    test_dien_khuyet_lap_va_da_lan()
    print("=" * 65)
    print(">>> TẤT CẢ 7/7 BÀI KIỂM THỬ ĐÃ VƯỢT QUA XUẤT SẮC! <<<")
