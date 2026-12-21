# ĐỒ ÁN GIAI ĐOẠN 1 — ĐỀ TÀI HR-08: ASE (SIGGRAPH 2022)

**Đề tài:** Nghiên cứu và kiểm chứng kho mã nguồn mở **ASE** (*Adversarial Skill Embeddings for Physically Simulated Characters*, Peng et al., SIGGRAPH 2022, arXiv:2205.01906)

- **Lớp:** 15DHTH07 (Mã LHP: `010110103612`) — **Nhóm 11**
- **Giảng viên hướng dẫn:** TS. Nguyễn Tuấn Anh
- **Thành viên:** Nguyễn Công Khoa (`2001240204`, Nhóm trưởng), Nguyễn Minh Tâm (`2001240423`), Tạ Nguyễn Nhật Tiến (`2033211322`)
- **Kho kiểm chứng:** `https://github.com/nv-tlabs/ASE` — mã commit **`6f9b4f1`**
- **Giấy phép kho gốc:** NVIDIA License (đính kèm nguyên văn tại [`ma_nhom/LICENSE.txt`](ma_nhom/LICENSE.txt) theo Điều 3.1; gói nộp chỉ chứa mã nhóm viết thêm, không phân phối lại mã nguồn repo gốc và không kèm checkpoint nặng).

---

## 1. Cấu trúc Gói Nộp

```text
HocMay_GD1_Nhom11_15DHTH07/
├── README.md                                          # Hướng dẫn tái lập toàn bộ bảng & hình
├── baocao.pdf                                         # Báo cáo Giai đoạn 1 chính thức (chuẩn HUIT)
├── BaoCao_GD1_HR08_ASE.docx                           # Bản nguồn Word của báo cáo
├── Báo Cáo Đồ Án GĐ1 - HR08 ASE - Nhóm 11.pptx        # Slide thuyết trình (12 trang)
├── Nhat_ky_ASE_HR08_v4.pdf                            # Nhật ký cài đặt & thực hiện chi tiết theo ngày
├── ASE_HR08.ipynb                                     # Sổ tay Google Colab đã chạy thực tế
├── Anh/                                               # 8 ảnh bằng chứng thực nghiệm & đồ thị (Mục 5 Nhật ký)
│   ├── Screenshot 2026-10-11 214546.png               # Log đánh giá checkpoint HLC chính chủ trên Colab
│   ├── Screenshot 2026-10-12 093555.png               # Ảnh nvidia-smi trên Windows (RTX 3050 4 GB VRAM)
│   ├── Screenshot 2026-10-12 094116.png               # Ảnh ls ase/data/models/ (4 file HLC + 1 LLC)
│   ├── Screenshot 2026-10-12 094340.png               # Ảnh Google Drive thể hiện Humanoid.pth (18,5 MB)
│   ├── Screenshot 2026-10-12 094616.png               # Log FPS quá trình tự huấn luyện HLC Heading
│   ├── Screenshot 2026-10-12 095841.png               # Đồ thị TensorBoard rewards0/frame (Hình 2)
│   ├── Screenshot 2026-10-13 132814.png               # Hình 1: Return chuẩn hóa bài báo vs nhóm đo
│   └── Screenshot 2026-10-13 133012.png               # Hình 3: Kết quả Sim2sim đổi ma sát mặt sàn ±20%
└── ma_nhom/
    ├── LICENSE.txt                                    # Giấy phép NVIDIA License kèm theo bản phái sinh YAML
    ├── README_ma_nhom.md                              # Ghi chú chi tiết phần mã nhóm
    ├── requirements.txt                               # Phiên bản gói trong môi trường Python 3.8
    ├── cfg/                                           # 2 tệp cấu hình Sim2sim (ma sát 0.8 & 1.2)
    ├── logs/                                          # Log thô các lần chạy, git rev-parse, ls models & LICENSE
    ├── results/                                       # Bảng tổng hợp số liệu (ket_qua_tong_hop.csv) & hình tái lập
    └── scripts/
        ├── tao_cfg_sim2sim.py                         # Tạo lại 2 tệp YAML Sim2sim
        ├── sao_luu_tu_dong.py                         # Luồng sao lưu tự động output sang Google Drive mỗi 5 phút
        ├── thong_ke_log.py                            # Tính số episode, reward TB ± std, số ngã & return chuẩn hóa
        └── ve_bieu_do_bao_cao.py                      # Tái lập Hình 1 và Hình 3 từ ket_qua_tong_hop.csv
```

