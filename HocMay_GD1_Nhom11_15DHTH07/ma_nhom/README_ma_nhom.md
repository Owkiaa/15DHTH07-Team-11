# Mã của nhóm 11: HR-08 ASE (đồ án giai đoạn 1)

Repo kiểm chứng: github.com/nv-tlabs/ASE, commit `6f9b4f1`. Thư mục này chỉ chứa phần nhóm viết thêm; mã của repo,
checkpoint và Isaac Gym không được đưa vào đây (tải theo hướng dẫn trong báo cáo, Chương 3).

## Nội dung
| Đường dẫn | Nội dung |
|---|---|
| `requirements.txt` | Phiên bản các gói trong môi trường Python 3.8 đã chạy thật (xem ghi chú đầu tệp) |
| `cfg/*_friction_low.yaml`, `cfg/*_friction_high.yaml` | Bản sao tệp cấu hình Heading của repo, chỉ đổi `staticFriction` và `dynamicFriction` thành 0.8 và 1.2 |
| `scripts/tao_cfg_sim2sim.py` | Tạo lại hai tệp cấu hình trên từ tệp gốc của repo |
| `scripts/sao_luu_tu_dong.py` | Sao lưu thư mục `output` sang Google Drive mỗi 5 phút khi huấn luyện |
| `scripts/thong_ke_log.py` | Tính số episode, reward trung bình ± độ lệch chuẩn, số lần ngã và return chuẩn hóa từ log `--test` |
| `results/ket_qua_tong_hop.csv` | Bảng tổng hợp số liệu của mọi lần chạy (seed, số episode, trung bình, độ lệch chuẩn, ngã) |

## Chạy lại (trong thư mục gốc của repo ASE, sau khi cài môi trường)
```
# Đánh giá checkpoint HLC chính chủ (Heading)
python ase/run.py --test --task HumanoidHeading --num_envs 16 \
  --cfg_env ase/data/cfg/humanoid_sword_shield_heading.yaml \
  --cfg_train ase/data/cfg/train/rlg/hrl_humanoid.yaml \
  --motion_file ase/data/motions/reallusion_sword_shield/RL_Avatar_Idle_Ready_Motion.npy \
  --llc_checkpoint ase/data/models/ase_llc_reallusion_sword_shield.pth \
  --checkpoint ase/data/models/ase_hlc_heading_reallusion_sword_shield.pth --headless

# Tự huấn luyện HLC (khoảng 1 giờ 30 phút trên GPU T4)
python ase/run.py --task HumanoidHeading \
  --cfg_env ase/data/cfg/humanoid_sword_shield_heading.yaml \
  --cfg_train ase/data/cfg/train/rlg/hrl_humanoid.yaml \
  --motion_file ase/data/motions/reallusion_sword_shield/RL_Avatar_Idle_Ready_Motion.npy \
  --llc_checkpoint ase/data/models/ase_llc_reallusion_sword_shield.pth --headless

# Sim2sim: tạo cấu hình rồi chạy lệnh --test với --cfg_env trỏ tới tệp *_friction_low.yaml hoặc *_friction_high.yaml
python scripts/tao_cfg_sim2sim.py
```
Lệnh `--test` không tự dừng: ngắt bằng Runtime > Interrupt execution sau khoảng 40 episode, lưu log vào tệp rồi chạy
`python scripts/thong_ke_log.py log.txt --max-steps 60 --max-return 60`.

## Lưu ý
- Các tệp `cfg/*.yaml` là bản phái sinh của tệp trong repo ASE (NVIDIA License). Theo điều 3.1, khi phân phối lại phải kèm
  bản giấy phép đầy đủ: **sao tệp `LICENSE.txt` của repo vào thư mục này trước khi nộp**.
- `thong_ke_log.py` đã được thử trên log lần 3 của checkpoint chính chủ và cho đúng 52,733 ± 7,450 với 1 lần ngã.
- Log chạy thật (3 lần mỗi thí nghiệm) cần được lưu thành tệp `.txt` và nộp kèm trong thư mục `logs/` của hồ sơ.
