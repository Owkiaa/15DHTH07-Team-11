# ĐỒ ÁN MÔN HỌC HỌC MÁY — ĐỀ TÀI DA-04

**Tên đề tài:** Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn (Chronic Kidney Disease — CKD) — Xử lý giá trị khuyết thiếu, Chuẩn hóa đa thang đo & Giảm chiều PCA kết hợp Phân lớp kNN

- **Lớp:** 15DHTH07 (Mã LHP: 010110103612)
- **Giảng viên hướng dẫn:** TS. Nguyễn Tuấn Anh
- **Nhóm 11:**
  - Nguyễn Công Khoa (`2001240204`) — Nhóm trưởng
  - Nguyễn Minh Tâm (`2001240423`)
  - Tạ Nguyễn Nhật Tiến (`2033211322`)

---

## 1. Cấu trúc Thư mục Dự án

```text
HocMay_DoAn_Nhom11_15DHTH07/
├── README.md                                  # Tài liệu tổng quan & hướng dẫn tái lập
├── BaoCao_DoAn_DA04_Nhom11.docx               # Báo cáo Word (18+ trang nội dung)
├── baocao.pdf                                 # Báo cáo PDF nộp bài chính thức (chuẩn HUIT)
├── requirements.txt                           # Thư viện cố định phiên bản (==)
├── data/
│   ├── raw/kidney_disease.csv                 # Dữ liệu gốc UCI CKD (400 bệnh nhân x 24 đặc trưng)
│   ├── nap.py                                 # B1: Nạp CSV & chuẩn hóa ký tự khuyết ('?', '\t?', ' yes')
│   ├── dien_khuyet.py                         # B3: Median/Mode, KNN (Z-score), Điền lặp (Iterative Ridge/Logistic) & Đa lần (M=5)
│   └── tien_xu_ly.py                          # B3: Mã hóa 24 đặc trưng & đường ống CV phi rò rỉ
├── models/
│   ├── knn.py                                 # B4: Phân lớp kNN tự viết hoàn toàn bằng NumPy
│   ├── giam_chieu.py                          # B3-B4: PCA (SVD) tự viết & tính góc chính (Principal Angles)
│   └── doi_chieu.py                           # B5: Majority Baseline & các độ đo đánh giá
├── experiments/
│   ├── cau_hinh.py                            # Tham số cố định (HAT_GIONG=20262027, 5 folds x 10 repeats = 50 lượt)
│   └── chay.py                                # Chạy toàn bộ 6 cụm thí nghiệm khoa học (--tat-ca)
├── analysis/
│   ├── kham_pha.py                            # B2: Vẽ 7 biểu đồ EDA (01..07)
│   ├── ve_hinh.py                             # B5: Vẽ 8 biểu đồ kết quả thí nghiệm (08..15)
│   ├── ve_wireframe.py                        # Vẽ sơ đồ Wireframe 6 màn hình Web App
│   └── tao_baocao_word.py                     # Tạo tự động báo cáo Word chuẩn HUIT & xuất baocao.pdf
├── tests/
│   └── test_thuat_toan.py                     # 7 bài kiểm thử đơn vị (Unit tests) thuật toán tự viết vs scikit-learn
├── results/
│   ├── ba_nhanh_quet_k.csv                    # 50 lượt CV: 3 nhánh x 11 giá trị k (2..24)
│   ├── goc_chinh_3_nhanh.csv                  # Góc chính không gian con PCA giữa 3 nhánh
│   ├── phuong_sai_tich_luy.csv                # Scree data 24 thành phần (KNN Z-score)
│   ├── xoa_them_o.csv                         # Đối chứng chân lý gốc (158 ca x 5%..20% x 10 lặp, Normalized RMSE)
│   ├── sai_so_theo_cot.csv                    # Độ nhạy NRMSE & góc lệch PCA trên từng cột trong 24 cột
│   ├── mo_rong_3_co_che.csv                   # Hướng chiều sâu: MCAR / MAR / MNAR x 4 phương pháp (incl. MI M=5)
│   ├── so_sanh_baselines.csv                  # 8 mô hình đối chiếu + kiểm định Wilcoxon ghép cặp (n=50)
│   ├── tong_hop_ma_tran_nham_lan.csv          # Tổng hợp TN/FP/FN/TP trên 4.000 lượt dự đoán out-of-fold
│   ├── gom_cum_va_khuyet.csv                  # K-Means (k=2) & Phân tích 96 ca khuyết >= 5 ô (MNAR)
│   └── hinh/                                  # 16 biểu đồ 300 DPI (00_wireframe .. 15_mo_rong)
├── app/                                       # Web App 6 màn hình chạy 100% offline (FastAPI + Chart.js)
│   ├── main.py, huan_luyen_luu_tru.py, README_APP.md
│   ├── api/, models/, static/, screenshots/
└── docs/                                      # Tài liệu bổ sung: Slide thuyết trình, Biên bản họp, Phụ lục C, Mẫu thử nghiệm
```

