"""
Đóng gói toàn bộ Đồ án cuối khóa DA-04 thành tệp ZIP sạch theo đúng chuẩn 13. Danh mục nộp cuối kỳ.
Tạo: d:/Học Máy/HocMay_DoAn_Nhom11_15DHTH07.zip
"""

import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_ZIP = ROOT_DIR.parent / "HocMay_DoAn_Nhom11_15DHTH07.zip"

INCLUDE_FILES = [
    "README.md",
    "requirements.txt",
    "baocao.pdf",
    "BaoCao_DoAn_DA04_Nhom11.docx",
]

INCLUDE_DIRS = [
    "analysis",
    "app",
    "data",
    "docs",
    "experiments",
    "models",
    "results",
    "tests",
    "tools",
]

EXCLUDE_PARTS = {"__pycache__", ".pytest_cache", ".git", "venv", ".venv", ".ipynb_checkpoints"}
EXCLUDE_EXT = {".pyc", ".pyo", ".tmp"}


def should_include(path: Path) -> bool:
    for part in path.parts:
        if part in EXCLUDE_PARTS:
            return False
    if path.suffix.lower() in EXCLUDE_EXT:
        return False
    return True


def dong_goi():
    if OUT_ZIP.exists():
        OUT_ZIP.unlink()

    added = 0
    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in INCLUDE_FILES:
            p = ROOT_DIR / rel
            if p.exists():
                zf.write(p, arcname=f"HocMay_DoAn_Nhom11_15DHTH07/{rel}")
                added += 1

        for dname in INCLUDE_DIRS:
            dpath = ROOT_DIR / dname
            if not dpath.exists():
                continue
            for fp in sorted(dpath.rglob("*")):
                if fp.is_file() and should_include(fp):
                    rel_arc = fp.relative_to(ROOT_DIR).as_posix()
                    zf.write(fp, arcname=f"HocMay_DoAn_Nhom11_15DHTH07/{rel_arc}")
                    added += 1

    size_mb = OUT_ZIP.stat().st_size / (1024 * 1024)
    print(f"Đã đóng gói thành công: {OUT_ZIP}")
    print(f"Tổng số tệp trong ZIP: {added} | Dung lượng: {size_mb:.2f} MB")


if __name__ == "__main__":
    dong_goi()
