"""
Script chạy toàn bộ quy trình thực nghiệm BÀI TẬP NHÓM - NHÓM 11 (15DHTH07)
Đề tài N04: Phân loại 7 loại khuyết tật trên tấm thép (steel-plates-fault)
Thành viên:
- Nguyễn Công Khoa (Trưởng nhóm - 2001240204)
- Nguyễn Minh Tâm (2001240423)
- Tạ Nguyễn Nhật Tiến (2033211322)
"""

import os
import sys
import subprocess
import time

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')

def run_step(step_name, script_path):
    print("=" * 80)
    print(f"BẮT ĐẦU CHẠY: {step_name} ({script_path})")
    print("=" * 80)
    start_t = time.time()
    result = subprocess.run([sys.executable, script_path], cwd=os.path.dirname(os.path.abspath(__file__)))
    elapsed = time.time() - start_t
    if result.returncode != 0:
        print(f"LỖI: {step_name} thất bại với mã lỗi {result.returncode}!")
        sys.exit(result.returncode)
    print(f"--> HOÀN THÀNH: {step_name} trong {elapsed:.2f} giây.\n")

if __name__ == "__main__":
    print("\n" + "#" * 80)
    print("HỌC PHẦN HỌC MÁY - BÀI TẬP NHÓM LỚP 15DHTH07")
    print("NHÓM 11: ĐỀ TÀI N04 - STEEL-PLATES-FAULT")
    print("#" * 80 + "\n")
    
    run_step("PHẦN A: Thu thập dữ liệu, kiểm kê và trực quan hóa (6 biểu đồ)", "phan_A_kham_pha.py")
    run_step("PHẦN B: Tiền xử lý, mô hình hóa phân lớp, gom cụm và câu hỏi nghiên cứu", "phan_B_mo_hinh.py")
    
    print("#" * 80)
    print("TẤT CẢ CÁC BƯỚC ĐÃ CHẠY THÀNH CÔNG!")
    print("- Toàn bộ số liệu và báo cáo CSV đã lưu tại thư mục: ket_qua/")
    print("- Toàn bộ 12 hình ảnh độ phân giải cao đã lưu tại thư mục: hinh_anh/")
    print("#" * 80 + "\n")