---

## 2. Lệnh Tái lập Thí nghiệm trên Google Colab / Ubuntu (Isaac Gym Preview 4)

Thực hiện trong thư mục gốc của repo `ASE` (commit `6f9b4f1`, môi trường Python 3.8 + PyTorch 1.8.1 + `protobuf==3.20.3`):

```bash
# 1. Đánh giá checkpoint HLC chính chủ (Bảng 3 & Bảng 4)
python ase/run.py --test --task HumanoidHeading --num_envs 16 \
  --cfg_env ase/data/cfg/humanoid_sword_shield_heading.yaml \
  --cfg_train ase/data/cfg/train/rlg/hrl_humanoid.yaml \
  --motion_file ase/data/motions/reallusion_sword_shield/RL_Avatar_Idle_Ready_Motion.npy \
  --llc_checkpoint ase/data/models/ase_llc_reallusion_sword_shield.pth \
  --checkpoint ase/data/models/ase_hlc_heading_reallusion_sword_shield.pth --headless

# 2. Tự huấn luyện HLC cho nhiệm vụ HumanoidHeading (~1 giờ 30 phút trên GPU T4 — Chương 5)
python ase/run.py --task HumanoidHeading \
  --cfg_env ase/data/cfg/humanoid_sword_shield_heading.yaml \
  --cfg_train ase/data/cfg/train/rlg/hrl_humanoid.yaml \
  --motion_file ase/data/motions/reallusion_sword_shield/RL_Avatar_Idle_Ready_Motion.npy \
  --llc_checkpoint ase/data/models/ase_llc_reallusion_sword_shield.pth --headless

# 3. Sinh 2 tệp cấu hình Sim2sim (staticFriction & dynamicFriction = 0.8 và 1.2 — Chương 6)
python ma_nhom/scripts/tao_cfg_sim2sim.py
```

---

## 3. Lệnh Tái lập Bảng số liệu và Biểu đồ (Chạy trực tiếp không cần GPU)

Từ thư mục gốc `HocMay_GD1_Nhom11_15DHTH07/`:

```bash
# Kiểm tra lại thống kê từ tệp log gốc (tái lập Bảng 3, Bảng 5, Bảng 7)
python ma_nhom/scripts/thong_ke_log.py ma_nhom/logs/cell_29.txt --max-steps 60 --max-return 60
python ma_nhom/scripts/thong_ke_log.py ma_nhom/logs/cell_30.txt --max-steps 60 --max-return 60
python ma_nhom/scripts/thong_ke_log.py ma_nhom/logs/cell_31.txt --max-steps 60 --max-return 60

# Vẽ lại Hình 1 (Return chuẩn hóa) và Hình 3 (Sim2sim ma sát ±20%) từ ket_qua_tong_hop.csv
python ma_nhom/scripts/ve_bieu_do_bao_cao.py
```

---

## 4. Tóm tắt Kết quả Kiểm chứng Tuyên bố

| Nguồn / Điều kiện | Cỡ mẫu | Reward TB ± std | Return chuẩn hóa (`÷ 60`) | Tỉ lệ ngã |
| :--- | :---: | :---: | :---: | :---: |
| **Bài báo gốc (Table 1, Steering — ASE)** | 3 mô hình × 4.096 ep | — | **`0,90 ± 0,01`** | — |
| **HLC chính chủ (nhóm đo, Heading)** | 1 checkpoint × 124 ep (3 lần) | `53,47 ± 0,64` | **`0,891 ± 0,011`** | `1/124 (0,8%)` |
| **HLC tự huấn luyện (1,5 giờ GPU T4)** | 1 checkpoint × 136 ep (3 lần) | `50,29 ± 0,29` | **`0,838`** | `4/136 (2,9%)` |
| **Sim2sim ma sát 0,8 (−20%)** | 38 ep | `50,925 ± 0,791` | `0,849` | `0/38 (0%)` |
| **Sim2sim ma sát 1,2 (+20%)** | 43 ep | `50,815 ± 0,924` | `0,847` | `0/43 (0%)` |

> **Kết luận:** Tuyên bố `0,90 ± 0,01` của bài báo **tái lập được ở mức xấp xỉ** (`0,891 ± 0,011`, chênh `−0,009`). Lưu ý buổi bảo vệ cần kèm màn hình mô phỏng chạy thật hoặc video quay màn hình từ máy/Colab của nhóm theo hướng dẫn `08b`.
