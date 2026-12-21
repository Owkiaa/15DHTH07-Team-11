"""Tạo hai tệp cấu hình Sim2sim từ tệp cấu hình Heading gốc của repo ASE.

Chạy từ thư mục gốc của repo ASE (ví dụ /content/ASE):
    python tao_cfg_sim2sim.py
Chỉ thay hệ số ma sát mặt sàn (staticFriction, dynamicFriction) từ 1.0 sang 0.8 và 1.2.
"""
GOC = "ase/data/cfg/humanoid_sword_shield_heading.yaml"
noi_dung = open(GOC, encoding="utf-8").read()
assert "staticFriction: 1.0" in noi_dung and "dynamicFriction: 1.0" in noi_dung, "Tệp gốc khác dự kiến"

for nhan, ma_sat in [("friction_low", "0.8"), ("friction_high", "1.2")]:
    moi = noi_dung.replace("staticFriction: 1.0", "staticFriction: " + ma_sat)
    moi = moi.replace("dynamicFriction: 1.0", "dynamicFriction: " + ma_sat)
    ra = GOC.replace(".yaml", "_" + nhan + ".yaml")
    open(ra, "w", encoding="utf-8").write(moi)
    print("Đã tạo", ra, "(ma sát", ma_sat + ")")
