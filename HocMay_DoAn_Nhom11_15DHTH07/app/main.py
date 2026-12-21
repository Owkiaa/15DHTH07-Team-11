"""
Ứng dụng Web FastAPI Minh họa Đồ án Học Máy DA-04
Đề tài: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn.
Học phần: Học máy - Lớp: 15DHTH07 - Nhóm 11
Nhóm trưởng: Nguyễn Công Khoa (2001240204)
Thành viên: Nguyễn Minh Tâm (2001240423), Tạ Nguyễn Nhật Tiến (2033211322)
"""

import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from app.api.du_lieu import router as router_du_lieu
from app.api.du_doan import router as router_du_doan
from app.api.huan_luyen import router as router_huan_luyen
from app.api.giam_chieu import router as router_giam_chieu
from app.api.ket_qua import router as router_ket_qua
from app.api.dac_thu import router as router_dac_thu

app = FastAPI(
    title="Hệ thống Chẩn đoán Bệnh Thận Mạn & Giảm Chiều PCA (DA-04)",
    description="Ứng dụng minh họa 6 màn hình nghiên cứu khoa học - Học phần Học máy, Lớp 15DHTH07 - Nhóm 11",
    version="1.0.0"
)

# Gắn các router API
app.include_router(router_du_lieu)
app.include_router(router_du_doan)
app.include_router(router_huan_luyen)
app.include_router(router_giam_chieu)
app.include_router(router_ket_qua)
app.include_router(router_dac_thu)

# Phục vụ tệp tĩnh
static_dir = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/")
def trang_chu():
    """Phục vụ giao diện người dùng đơn trang SPA."""
    return FileResponse(static_dir / "index.html")


@app.get("/api/health")
def kiem_tra_suc_khoe():
    return {
        "status": "healthy",
        "de_tai": "DA-04",
        "lop": "15DHTH07",
        "nhom": "Nhóm 11",
        "truong": "Trường Đại học Công Thương TP.HCM"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
