# HỌC PHẦN HỌC MÁY (MACHINE LEARNING)
## BÀI TẬP NHÓM · LỚP 15DHTH07 · HỌC KỲ 1, NĂM HỌC 2026 - 2027
**Khoa Công nghệ Thông tin · Trường Đại học Công Thương TP. Hồ Chí Minh (HUIT)**

---

### THÔNG TIN NHÓM THỰC HIỆN: NHÓM 11
* **Mã đề tài phân công:** **N04**
* **Tên đề tài:** **Phân loại bảy loại khuyết tật trên tấm thép** (`steel-plates-fault`)
* **Bộ dữ liệu chuẩn:** `fetch_openml("steel-plates-fault", version=3, as_frame=True, parser="auto")`
* **Kích thước dữ liệu:** 1.941 mẫu × 27 đặc trưng kỹ thuật, 7 nhãn khuyết tật (*Pastry, Z_Scratch, K_Scratch, Stains, Dirtiness, Bumps, Other_Faults*).

| STT | Họ và tên | MSSV | Vai trò | Nhiệm vụ chính |
| :---: | :--- | :---: | :---: | :--- |
| 1 | **Nguyễn Công Khoa** | **2001240204** | **Nhóm trưởng** | Điều phối, ANOVA & Scatter 2D, 4 mô hình CV5, Câu hỏi 1 |
| 2 | **Nguyễn Minh Tâm** | **2001240423** | **Thành viên** | Kiểm kê 27 cột, EDA, Validation Curve, Câu hỏi 2, đóng gói |
| 3 | **Tạ Nguyễn Nhật Tiến** | **2033211322** | **Thành viên** | Phân bố 7 lớp, Violin Plot, tương quan `|r|>0.90`, gom cụm, Phần C |

> *Lưu ý bảo mật:* Điểm và hệ số đánh giá chéo cá nhân (`0,70–1,10`) được mỗi thành viên tự điền và nộp kín riêng theo quy định đề bài, không công khai trong hồ sơ nhóm.

---

### CẤU TRÚC THƯ MỤC DỰ ÁN (ĐÃ TINH GỌN CHUẨN MỰC)

```
d:/Học Máy/HocMay_BTN_Nhom11_15DHTH07/
├── baocao.pdf                                      # [1] Báo cáo chính thức 17 trang nội dung (25 trang tổng, chuẩn HUIT)
├── BaoCao_BTN_N04_Nhom11.docx                      # [1b] Bản Word chuẩn mẫu HUIT của báo cáo nhóm
├── bien_ban_hop.pdf                                # [2] Biên bản họp nhóm 3 buổi đầy đủ chữ ký
├── phan_cong.xlsx                                  # [3] Bảng phân công chi tiết WBS & theo dõi tiến độ
├── Slide_ThuyetTrinh_BTN_N04_Nhom11.pptx           # [4] Slide thuyết trình PowerPoint (10 trang)
├── ma_nguon/                                       # [5] Thư mục mã nguồn và dữ liệu thực nghiệm
│   ├── chay_toan_bo.py                             # Script chạy lại toàn bộ quy trình A -> B
│   ├── phan_A_kham_pha.py                          # Phần A: EDA, bảng kiểm kê, 6 biểu đồ, ANOVA F-test
│   ├── phan_B_mo_hinh.py                           # Phần B: 4 mô hình CV5, gom cụm, trả lời 2 câu hỏi
│   ├── HocMay_BTN_Nhom11_SteelPlatesFault.ipynb    # Jupyter Notebook hoàn chỉnh, trực quan
│   ├── requirements.txt                            # Danh sách các thư viện cần cài đặt
│   ├── ket_qua/                                    # 13 file CSV/TXT chứa toàn bộ số liệu thực nghiệm
│   └── hinh_anh/                                   # 12 biểu đồ độ phân giải cao 300 DPI
├── tools/                                          # Thư mục chứa các công cụ sinh tài liệu & đóng gói
│   ├── tao_baocao_word.py                          # Script chuẩn hóa Word/PDF mẫu HUIT
│   ├── tao_bien_ban_hop_pdf.py                     # Script sinh bien_ban_hop.pdf
│   ├── tao_notebook.py                             # Script tạo file Jupyter Notebook
│   ├── tao_phan_cong_excel.py                      # Script tạo phan_cong.xlsx
│   ├── tao_phieu_danh_gia_cheo.py                  # Script sinh các phiếu đánh giá chéo PDF
│   ├── tao_slide_btn.py                            # Script tạo Slide PowerPoint N04 (10 trang)
│   └── dong_goi_nop_bai.py                         # Script đóng gói gói nén .zip nộp bài
├── README.md                                       # File hướng dẫn tổng quan dự án
└── (Gói nộp chuẩn đặt tại thư mục cha: d:/Học Máy/HocMay_BTN_Nhom11_15DHTH07.zip)
    (Phiếu đánh giá chéo nộp kín riêng đặt tại: d:/Học Máy/Phieu_Danh_Gia_Cheo_Nop_Rieng/)
```

---

### HƯỚNG DẪN CÀI ĐẶT VÀ CHẠY THỰC NGHIỆM

1. **Cài đặt môi trường:**
   ```bash
   pip install -r ma_nguon/requirements.txt
   ```

2. **Chạy toàn bộ pipeline thực nghiệm (chạy từ thư mục gốc hay `ma_nguon/` đều được):**
   ```bash
   python ma_nguon/chay_toan_bo.py
   ```
   *Toàn bộ 13 file kết quả CSV/TXT sẽ lưu vào `ma_nguon/ket_qua/` và 12 biểu đồ chất lượng cao sẽ lưu vào `ma_nguon/hinh_anh/`.*

3. **Chạy Jupyter Notebook:**
   * Mở file `ma_nguon/HocMay_BTN_Nhom11_SteelPlatesFault.ipynb` bằng VSCode, JupyterLab hoặc Google Colab để tương tác trực tiếp với từng cell lệnh.

4. **Đóng gói file nộp bài:**
   ```bash
   python tools/dong_goi_nop_bai.py
   ```
   *File nén chuẩn `HocMay_BTN_Nhom11_15DHTH07.zip` sẽ được tạo tại thư mục cha (`d:/Học Máy/HocMay_BTN_Nhom11_15DHTH07.zip`) sẵn sàng nộp lên hệ thống (không chứa `phieu_danh_gia_cheo/`).*
