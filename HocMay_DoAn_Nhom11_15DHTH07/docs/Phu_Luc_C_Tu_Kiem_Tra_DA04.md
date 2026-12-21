# PHỤ LỤC C: BẢNG TỰ KIỂM TRA (CHECKLIST) TRƯỚC KHI NỘP ĐỒ ÁN DA-04

**Đề tài:** DA-04 — Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn (Chronic Kidney Disease)  
**Nhóm thực hiện:** Nhóm 11 — Lớp 15DHTH07 (`010110103612`)  
**Thành viên:** Nguyễn Công Khoa (`2001240204`), Nguyễn Minh Tâm (`2001240423`), Tạ Nguyễn Nhật Tiến (`2033211322`)

---

## I. Thuật toán Tự viết & Thực nghiệm Khoa học

| Hạng mục (theo tài liệu `07` & `07b`) | Kết quả kiểm tra thực tế | Tệp / Bằng chứng |
| :--- | :---: | :--- |
| Cài đặt kNN, PCA (SVD), Góc chính bằng NumPy | **ĐẠT** | `models/knn.py`, `models/giam_chieu.py` |
| Cài đặt Điền khuyết (Median, KNN Z-score, Điền lặp Ridge/Log, Đa lần M=5 + Rubin) | **ĐẠT** | `data/dien_khuyet.py`, `data/tien_xu_ly.py` |
| Kiểm thử đơn vị đối chiếu `scikit-learn` (`tests/test_thuat_toan.py`) | **7/7 PASSED** | SAI SỐ: KNN `0.00`, Z-KNN `2.32e-16`, PCA `< 1e-8` |
| Thiết kế không rò rỉ (`RepeatedStratifiedKFold(5, 10) = 50 lượt`) | **ĐẠT** | `experiments/chay.py` (`ba_nhanh_quet_k.csv`) |
| Đo góc chính 3 nhánh (`k=1..10`) & Scree 24 PC (`PC1=31.18%`, `PC1..5=56.43%`) | **ĐẠT** | `goc_chinh_3_nhanh.csv`, `phuong_sai_tich_luy.csv` |
| Đối chứng chân lý gốc (`158` ca × `5%..20%` × `10` lặp) đo **Normalized RMSE (σ)** & theo cột | **ĐẠT** | `xoa_them_o.csv`, `sai_so_theo_cot.csv` |
| Đầy đủ **8 Baselines** (incl. `Sklearn KNNImputer + KNeighbors`, Hemo ablation) + Wilcoxon (`n=50`) | **ĐẠT** | `so_sanh_baselines.csv` (`p = 3.54e-07`, `FP = 0`) |
| Gom cụm K-Means (`k=2`, ARI `0.4208`) & phân tích `96` ca khuyết `>= 5` ô (`93.8%` CKD - MNAR) | **ĐẠT** | `gom_cum_va_khuyet.csv`, `13_pca_benh_nhan_khuyet_nhieu.png` |
| **Hướng mở rộng chiều sâu:** So sánh 4 phương pháp qua 3 cơ chế **MCAR / MAR / MNAR** | **ĐẠT** | `mo_rong_3_co_che.csv`, `15_mo_rong_3_co_che_va_da_lan.png` |

---

## II. Ứng dụng Web 6 Màn hình & Chuẩn Kỹ thuật (`07b`)

| Yêu cầu kỹ thuật (`07b`) | Kết quả kiểm tra thực tế | Ghi chú xác minh |
| :--- | :---: | :--- |
| Đủ 6 màn hình (`5` bắt buộc + `1` đặc thù DA-04) | **ĐẠT** | `app/static/index.html`, `app/screenshots/man_hinh_1..6.png` |
| Chạy 100% offline trên `localhost` với 3 lệnh chuẩn | **ĐẠT** | Đã loại 100% URL CDN ngoài, dùng `chart.min.js` cục bộ |
| Không chứa training/`fit()` trong HTTP GET handler | **ĐẠT** | Phục vụ `/api/pca` (`23 ms`) & `/api/dac_thu` (`15.5 ms`) từ cache |
| Nhập đủ 24 chỉ số ở Màn hình 2 & hỗ trợ `?` | **ĐẠT** | Nút *Sử dụng mẫu này* điền đủ 24 trường + đối chiếu 4 mô hình |
| Nút **Dừng huấn luyện** + bảng P/R/F1 từng lớp ở Màn hình 3 | **ĐẠT** | `POST /api/train/stop` & bảng từng lớp từ Confusion Matrix |
| Dải sai lệch chuẩn `± std`, sắp xếp bảng & chống Path Traversal | **ĐẠT** | `charts.js` ribbon/whiskers & HTTP 400 với `../` trên `/download_csv` |
| Chuẩn tương phản **WCAG AA ≥ 4.5:1**, chống mù màu đỏ–lục & không dùng `alert()` | **ĐẠT** | `--text-muted` `6.50:1`, phân biệt hình dạng (`▲/●/■`) ở MH4 & MH6, click dòng 400×24 xem hồ sơ |
| Kiểm thử Chrome DevTools (1920px & 768px, mô phỏng tắt server) | **ĐẠT** | `0` JS page exceptions, không tràn ngang ở 1920px & 768px |
| Wireframe & `app/README_APP.md` kèm 6 ảnh chụp | **ĐẠT** | `wireframe_6_man_hinh.png` & `app/README_APP.md` |

---

## III. Hồ sơ Nộp cuối kỳ (`13. Danh mục nộp cuối kỳ`)

| Tài liệu nộp | Trạng thái | Tệp tương ứng |
| :--- | :---: | :--- |
| Báo cáo đồ án chuẩn HUIT (15–25 trang nội dung, PDF + Word) | **ĐẠT** | `baocao.pdf`, `BaoCao_DoAn_DA04_Nhom11.docx` |
| Slide bảo vệ 13 phút (`.pptx`) | **ĐẠT** | `docs/Slide_BaoVe_DA04_Nhom11.pptx` |
| Biên bản họp nhóm đồ án (`>= 2` buổi họp có phân công & ký xác nhận) | **ĐẠT** | `docs/Bien_Ban_Hop_Nhom_DoAn.docx` |
| Danh sách phụ thuộc cố định phiên bản (`==`) | **ĐẠT** | `requirements.txt` |
| Báo cáo thử nghiệm người dùng (3 người ngoài nhóm) | **MẪU SẴN SÀNG** | `docs/Mau_Bien_Ban_Thu_Nghiem_Nguoi_Dung.docx` *(Cần 3 bạn lớp khác trải nghiệm thực tế và ký tên trước khi nộp)* |
| Video demo dự phòng 3–5 phút (`.mp4`) | **CHƯA QUAY** | *Sinh viên quay màn hình trực tiếp Web App + 3 lệnh chạy trước ngày nộp 22/12* |
