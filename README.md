# 15DHTH07 — Team 11 | Hồ sơ Nộp Học phần Học Máy (010110103612)

- **Trường:** Đại học Công Thương TP. Hồ Chí Minh (HUIT) — Khoa Công nghệ Thông tin
- **Lớp học phần:** `15DHTH07` — Học kỳ 1, năm học 2026–2027
- **Giảng viên hướng dẫn:** TS. Nguyễn Tuấn Anh
- **Thành viên Nhóm 11:**
  1. **Nguyễn Công Khoa** — `2001240204` *(Nhóm trưởng)*
  2. **Nguyễn Minh Tâm** — `2001240423`
  3. **Tạ Nguyễn Nhật Tiến** — `2033211322`

---

## Cấu trúc Kho lưu trữ

| Thư mục | Nội dung |
|---|---|
| `Bai_Tap_Ca_Nhan/` | Đủ Bài tập cá nhân của cả 3 thành viên:<br>• `HocMay_BTCN_2001240204/` *(Nguyễn Công Khoa)*<br>• `HocMay_BTCN_2001240423/` *(Nguyễn Minh Tâm)*<br>• `HocMay_BTCN_2033211322/` *(Tạ Nguyễn Nhật Tiến)* |
| `HocMay_BTN_Nhom11_15DHTH07/` | **Bài tập nhóm (Đề tài N04 — Steel Plates Faults):** báo cáo PDF/Word, mã nguồn, slide, biên bản họp, phân công |
| `HocMay_GD1_Nhom11_15DHTH07/` | **Đồ án Giai đoạn 1 (Đề tài HR-08 — ASE):** báo cáo kiểm chứng Table 1, nhật ký cài đặt, slide, mã nguồn hậu xử lý & Sim2sim, log & ảnh bằng chứng Colab T4 |
| `HocMay_DoAn_Nhom11_15DHTH07/` | **Đồ án cuối khóa (Đề tài DA-04 — Chronic Kidney Disease):** báo cáo PDF/Word, thuật toán tự viết bằng NumPy, kiểm thử `tests/`, thực nghiệm 50 lượt CV + 8 baselines, Web App FastAPI 6 màn hình chạy 100% offline, slide bảo vệ |
| `Video_Bao_Cao/` | 2 video thuyết trình & demo trực tiếp (đủ 3 thành viên):<br>• `Video_1_GiuaKy_GD1_HR08_Nhom11_15DHTH07.mp4` (`8:17`, `26.1 MB`)<br>• `Video_2_CuoiKy_DA04_Nhom11_15DHTH07.mp4` (`14:04`, `62.2 MB`) |

---

## Tái lập nhanh Đồ án cuối khóa (DA-04)

```bash
cd HocMay_DoAn_Nhom11_15DHTH07
pip install -r requirements.txt
python tests/test_thuat_toan.py
python experiments/chay.py --tat-ca
uvicorn app.main:app --host 127.0.0.1 --port 8000
```
