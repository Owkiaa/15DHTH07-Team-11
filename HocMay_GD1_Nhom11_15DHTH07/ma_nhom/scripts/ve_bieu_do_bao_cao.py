"""
Script tái lập Hình 1 (Return chuẩn hóa) và Hình 3 (Sim2sim đổi ma sát ±20%)
trong báo cáo Giai đoạn 1 (Đề tài HR-08: ASE) từ tệp ma_nhom/results/ket_qua_tong_hop.csv.
Nhóm 11 - Lớp 15DHTH07.
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import pandas as pd
import matplotlib.pyplot as plt

SCRIPT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = SCRIPT_DIR.parent / "results"
CSV_PATH = RESULTS_DIR / "ket_qua_tong_hop.csv"


def main():
    df = pd.read_csv(CSV_PATH)
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans", "sans-serif"]
    plt.rcParams["axes.unicode_minus"] = False

    # Hình 1: Return chuẩn hóa (Bài báo vs HLC chính chủ vs HLC tự huấn luyện)
    row_cc = df[(df["thi_nghiem"] == "HLC chinh chu") & (df["lan"] == "tong 3 lan")].iloc[0]
    row_th = df[(df["thi_nghiem"] == "HLC tu huan luyen") & (df["lan"] == "tong 3 lan")].iloc[0]

    labels_1 = ["Bài báo\n(Table 1, ASE)", "HLC chính chủ\n(nhóm đo)", "HLC tự huấn luyện\n(1,5 giờ)"]
    vals_1 = [0.900, float(row_cc["return_chuan_hoa"]), float(row_th["return_chuan_hoa"])]
    errs_1 = [0.010, float(row_cc["do_lech_chuan"]) / 60.0, float(row_th["do_lech_chuan"]) / 60.0]
    colors_1 = ["#7a869a", "#1e3a8a", "#e06236"]

    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    bars = ax.bar(labels_1, vals_1, yerr=errs_1, capsize=6, color=colors_1, width=0.52)
    ax.set_ylim(0.80, 0.93)
    ax.set_ylabel("Return chuẩn hóa (0–1)\n(trục bắt đầu từ 0,80)")
    ax.set_title("Nhiệm vụ Steering/Heading: bài báo và nhóm đo", fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar, v, e in zip(bars, vals_1, errs_1):
        ax.text(bar.get_x() + bar.get_width() / 2, v + e + 0.004, f"{v:.3f}".replace(".", ","),
                ha="center", va="bottom", fontweight="bold", fontsize=10)
    plt.tight_layout()
    out1 = RESULTS_DIR / "Hinh_1_return_chuan_hoa.png"
    plt.savefig(out1, dpi=220)
    plt.close()

    # Hình 3: Sim2sim đổi ma sát mặt sàn ±20%
    row_low = df[df["thi_nghiem"] == "Sim2sim ma sat 0.8"].iloc[0]
    row_high = df[df["thi_nghiem"] == "Sim2sim ma sat 1.2"].iloc[0]

    labels_3 = ["Ma sát 0,8\n(giảm 20%)", "Ma sát 1,0\n(gốc)", "Ma sát 1,2\n(tăng 20%)"]
    vals_3 = [float(row_low["reward_tb"]), float(row_th["reward_tb"]), float(row_high["reward_tb"])]
    falls_3 = [
        f"ngã {int(row_low['so_nga'])}/{int(row_low['so_episode'])}",
        f"ngã {int(row_th['so_nga'])}/{int(row_th['so_episode'])}",
        f"ngã {int(row_high['so_nga'])}/{int(row_high['so_episode'])}",
    ]
    colors_3 = ["#169882", "#7a869a", "#17b2c7"]

    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    bars = ax.bar(labels_3, vals_3, color=colors_3, width=0.52)
    ax.set_ylim(49.0, 52.0)
    ax.set_ylabel("Reward trung bình mỗi episode\n(trục bắt đầu từ 49)")
    ax.set_title("Sim2sim: đổi ma sát mặt sàn ±20% (checkpoint tự huấn luyện)", fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar, v, ftxt in zip(bars, vals_3, falls_3):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.08,
                f"{v:.2f}".replace(".", ",") + f"\n{ftxt}",
                ha="center", va="bottom", fontweight="bold", fontsize=9.5)
    plt.tight_layout()
    out3 = RESULTS_DIR / "Hinh_3_sim2sim_ma_sat.png"
    plt.savefig(out3, dpi=220)
    plt.close()
    print(f"Đã tái lập xong 2 biểu đồ báo cáo: {out1.name} và {out3.name}")


if __name__ == "__main__":
    main()
