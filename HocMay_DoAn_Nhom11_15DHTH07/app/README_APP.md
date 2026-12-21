# Ứng dụng Web Hỗ trợ Chẩn đoán Bệnh Thận Mạn (DA-04)

- **Đề tài:** DA-04 — Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn (Chronic Kidney Disease)
- **Nhóm 11 — Lớp 15DHTH07 (Học phần 010110103612):** Nguyễn Công Khoa (2001240204), Nguyễn Minh Tâm (2001240423), Tạ Nguyễn Nhật Tiến (2033211322)
- **Kiến trúc:** FastAPI + Vanilla HTML/CSS/JS + Offline Chart.js (`chart.min.js`) + HTML5 Canvas (100% chạy ngoại tuyến trên `localhost`, không CDN, không `alert()`).

---

## 1. Hướng dẫn Chạy Ngoại tuyến (3 Lệnh Chuẩn)

Mở terminal tại thư mục gốc `HocMay_DoAn_Nhom11_15DHTH07/`:

```bash
# Lệnh 1: Cài đặt thư viện đã cố định phiên bản
pip install -r requirements.txt

# Lệnh 2: Huấn luyện mô hình ngoại tuyến & tạo cache khám phá cho giao diện (nếu chưa có)
python app/huan_luyen_luu_tru.py

# Lệnh 3: Khởi động Web App trên máy cục bộ
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Sau đó mở trình duyệt tại: `http://127.0.0.1:8000`

---

## 2. Wireframe Kiến trúc 6 Màn hình

![Wireframe 6 Màn hình DA-04](screenshots/wireframe_6_man_hinh.png)

---

## 3. Đặc tả & Ảnh chụp Thực tế 6 Màn hình (Chụp từ Trình duyệt Chrome Headless)

### Màn hình 1: Tổng quan Dữ liệu & Kiểm kê (`GET /api/thong_ke`, `GET /api/mau`)
- Hiển thị 4 thẻ KPI (`400 bệnh nhân`, `24 thuộc tính`, `1.012 ô khuyết`, `0 dòng trùng lặp`), sơ đồ quy trình 5 bước không rò rỉ, biểu đồ phân bố 2 lớp, biểu đồ cột tần suất ô khuyết, bảng thống kê mô tả **đầy đủ 24 cột** (`min/median/mean/std/max/mode`) và bảng 5 bệnh nhân mẫu có nút **"Sử dụng mẫu này"** chuyển thẳng dữ liệu sang Màn hình 2.

![Màn hình 1](screenshots/man_hinh_1.png)

### Màn hình 2: Chẩn đoán Lâm sàng trên Hồ sơ Mới (`POST /api/du_doan`)
- Biểu mẫu đủ **24 chỉ số xét nghiệm** (11 biến số + 13 hạng mục, có tùy chọn để trống `?`).
- Tự động nội suy ô khuyết bằng `BoDienKhuyetLangGieng(chuan_hoa=True)` nhập trực tiếp từ `data/dien_khuyet.py`, cảnh báo lâm sàng (`hemo`, `sc`, `bu`, `al`, `sg`, `bp`, `htn`, `dm`), và đối chiếu song song **4 mô hình** (`Majority`, `kNN 24D`, `Sklearn KNNImputer + KNeighbors`, `kNN+PCA k=5`).

![Màn hình 2](screenshots/man_hinh_2.png)

### Màn hình 3: Huấn luyện lại & Kiểm thử Stratified CV (`POST /api/train`, `POST /api/train/stop`, `GET /api/train/status`)
- Tùy chỉnh `K_nn`, trọng số (`uniform`/`distance`), nhánh điền khuyết (`knn`, `median`, `iterative`, `drop`), số chiều `k` PCA, nút **Bắt đầu** & **Dừng Huấn luyện**, nhật ký live, Confusion Matrix 2×2 và bảng **Precision / Recall / F1 theo từng lớp**.

![Màn hình 3](screenshots/man_hinh_3.png)

### Màn hình 4: Khám phá Giảm chiều PCA & Không gian Con (`GET /api/pca?k=...`, `GET /api/goc_chinh`)
- Zero `fit()` trong HTTP GET (đọc 100% từ `pca_cache.json`). Thanh trượt `k = 1..24` cập nhật đồng thời Scree Plot (vạch vàng đánh dấu `k`), đường cong F1 3 nhánh từ 50 lượt CV, đồ thị phân tán 2D `PC1 vs PC2` (400 ca), bảng hệ số tải Loadings và bảng Góc chính không gian con.

![Màn hình 4](screenshots/man_hinh_4.png)

### Màn hình 5: Bảng Tổng kết 8 Mô hình & Xuất CSV (`GET /api/results`, `GET /api/download_csv`)
- Biểu đồ đường F1 kèm **dải sai lệch chuẩn (`mean ± std`)** và biểu đồ cột ngang **8 mô hình kèm thanh sai số (error whiskers)**. Bảng hỗ trợ sắp xếp theo mọi cột khi nhấp tiêu đề và nút tải CSV an toàn (chống Path Traversal).

![Màn hình 5](screenshots/man_hinh_5.png)

### Màn hình 6 (Đặc thù Đề tài DA-04): Bản đồ Ô khuyết & Mô phỏng Xóa thêm (`GET /api/dac_thu`, `POST /api/mo_phong_xoa_them`)
- Canvas ma trận ô khuyết 400 × 24 có bộ lọc 96 ca khuyết nhiều (`>= 5 ô`), thanh trượt mô phỏng xóa `0%..30%` trên 158 ca gốc đo `Normalized RMSE (σ)` và góc xoay trục PCA, cùng Canvas 3 khung `PC1 vs PC2` so sánh góc chính (`35.50° / 29.09° / 24.23°`).

![Màn hình 6](screenshots/man_hinh_6.png)
