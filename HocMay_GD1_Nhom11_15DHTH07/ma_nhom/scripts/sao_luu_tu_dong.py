"""Sao lưu tự động thư mục output của ASE sang Google Drive mỗi 5 phút (chạy trong Colab).

Dán nội dung này vào một ô Colab và chạy TRƯỚC khi bắt đầu huấn luyện.
Cần mount Drive trước: from google.colab import drive; drive.mount('/content/drive')
"""
import os
import threading
import time

NGUON = "/content/ASE/output"
DICH = "/content/drive/MyDrive/ASE_HR08/output_backup"
CHU_KY_GIAY = 300


def sao_luu():
    while True:
        time.sleep(CHU_KY_GIAY)
        os.system("mkdir -p " + DICH)
        os.system("cp -r " + NGUON + "/* " + DICH + "/ 2>/dev/null")


threading.Thread(target=sao_luu, daemon=True).start()
print("Đã bật sao lưu tự động mỗi", CHU_KY_GIAY // 60, "phút:", NGUON, "->", DICH)
