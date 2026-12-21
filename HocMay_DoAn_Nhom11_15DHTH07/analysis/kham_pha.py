"""
Bước B2: Khám phá và trực quan hoá dữ liệu
Đề tài DA-04: Đọc kết quả xét nghiệm để phát hiện bệnh thận mạn.
Lớp: 15DHTH07 - Nhóm 11
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # Backend không cần GUI
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from experiments.cau_hinh import (
    FIGURES_DIR, COT_SO, COT_HANG_MUC, COT_MUC_TIEU
)
from data.nap import nap_va_lam_sach_so_bo

# Cấu hình phong cách biểu đồ khoa học
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI"]
plt.rcParams["axes.unicode_minus"] = False
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def ve_tat_ca_bieu_do(df: pd.DataFrame):
    print(">> Bắt đầu vẽ các biểu đồ khám phá dữ liệu (B2)...")
    cac_dac_trung = [c for c in df.columns if c != COT_MUC_TIEU]

    # -------------------------------------------------------------
    # 1. Bản đồ ô khuyết (Missing value matrix: 400 dòng x 24 cột)
    # -------------------------------------------------------------
    plt.figure(figsize=(14, 8))
    # Ô khuyết = 1 (màu đen), Đầy đủ = 0 (màu trắng ngà)
    ma_tran_khuyet = df[cac_dac_trung].isna().astype(int)
    sns.heatmap(
        ma_tran_khuyet, 
        cmap=["#f8f9fa", "#1a1a24"], 
        cbar=False, 
        yticklabels=50, 
        xticklabels=True
    )
    plt.title("HÌNH 1: BẢN ĐỒ Ô KHUYẾT (400 BỆNH NHÂN × 24 THUỘC TÍNH)\n(Đen: Ô khuyết, Trắng: Dữ liệu đầy đủ - Tổng 1.012 ô khuyết)", fontsize=13, fontweight="bold", pad=12)
    plt.xlabel("24 Thuộc tính xét nghiệm & lâm sàng", fontsize=11, fontweight="bold")
    plt.ylabel("Chỉ số bệnh nhân (0 - 399)", fontsize=11, fontweight="bold")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    hinh1 = FIGURES_DIR / "01_ban_do_o_khuyet.png"
    plt.savefig(hinh1, dpi=300)
    plt.close()
    print(f" [1/7] Đã lưu: {hinh1}")

    # -------------------------------------------------------------
    # 2. Biểu đồ cột số lượng và tỉ lệ ô khuyết theo từng cột
    # -------------------------------------------------------------
    plt.figure(figsize=(14, 6))
    dem_khuyet = df[cac_dac_trung].isna().sum().sort_values(ascending=False)
    ti_le_khuyet = (dem_khuyet / len(df)) * 100

    mau_cot = ["#e63946" if x >= 100 else "#457b9d" for x in dem_khuyet]
    bars = plt.bar(dem_khuyet.index, dem_khuyet.values, color=mau_cot, edgecolor="#1d3557", alpha=0.85)
    
    # Ghi số lượng và tỉ lệ lên đầu cột
    for bar in bars:
        yval = bar.get_height()
        if yval > 0:
            plt.text(bar.get_x() + bar.get_width()/2.0, yval + 2, f"{int(yval)}\n({yval/len(df)*100:.1f}%)", 
                     ha="center", va="bottom", fontsize=8, fontweight="bold")

    plt.title("HÌNH 2: SỐ LƯỢNG VÀ TỈ LỆ Ô KHUYẾT THEO TỪNG THUỘC TÍNH\n(Cột đỏ: Khuyết nghiêm trọng > 100 ô như rbc, rc, wc)", fontsize=13, fontweight="bold", pad=12)
    plt.xlabel("Tên thuộc tính", fontsize=11, fontweight="bold")
    plt.ylabel("Số ô khuyết (trên tổng 400 mẫu)", fontsize=11, fontweight="bold")
    plt.ylim(0, 180)
    plt.xticks(rotation=45, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    hinh2 = FIGURES_DIR / "02_so_o_khuyet_theo_cot.png"
    plt.savefig(hinh2, dpi=300)
    plt.close()
    print(f" [2/7] Đã lưu: {hinh2}")

    # -------------------------------------------------------------
    # 3. Phân bố Hemoglobin và Tỉ trọng nước tiểu (sg) tách theo nhãn
    # -------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Hemoglobin
    sns.kdeplot(data=df[df[COT_MUC_TIEU] == "ckd"]["hemo"].dropna(), label="Mắc bệnh (ckd)", 
                color="#e63946", fill=True, alpha=0.4, ax=axes[0], linewidth=2)
    sns.kdeplot(data=df[df[COT_MUC_TIEU] == "notckd"]["hemo"].dropna(), label="Không bệnh (notckd)", 
                color="#2a9d8f", fill=True, alpha=0.4, ax=axes[0], linewidth=2)
    axes[0].set_title("(a) Phân bố nồng độ Hemoglobin (g/dL)", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Hemoglobin (g/dL) - Ngưỡng phân tách rõ tại 13 g/dL", fontsize=10)
    axes[0].set_ylabel("Mật độ xác suất", fontsize=10)
    axes[0].axvline(13.0, color="#1d3557", linestyle=":", linewidth=2, label="Ngưỡng lâm sàng (13 g/dL)")
    axes[0].legend()
    axes[0].grid(True, linestyle="--", alpha=0.4)

    # Specific Gravity (sg)
    sns.countplot(data=df, x="sg", hue=COT_MUC_TIEU, palette={"ckd": "#e63946", "notckd": "#2a9d8f"}, ax=axes[1])
    axes[1].set_title("(b) Tần suất theo Tỉ trọng nước tiểu (sg)", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("Tỉ trọng nước tiểu (sg)", fontsize=10)
    axes[1].set_ylabel("Số lượng mẫu", fontsize=10)
    axes[1].legend(title="Chẩn đoán")
    axes[1].grid(axis="y", linestyle="--", alpha=0.4)

    plt.suptitle("HÌNH 3: PHÂN BỐ HAI CHỈ SỐ THEN CHỐT: HEMOGLOBIN VÀ TỈ TRỌNG NƯỚC TIỂU (SG)\n(Nhận xét: Hai thuộc tính này gần như tách biệt hoàn toàn hai lớp bệnh nhân)", fontsize=13, fontweight="bold")
    plt.tight_layout()
    hinh3 = FIGURES_DIR / "03_phan_bo_hemo_sg_theo_nhan.png"
    plt.savefig(hinh3, dpi=300)
    plt.close()
    print(f" [3/7] Đã lưu: {hinh3}")

    # -------------------------------------------------------------
    # 4. Bản đồ nhiệt tương quan 11 cột số
    # -------------------------------------------------------------
    plt.figure(figsize=(10, 8))
    corr_num = df[COT_SO].corr()
    mask = np.triu(np.ones_like(corr_num, dtype=bool))
    sns.heatmap(corr_num, mask=mask, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1,
                linewidths=0.5, cbar_kws={"label": "Hệ số tương quan Pearson"})
    r_hemo_pcv = corr_num.loc["hemo", "pcv"]
    r_bu_sc = corr_num.loc["bu", "sc"]
    plt.title(f"HÌNH 4: MA TRẬN TƯƠNG QUAN 11 THUỘC TÍNH ĐO LƯỜNG SỐ\n(Nhận xét: hemo và pcv tương quan mạnh r = {r_hemo_pcv:.2f}; bu và sc tương quan r = {r_bu_sc:.2f})", fontsize=12, fontweight="bold", pad=12)
    plt.xticks(rotation=45, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    hinh4 = FIGURES_DIR / "04_tuong_quan_11_cot_so.png"
    plt.savefig(hinh4, dpi=300)
    plt.close()
    print(f" [4/7] Đã lưu: {hinh4}")

    # -------------------------------------------------------------
    # 5. Tỉ lệ mắc bệnh theo các thuộc tính hạng mục
    # -------------------------------------------------------------
    cac_bien_hm = ["htn", "dm", "appet", "pe", "ane", "rbc"]
    fig, axes = plt.subplots(2, 3, figsize=(15, 9))
    axes = axes.flatten()

    for idx, col in enumerate(cac_bien_hm):
        bang_ti_le = df.groupby(col)[COT_MUC_TIEU].value_counts(normalize=True).unstack().fillna(0) * 100
        bang_ti_le.plot(kind="bar", stacked=True, color=["#e63946", "#2a9d8f"], ax=axes[idx], edgecolor="#333", alpha=0.9)
        axes[idx].set_title(f"Tỉ lệ ckd theo {col.upper()}", fontsize=11, fontweight="bold")
        axes[idx].set_xlabel("")
        axes[idx].set_ylabel("Tỉ lệ phần trăm (%)")
        axes[idx].set_xticklabels(axes[idx].get_xticklabels(), rotation=0)
        axes[idx].legend(["Mắc bệnh (ckd)", "Không bệnh"], loc="lower right", fontsize=8)
        axes[idx].grid(axis="y", linestyle="--", alpha=0.4)

    plt.suptitle("HÌNH 5: TỈ LỆ MẮC BỆNH THẬN MẠN THEO CÁC YẾU TỐ HẠNG MỤC\n(Nhận xét: Bệnh nhân có tăng huyết áp htn, đái tháo đường dm, chán ăn appet có tỉ lệ ckd > 85%)", fontsize=13, fontweight="bold")
    plt.tight_layout()
    hinh5 = FIGURES_DIR / "05_ti_le_benh_theo_hang_muc.png"
    plt.savefig(hinh5, dpi=300)
    plt.close()
    print(f" [5/7] Đã lưu: {hinh5}")

    # -------------------------------------------------------------
    # 6. Biểu đồ phân tán: Hemoglobin vs Serum Creatinine (hemo vs sc)
    # -------------------------------------------------------------
    plt.figure(figsize=(10, 6))
    sns.scatterplot(
        data=df, 
        x="hemo", 
        y="sc", 
        hue=COT_MUC_TIEU, 
        style=COT_MUC_TIEU, 
        palette={"ckd": "#e63946", "notckd": "#2a9d8f"},
        s=80, 
        alpha=0.85,
        edgecolor="#1d3557"
    )
    plt.yscale("log")
    plt.title("HÌNH 6: TƯƠNG QUAN GIỮA HEMOGLOBIN (HEMO) VÀ CREATININE HUYẾT THANH (SC - LOG SCALE)\n(Nhận xét: Bệnh nhân suy thận tập trung ở vùng Hemo thấp < 12 và SC cao > 1.5)", fontsize=12, fontweight="bold", pad=12)
    plt.xlabel("Hemoglobin (gms/dL)", fontsize=11, fontweight="bold")
    plt.ylabel("Serum Creatinine (mgs/dL) - Thang đo Log", fontsize=11, fontweight="bold")
    plt.axvline(13.0, color="#666", linestyle=":", alpha=0.7, label="Ngưỡng thiếu máu Hemo = 13")
    plt.axhline(1.2, color="#666", linestyle="--", alpha=0.7, label="Ngưỡng cảnh báo Creatinine = 1.2")
    plt.legend(title="Chẩn đoán")
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.tight_layout()
    hinh6 = FIGURES_DIR / "06_phan_tan_hemo_vs_sc.png"
    plt.savefig(hinh6, dpi=300)
    plt.close()
    print(f" [6/7] Đã lưu: {hinh6}")

    # -------------------------------------------------------------
    # 7. Phân bố số ô khuyết trên từng bệnh nhân
    # -------------------------------------------------------------
    plt.figure(figsize=(10, 5))
    so_khuyet_moi_dong = df[cac_dac_trung].isna().sum(axis=1)
    
    sns.histplot(data=df, x=so_khuyet_moi_dong, hue=COT_MUC_TIEU, 
                 palette={"ckd": "#e63946", "notckd": "#2a9d8f"}, 
                 multiple="stack", discrete=True, edgecolor="#333", alpha=0.85)
    
    plt.axvline(4.5, color="#1d3557", linestyle="--", linewidth=2, label="Ngưỡng >= 5 ô khuyết (nhiều ô khuyết)")
    plt.title("HÌNH 7: PHÂN BỐ SỐ Ô KHUYẾT TRÊN MỖI BỆNH NHÂN\n(Nhận xét: Nhóm khuyết >= 5 ô chiếm tỉ lệ lớn ở bệnh nhân ckd do xét nghiệm thiếu sót khi bệnh trở nặng)", fontsize=12, fontweight="bold", pad=12)
    plt.xlabel("Số ô khuyết trên một bệnh nhân (0 - 24)", fontsize=11, fontweight="bold")
    plt.ylabel("Số lượng bệnh nhân", fontsize=11, fontweight="bold")
    plt.legend(title="Chẩn đoán")
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    hinh7 = FIGURES_DIR / "07_phan_bo_so_o_khuyet_moi_benh_nhan.png"
    plt.savefig(hinh7, dpi=300)
    plt.close()
    print(f" [7/7] Đã lưu: {hinh7}")

    print(">> Đã vẽ và lưu thành công toàn bộ 7 biểu đồ khoa học vào results/hinh/!")


if __name__ == "__main__":
    df = nap_va_lam_sach_so_bo()
    ve_tat_ca_bieu_do(df)
