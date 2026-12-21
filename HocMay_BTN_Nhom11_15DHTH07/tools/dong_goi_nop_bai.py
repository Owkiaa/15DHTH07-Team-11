"""
Script đóng gói toàn bộ sản phẩm nộp Bài tập nhóm - Nhóm 11 (15DHTH07)
Tên gói nộp quy chuẩn: HocMay_BTN_Nhom11_15DHTH07.zip
"""

import os
import sys
import zipfile

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')

# Xác định đường dẫn gốc của project (thư mục cha của tools/) và xuất file ZIP ra thư mục cha d:\Học Máy\
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARENT_ROOT = os.path.dirname(PROJECT_ROOT)
TOP_FOLDER = os.path.basename(PROJECT_ROOT)

zip_path = os.path.join(PARENT_ROOT, f"{TOP_FOLDER}.zip")

files_to_add = [
    "baocao.pdf",
    "BaoCao_BTN_N04_Nhom11.docx",
    "bien_ban_hop.pdf",
    "phan_cong.xlsx",
    "Slide_ThuyetTrinh_BTN_N04_Nhom11.pptx",
    "README.md"
]

# Lưu ý: Theo mục 10 & 13, phieu_danh_gia_cheo nộp riêng từng cá nhân, không nén vào gói nhóm.
folders_to_add = [
    "ma_nguon"
]

print(f"Đang tiến hành đóng gói: {zip_path}...")

with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
    # Thêm các file đơn lẻ ở gốc (bọc trong thư mục HocMay_BTN_Nhom11_15DHTH07/ cho đồng bộ)
    for f in files_to_add:
        full_f = os.path.join(PROJECT_ROOT, f)
        if os.path.exists(full_f):
            arc = f"{TOP_FOLDER}/{f}"
            zf.write(full_f, arcname=arc)
            print(f" [+] Đã thêm: {arc}")
        else:
            print(f" [!] CẢNH BÁO: Không tìm thấy file {f}!")

    # Thêm các thư mục
    for folder in folders_to_add:
        full_dir = os.path.join(PROJECT_ROOT, folder)
        if os.path.exists(full_dir):
            for root, dirs, files in os.walk(full_dir):
                dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__"]
                for file in files:
                    if file.endswith((".pyc", ".tmp")):
                        continue
                    full_path = os.path.join(root, file)
                    rel = os.path.relpath(full_path, start=PROJECT_ROOT).replace("\\", "/")
                    arcname = f"{TOP_FOLDER}/{rel}"
                    zf.write(full_path, arcname=arcname)
                    print(f" [+] Đã thêm: {arcname}")

print(f"\nĐÓNG GÓI HOÀN TẤT THÀNH CÔNG: {os.path.basename(zip_path)}")
size_mb = os.path.getsize(zip_path) / (1024 * 1024)
print(f"Dung lượng file zip: {size_mb:.2f} MB")