---

## 2. Hướng dẫn Tái lập Thí nghiệm & Kiểm thử (3 Bước)

```bash
# 1. Cài đặt phụ thuộc
pip install -r requirements.txt

# 2. Chạy kiểm thử đơn vị (7/7 tests: PCA, kNN, Z-score Imputer, Iterative/Multiple Imputer, chống rò rỉ)
python tests/test_thuat_toan.py

# 3. Chạy lại toàn bộ 6 cụm thí nghiệm khoa học (50 lượt CV) và vẽ lại toàn bộ hình
python experiments/chay.py --tat-ca
# (Hoặc chạy riêng phần 3 nhánh & góc chính PCA: python experiments/chay.py --ba-nhanh)
python analysis/ve_hinh.py
```

Để chạy Web App chẩn đoán tương tác (6 màn hình ngoại tuyến), xem chi tiết tại [`app/README_APP.md`](app/README_APP.md).

---

## 3. Tóm tắt Kết quả Khoa học Chính (5-Fold × 10 Lặp = 50 Lượt CV)

| Mô hình / Nhánh đánh giá | Accuracy (% ± std) | F1-Score (% ± std) | Wilcoxon p (vs kNN 24D) |
| :--- | :---: | :---: | :---: |
| 1. Đoán lớp đa số (`ckd`) | `62.50% ± 0.00%` | `76.92% ± 0.00%` | `6.48e-10` |
| 2. kNN tự viết (Trung vị, 24 chiều gốc) | `96.90% ± 1.59%` | `97.44% ± 1.33%` | `6.17e-05` |
| 3. `Sklearn KNNImputer + KNeighbors` (24 chiều) | `96.25% ± 1.82%` | `96.88% ± 1.55%` | `8.60e-03` |
| 4. kNN tự viết (Điền KNN Z-score, 24 chiều gốc) | `95.95% ± 1.98%` | `96.62% ± 1.70%` | `1.00` (gốc đối chứng) |
| **5. kNN tự viết + PCA (`k=5`, Điền KNN Z-score)** | **`97.97% ± 1.52%`** | **`98.34% ± 1.27%`** | **`3.54e-07`** |
| 6. Cây quyết định (`DecisionTreeClassifier Gini`) | `97.67% ± 1.89%` | `98.13% ± 1.50%` | `8.36e-06` |
| 7. Mô hình BỎ Hemoglobin (23 đặc trưng) | `95.25% ± 2.09%` | `96.02% ± 1.81%` | `6.02e-04` |
| 8. Mô hình CHỈ DÙNG Hemoglobin (1 đặc trưng) | `88.38% ± 3.55%` | `90.42% ± 2.99%` | `1.15e-09` |

- **Khám phá quan trọng:** Khi sửa lỗi thang đo bằng **Z-score trước khi tính khoảng cách `nan-Euclidean`** (`chuan_hoa=True`), `wc` (độ lệch chuẩn > 3.000) không còn chi phối việc tìm láng giềng, giúp `kNN + PCA (k=5)` đạt **F1 = 98.34% ± 1.27%**, giữ **0 báo động giả (`FP = 0`)** trên toàn bộ `4.000` lượt đánh giá out-of-fold, đồng thời giảm phân nửa số ca bỏ sót bệnh (`FN` từ `16.2` xuống `8.1` ca / lần lặp) so với 24 chiều thô (`p = 3.54e-07`).
- **Mở rộng chiều sâu:** So sánh 4 chiến lược điền khuyết (`Median`, `KNN Z-score`, `Iterative Ridge/Logistic` tự viết, `Multiple Imputation M=5 + Rubin`) qua 3 cơ chế khuyết (`MCAR`, `MAR`, `MNAR`) khẳng định dưới `MNAR`, mọi bộ điền đơn biến suy giảm mạnh (NRMSE `1.54–1.90 σ`), đòi hỏi cảnh báo độ bất định lâm sàng khi bệnh nhân thiếu `>= 5` chỉ số.
