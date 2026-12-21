"""BTCN Học máy, lớp 15DHTH07, HK1 2026-2027
Sinh viên: Nguyễn Minh Tâm, MSSV 2001240423, bộ dữ liệu D48 (Horse Colic)
Hồi quy: cột pulse. Phân lớp: cột nhan. random_state = 0423.

Cách chạy: đặt BTCN_2001240423.csv cùng thư mục với file này, rồi chạy
    pip install -r requirements.txt
    python 2001240423.py
Kết quả: bảng .csv trong ketqua/, hình .png trong hinh/.
"""
import os
import re
import warnings

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Lasso, LinearRegression, LogisticRegression, Ridge
from sklearn.metrics import (ConfusionMatrixDisplay, confusion_matrix,
                             f1_score, accuracy_score, mean_absolute_error,
                             mean_squared_error, precision_recall_fscore_support,
                             r2_score)
from sklearn.model_selection import (KFold, StratifiedKFold, cross_validate,
                                      train_test_split, validation_curve)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# ----------------------------------------------------------------- Hạt giống
SEED = 423  # bốn chữ số cuối MSSV 2001240423
np.random.seed(SEED)
warnings.filterwarnings("ignore")

BASE = os.path.dirname(os.path.abspath(__file__))
MSSV, Y_REG, Y_CLS = "2001240423", "pulse", "nhan"
OUT, FIG = os.path.join(BASE, "ketqua"), os.path.join(BASE, "hinh")
os.makedirs(OUT, exist_ok=True)
os.makedirs(FIG, exist_ok=True)

XANH, CAM, XAM = "#2F6DB5", "#D9780F", "#6B7280"
plt.rcParams.update({"font.size": 11, "axes.titlesize": 10.5, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True,
                     "grid.alpha": 0.25, "figure.dpi": 100})


def luu(fig, ten):
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, ten), dpi=140)
    plt.close(fig)


# =========================================================== A. DỮ LIỆU GỐC
raw = pd.read_csv(os.path.join(BASE, f"BTCN_{MSSV}.csv"))
print("A. Kích thước file gốc:", raw.shape)

# A1. Bảng kiểm kê (tính trên dữ liệu GỐC, chưa xử lý gì)
kk = pd.DataFrame({
    "kieu": raw.dtypes.astype(str),
    "so_khuyet": raw.isna().sum(),
    "ti_le_khuyet_%": (raw.isna().mean() * 100).round(2),
    "so_gia_tri_khac_nhau": raw.nunique(),
})
kk = kk.join(raw.agg(["min", "max", "mean", "median", "std"]).T)
kk.to_csv(os.path.join(OUT, "A1_bang_kiem_ke.csv"), encoding="utf-8-sig")
n_trung = int(raw.duplicated().sum())
print("   Số bản ghi trùng lặp hoàn toàn (bản sao thừa):", n_trung)

# A2. Ngoại lai bằng hai cách: 1,5×IQR và |z| > 3
DO_LIEN_TUC = ["rectal_temperature", "pulse", "respiratory_rate",
               "packed_cell_volume", "total_protein",
               "abdomcentesis_total_protein", "nasogastric_reflux_PH"]
MA_DINH_DANH = ["site_of_lesion", "type_of_lesion", "subtype_of_lesion"]
rows = []
for c in raw.columns:
    if c in MA_DINH_DANH or raw[c].nunique() <= 2:
        continue
    s = raw[c].dropna()
    q1, q3 = s.quantile([0.25, 0.75])
    iqr = q3 - q1
    co_iqr = (s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)
    co_z = ((s - s.mean()) / s.std()).abs() > 3
    rows.append((c, "liên tục" if c in DO_LIEN_TUC else "thang thứ bậc",
                 int(co_iqr.sum()), int(co_z.sum()), int((co_iqr & co_z).sum())))
ngoai_lai = pd.DataFrame(rows, columns=["cot", "loai", "IQR", "z>3", "ca_hai"])
ngoai_lai.to_csv(os.path.join(OUT, "A2_ngoai_lai.csv"), index=False, encoding="utf-8-sig")
print(ngoai_lai.to_string(index=False))

# A3. Quyết định xử lý (mỗi quy tắc có lý do, xem báo cáo mục A.3)
df = raw.copy()
nhat_ky = []

# (1) Ô có độ chính xác bất thường: dữ liệu đo chỉ có 1 chữ số thập phân
for c in df.select_dtypes("float").columns:
    s = df[c]
    lech = s.notna() & ((s * 10 - (s * 10).round()).abs() > 1e-6)
    if lech.any():
        nhat_ky.append(f"{c}: {int(lech.sum())} ô có >1 chữ số thập phân "
                       f"({', '.join(f'{v:.4f}' for v in s[lech])}) -> NaN")
        df.loc[lech, c] = np.nan
# (2) packed_cell_volume < 15 là bất khả thi về sinh lý, nghi hoán vị với total_protein
hv = df["packed_cell_volume"] < 15
nhat_ky.append(f"packed_cell_volume < 15: {int(hv.sum())} dòng -> đặt cả "
               "packed_cell_volume và total_protein của dòng đó về NaN")
df.loc[hv, ["packed_cell_volume", "total_protein"]] = np.nan
# (3) total_protein trộn hai thang đo (g/dL và g/L): giá trị > 20 chia 10
tp_lon = df["total_protein"] > 20
nhat_ky.append(f"total_protein > 20: {int(tp_lon.sum())} ô nhập theo thang g/L -> chia 10")
df.loc[tp_lon, "total_protein"] = df.loc[tp_lon, "total_protein"] / 10
# (4) bản sao thừa
n0 = len(df)
df = df.drop_duplicates().reset_index(drop=True)
nhat_ky.append(f"Bỏ {n0 - len(df)} bản sao thừa: {n0} -> {len(df)} dòng")
# (5) cột hằng và cột khuyết > 50 %
ti_le_khuyet = df.isna().mean()
bo_cot = [c for c in df.columns if df[c].nunique(dropna=True) <= 1
          or (ti_le_khuyet[c] > 0.5 and c not in (Y_REG, Y_CLS))]
nhat_ky.append("Bỏ cột: " + ", ".join(f"{c} ({ti_le_khuyet[c]*100:.1f}% khuyết)"
                                      for c in bo_cot))
df = df.drop(columns=bo_cot)
nhat_ky.append(f"Ngoại lai sinh lý thật (nhiệt độ, mạch, nhịp thở): giữ nguyên")
nhat_ky.append(f"Còn lại: {df.shape[0]} dòng x {df.shape[1]} cột")
pd.Series(nhat_ky).to_csv(os.path.join(OUT, "A3_nhat_ky_xu_ly.csv"), index=False,
                          header=["quyet_dinh"], encoding="utf-8-sig")
print("\n".join("   " + x for x in nhat_ky))

# A4. Tương quan (trên dữ liệu đã làm sạch, bỏ các mã định danh)
so_cot = [c for c in df.columns if c not in MA_DINH_DANH]
corr = df[so_cot].corr()
cap = []
for i, a in enumerate(so_cot):
    for b in so_cot[i + 1:]:
        n = int(df[[a, b]].dropna().shape[0])
        cap.append((a, b, corr.loc[a, b], n))
cap = (pd.DataFrame(cap, columns=["cot_1", "cot_2", "r", "so_mau_chung"])
       .assign(abs_r=lambda d: d.r.abs()).sort_values("abs_r", ascending=False))
cap.drop(columns="abs_r").head(12).to_csv(os.path.join(OUT, "A4_cap_tuong_quan.csv"),
                                          index=False, encoding="utf-8-sig")
tq_pulse = (corr[Y_REG].drop(Y_REG).sort_values(key=abs, ascending=False).head(8))
tq_pulse.to_csv(os.path.join(OUT, "A5_tuong_quan_voi_pulse.csv"), header=["r"],
                encoding="utf-8-sig")
print(cap.head(6).to_string(index=False))

# A5. Biểu đồ (cột, histogram, hộp, nhiệt, cột ngang, trước/sau)
dem = raw[Y_CLS].value_counts().sort_index()
fig, ax = plt.subplots(figsize=(5, 3.6))
b = ax.bar(["Lớp 1", "Lớp 2"], dem.values, color=[XANH, CAM], width=0.55)
for r, v in zip(b, dem.values):
    ax.text(r.get_x() + r.get_width() / 2, v + 3, f"{v} ({v/dem.sum()*100:.1f}%)",
            ha="center", fontsize=9)
ax.set_xlabel("Lớp của biến nhan"); ax.set_ylabel("Số bản ghi")
ax.set_title("Hình 1. Phân bố hai lớp của nhan"); ax.grid(axis="x", visible=False)
luu(fig, "h1_phan_bo_lop.png")

fig, ax = plt.subplots(figsize=(5.6, 3.6))
ax.hist(raw[Y_REG].dropna(), bins=24, color=XANH, edgecolor="white")
ax.axvline(raw[Y_REG].median(), color=CAM, lw=2, label=f"Trung vị = {raw[Y_REG].median():.0f}")
ax.set_xlabel("Mạch (nhịp/phút)"); ax.set_ylabel("Số bản ghi")
ax.set_title("Hình 2. Phân bố pulse"); ax.legend(frameon=False)
luu(fig, "h2_hist_pulse.png")

fig, ax = plt.subplots(figsize=(5, 3.6))
d1 = raw.loc[raw[Y_CLS] == 1, Y_REG].dropna(); d2 = raw.loc[raw[Y_CLS] == 2, Y_REG].dropna()
bp = ax.boxplot([d1, d2], tick_labels=["Lớp 1", "Lớp 2"], patch_artist=True, widths=0.5,
                medianprops=dict(color="black"))
for p, c in zip(bp["boxes"], [XANH, CAM]):
    p.set_facecolor(c); p.set_alpha(0.75)
ax.set_xlabel("Lớp của biến nhan"); ax.set_ylabel("Mạch (nhịp/phút)")
ax.set_title("Hình 3. pulse theo lớp"); ax.grid(axis="x", visible=False)
luu(fig, "h3_box_pulse_theo_lop.png")

fig, ax = plt.subplots(figsize=(7.4, 6.2))
im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(so_cot))); ax.set_yticks(range(len(so_cot)))
ax.set_xticklabels(so_cot, rotation=90, fontsize=7); ax.set_yticklabels(so_cot, fontsize=7)
ax.grid(False); fig.colorbar(im, ax=ax, label="Hệ số tương quan Pearson r", shrink=0.8)
ax.set_title("Hình 4. Ma trận tương quan (dữ liệu đã làm sạch)")
luu(fig, "h4_heatmap.png")

kh = (raw.isna().mean() * 100).sort_values().tail(12)  # 12 cột khuyết nhiều nhất
fig, ax = plt.subplots(figsize=(5.6, 4.2))
ax.barh(kh.index, kh.values, color=[CAM if v > 50 else XANH for v in kh.values])
ax.axvline(50, color=XAM, ls="--", lw=1)
ax.set_xlabel("Tỉ lệ ô khuyết (%)"); ax.set_ylabel("Cột")
ax.set_title("Hình 5. Tỉ lệ khuyết, 12 cột nhiều nhất (cam: bị loại)")
ax.tick_params(axis="y", labelsize=8.5); ax.grid(axis="y", visible=False)
luu(fig, "h5_khuyet.png")

fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
axs[0].hist(raw["total_protein"].dropna().clip(upper=100), bins=40, color=XAM, edgecolor="white")
axs[0].set_title("Trước xử lý (giá trị > 100 gộp vào 100)", fontsize=9)
axs[1].hist(df["total_protein"].dropna(), bins=30, color=XANH, edgecolor="white")
axs[1].set_title("Sau xử lý", fontsize=9)
for a in axs:
    a.set_xlabel("total_protein (g/dL)"); a.set_ylabel("Số bản ghi")
fig.suptitle("Hình 6. total_protein trộn hai thang đo trước khi xử lý", fontsize=10)
luu(fig, "h6_total_protein.png")

# =========================================================== Tiền xử lý chung
CAT = [c for c in ["site_of_lesion", "type_of_lesion"] if c in df.columns]


def tien_xu_ly(X):
    so = [c for c in X.columns if c not in CAT]
    cat = [c for c in X.columns if c in CAT]
    bo = []
    if so:
        bo.append(("so", Pipeline([("dien", SimpleImputer(strategy="median")),
                                   ("chuan", StandardScaler())]), so))
    if cat:
        bo.append(("cat", Pipeline([
            ("dien", SimpleImputer(strategy="most_frequent")),
            ("ma", OneHotEncoder(handle_unknown="infrequent_if_exist",
                                 min_frequency=5, sparse_output=False))]), cat))
    return ColumnTransformer(bo)


def ep_cat(X):
    X = X.copy()
    for c in CAT:
        if c in X.columns:
            X[c] = X[c].astype(str)
    return X


# ============================================================== B. HỒI QUY
dr = df.dropna(subset=[Y_REG])
print(f"\nB. Hồi quy: bỏ {len(df) - len(dr)} dòng thiếu pulse, còn {len(dr)} dòng")
Xr = ep_cat(dr.drop(columns=[Y_REG, Y_CLS])); yr = dr[Y_REG]
Xtr, Xte, ytr, yte = train_test_split(Xr, yr, test_size=0.2, random_state=SEED)
print("   huấn luyện:", len(Xtr), " kiểm tra:", len(Xte))

mh_reg = {"Hằng số (trung bình)": DummyRegressor(), "Linear": LinearRegression()}
for a in [0.1, 1, 10, 100, 300]:
    mh_reg[f"Ridge a={a}"] = Ridge(alpha=a)
for a in [0.01, 0.1, 0.5, 1]:
    mh_reg[f"Lasso a={a}"] = Lasso(alpha=a, max_iter=50000)

kf = KFold(5, shuffle=True, random_state=SEED)
res, pred, cv_reg = [], {}, {}
for ten, m in mh_reg.items():
    pipe = Pipeline([("pre", tien_xu_ly(Xr)), ("m", m)])
    cv = cross_validate(pipe, Xtr, ytr, cv=kf, scoring="neg_root_mean_squared_error")
    cv_reg[ten] = cv
    pipe.fit(Xtr, ytr)
    p = pipe.predict(Xte); pred[ten] = p
    mse = mean_squared_error(yte, p)
    res.append((ten, mse, np.sqrt(mse), mean_absolute_error(yte, p), r2_score(yte, p),
                -cv["test_score"].mean(), cv["test_score"].std(), cv["fit_time"].mean()))
reg = pd.DataFrame(res, columns=["Mo_hinh", "MSE", "RMSE", "MAE", "R2",
                                 "CV_RMSE_TB", "CV_RMSE_std", "Thoi_gian_s"])
reg.round(4).to_csv(os.path.join(OUT, "B_ket_qua_hoi_quy.csv"), index=False, encoding="utf-8-sig")
print(reg.round(3).to_string(index=False))

ung_vien = reg[~reg.Mo_hinh.str.startswith("Hằng")]
tot = ung_vien.sort_values("CV_RMSE_TB").iloc[0]["Mo_hinh"]  # chọn theo CV, không theo tập kiểm tra
print("   Mô hình tốt nhất theo CV:", tot)

fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.9))
axs[0].scatter(yte, pred[tot], color=XANH, alpha=0.8, edgecolor="white")
lim = [min(yte.min(), pred[tot].min()) - 5, max(yte.max(), pred[tot].max()) + 5]
axs[0].plot(lim, lim, color=CAM, ls="--", label="Dự đoán hoàn hảo")
axs[0].set_xlabel("pulse thật (nhịp/phút)"); axs[0].set_ylabel("pulse dự đoán (nhịp/phút)")
axs[0].set_title(f"Hình 7a. Dự đoán so với thật ({tot})", fontsize=9); axs[0].legend(frameon=False)
axs[1].scatter(pred[tot], yte - pred[tot], color=XANH, alpha=0.8, edgecolor="white")
axs[1].axhline(0, color=CAM, lw=1.5)
axs[1].set_xlabel("pulse dự đoán (nhịp/phút)"); axs[1].set_ylabel("Phần dư = thật − dự đoán (nhịp/phút)")
axs[1].set_title("Hình 7b. Phần dư", fontsize=9)
luu(fig, "h7_hoi_quy.png")

# Điều chuẩn có giúp không: CV RMSE theo alpha
fig, ax = plt.subplots(figsize=(6.4, 3.8))
lin = reg.loc[reg.Mo_hinh == "Linear"].iloc[0]
ax.axhline(lin.CV_RMSE_TB, color=XAM, ls="--", label="Linear (không điều chuẩn)")
for ho, mau, mk in [("Ridge", XANH, "o"), ("Lasso", CAM, "s")]:
    d = reg[reg.Mo_hinh.str.startswith(ho)]
    al = [float(x.split("=")[1]) for x in d.Mo_hinh]
    ax.errorbar(al, d.CV_RMSE_TB, yerr=d.CV_RMSE_std, color=mau, marker=mk, capsize=3, label=ho)
ax.set_xscale("log"); ax.set_xlabel("alpha (thang log)")
ax.set_ylabel("RMSE kiểm định chéo 5 phần (nhịp/phút)")
ax.set_title("Hình 8. Điều chuẩn theo alpha (trung bình ± độ lệch chuẩn)")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
luu(fig, "h8_dieu_chuan.png")

# ============================================================== C. PHÂN LỚP
yc = df[Y_CLS].astype(int).values
Xc = ep_cat(df.drop(columns=[Y_CLS]))
tl = pd.Series(yc).value_counts(normalize=True).sort_index()
print("\nC. Tỉ lệ lớp:", tl.round(4).to_dict())
Xc_tr, Xc_te, yc_tr, yc_te = train_test_split(Xc, yc, test_size=0.2, stratify=yc,
                                              random_state=SEED)
cv_c = StratifiedKFold(5, shuffle=True, random_state=SEED)
mh_cls = {
    "Đoán lớp phổ biến": DummyClassifier(strategy="most_frequent"),
    "Logistic Regression": LogisticRegression(max_iter=5000, random_state=SEED),
    "Random Forest": RandomForestClassifier(n_estimators=300, random_state=SEED),
    "kNN (k=7)": KNeighborsClassifier(n_neighbors=7),
}


def chay_phan_lop(X_tr, X_te, nhan_cot=None):
    out, cms, fold = [], {}, {}
    for ten, m in mh_cls.items():
        pipe = Pipeline([("pre", tien_xu_ly(X_tr)), ("m", m)])
        cv = cross_validate(pipe, X_tr, yc_tr, cv=cv_c,
                            scoring={"f1": "f1_macro", "acc": "accuracy"})
        pipe.fit(X_tr, yc_tr)
        p = pipe.predict(X_te)
        pr, rc, f1c, _ = precision_recall_fscore_support(yc_te, p, labels=[1, 2], zero_division=0)
        out.append((ten, cv["test_f1"].mean(), cv["test_f1"].std(),
                    cv["test_acc"].mean(), cv["test_acc"].std(),
                    f1_score(yc_te, p, average="macro"), accuracy_score(yc_te, p),
                    pr[0], rc[0], pr[1], rc[1], cv["fit_time"].mean()))
        cms[ten] = confusion_matrix(yc_te, p, labels=[1, 2]); fold[ten] = cv["test_f1"]
    cols = ["Mo_hinh", "CV_F1_TB", "CV_F1_std", "CV_Acc_TB", "CV_Acc_std",
            "Test_F1_macro", "Test_Acc", "P_lop1", "R_lop1", "P_lop2", "R_lop2", "Thoi_gian_s"]
    return pd.DataFrame(out, columns=cols), cms, fold


cls, cms, fold_f1 = chay_phan_lop(Xc_tr, Xc_te)
cls.round(4).to_csv(os.path.join(OUT, "C_ket_qua_phan_lop.csv"), index=False, encoding="utf-8-sig")
print(cls.round(3).to_string(index=False))
# số fold mà Random Forest thắng từng mô hình khác (cùng bộ fold)
thang = {k: int((fold_f1["Random Forest"] > v).sum()) for k, v in fold_f1.items()
         if k != "Random Forest"}
pd.Series(thang).to_csv(os.path.join(OUT, "C_rf_thang_so_fold.csv"), header=["so_fold_thang"],
                        encoding="utf-8-sig")

fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.6))
for ax, ten in zip(axs, list(mh_cls)[1:]):
    ConfusionMatrixDisplay(cms[ten], display_labels=["Lớp 1", "Lớp 2"]).plot(
        ax=ax, colorbar=False, cmap="Blues", values_format="d")
    ax.set_title(ten, fontsize=10); ax.grid(False)
    ax.set_xlabel("Lớp dự đoán"); ax.set_ylabel("Lớp thật")
fig.suptitle("Hình 9. Ma trận nhầm lẫn trên tập kiểm tra", fontsize=10)
luu(fig, "h9_confusion.png")

# ====================================================== D. SO SÁNH, KẾT LUẬN
do_sau = [1, 2, 3, 4, 6, 8, 12, 16]
pipe_rf = Pipeline([("pre", tien_xu_ly(Xc_tr)),
                    ("m", RandomForestClassifier(n_estimators=200, random_state=SEED))])
tr_s, va_s = validation_curve(pipe_rf, Xc_tr, yc_tr, param_name="m__max_depth",
                              param_range=do_sau, cv=cv_c, scoring="f1_macro")
vc = pd.DataFrame({"max_depth": do_sau, "train_TB": tr_s.mean(1), "train_std": tr_s.std(1),
                   "cv_TB": va_s.mean(1), "cv_std": va_s.std(1)})
vc["khoang_cach"] = vc.train_TB - vc.cv_TB
vc.round(4).to_csv(os.path.join(OUT, "D1_duong_cong_kiem_chung.csv"), index=False, encoding="utf-8-sig")
print(vc.round(3).to_string(index=False))
best = vc.cv_TB.max(); i_best = int(vc.cv_TB.idxmax())
chon = int(vc.loc[i_best, "max_depth"])                   # F1 kiểm định chéo cao nhất
duoi = vc[vc.train_TB < best].max_depth.max()              # train chưa tới mức CV tốt nhất
qua = vc[vc.khoang_cach > 0.10].max_depth.min()
print(f"   max_depth chọn = {chon}; dưới khớp tới {duoi}; quá khớp từ {qua}")

fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.axvspan(0.5, duoi + 0.5, color=XAM, alpha=0.12, lw=0)
ax.axvspan(qua - 0.5, 17, color=CAM, alpha=0.10, lw=0)
for col, sd, mau, mk, lb in [("train_TB", "train_std", XANH, "o", "Tập huấn luyện"),
                             ("cv_TB", "cv_std", CAM, "s", "Kiểm định chéo 5 phần")]:
    ax.plot(vc.max_depth, vc[col], marker=mk, color=mau, label=lb)
    ax.fill_between(vc.max_depth, vc[col] - vc[sd], vc[col] + vc[sd], color=mau, alpha=0.15)
ax.axvline(chon, color="black", ls=":", lw=1.2)
tr_x = ax.get_xaxis_transform()
ax.text(chon + 0.2, 0.04, f"chọn = {chon}", fontsize=8, transform=tr_x)
ax.text(0.6, 0.04, "dưới khớp", fontsize=8, color=XAM, transform=tr_x)
ax.text(qua - 0.3, 0.04, "quá khớp", fontsize=8, color=CAM, transform=tr_x)
ax.set_xlabel("Độ sâu tối đa của cây (max_depth)"); ax.set_ylabel("F1 vĩ mô")
ax.set_title("Hình 10. Đường cong kiểm chứng của Random Forest"); ax.legend(frameon=False, loc="lower right")
ax.set_xlim(0.5, 16.5)
luu(fig, "h10_validation_curve.png")

# D2. Độ nhạy: bỏ các cột có nguy cơ rò rỉ (kết quả điều trị và mã tổn thương)
RO_RI = [c for c in ["surgery", "outcome", "site_of_lesion", "type_of_lesion",
                     "pathology_cp_data"] if c in Xc.columns]
cls_lam_sang, _, _ = chay_phan_lop(Xc_tr.drop(columns=RO_RI), Xc_te.drop(columns=RO_RI))
nhay = cls[["Mo_hinh", "CV_F1_TB", "CV_F1_std", "Test_F1_macro"]].merge(
    cls_lam_sang[["Mo_hinh", "CV_F1_TB", "CV_F1_std", "Test_F1_macro"]],
    on="Mo_hinh", suffixes=("_tat_ca", "_lam_sang"))
nhay.round(4).to_csv(os.path.join(OUT, "D2_do_nhay_ro_ri.csv"), index=False, encoding="utf-8-sig")
print("   Cột nghi rò rỉ:", RO_RI); print(nhay.round(3).to_string(index=False))

# D3. Tầm quan trọng đặc trưng của Random Forest (gộp one-hot về cột gốc)
rf = Pipeline([("pre", tien_xu_ly(Xc_tr)),
               ("m", RandomForestClassifier(n_estimators=300, random_state=SEED))]).fit(Xc_tr, yc_tr)
ten_dt = rf.named_steps["pre"].get_feature_names_out()
imp = pd.Series(rf.named_steps["m"].feature_importances_, index=ten_dt)
goc = imp.groupby(lambda s: next((c for c in CAT if s.startswith(f"cat__{c}")),
                                 re.sub(r"^so__", "", s))).sum().sort_values(ascending=False)
goc.round(4).to_csv(os.path.join(OUT, "D3_tam_quan_trong.csv"), header=["do_quan_trong"],
                    encoding="utf-8-sig")
top = goc.head(8)[::-1]
fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.barh(top.index, top.values, color=[CAM if i in RO_RI else XANH for i in top.index])
ax.set_xlabel("Độ quan trọng đặc trưng (tổng giảm tạp chất)"); ax.set_ylabel("Cột")
ax.set_title("Hình 11. Top 8 cột của Random Forest (cam: nghi rò rỉ)")
ax.grid(axis="y", visible=False)
luu(fig, "h11_tam_quan_trong.png")

# D4. Bảng tổng hợp mọi mô hình
tong = pd.concat([
    reg.assign(Bai="Hồi quy", Do_do="RMSE (nhịp/phút), thấp hơn là tốt",
               Diem_CV=reg.CV_RMSE_TB, Std_CV=reg.CV_RMSE_std, Diem_test=reg.RMSE)
       [["Bai", "Mo_hinh", "Do_do", "Diem_CV", "Std_CV", "Diem_test", "Thoi_gian_s"]],
    cls.assign(Bai="Phân lớp", Do_do="F1 vĩ mô, cao hơn là tốt",
               Diem_CV=cls.CV_F1_TB, Std_CV=cls.CV_F1_std, Diem_test=cls.Test_F1_macro)
       [["Bai", "Mo_hinh", "Do_do", "Diem_CV", "Std_CV", "Diem_test", "Thoi_gian_s"]],
], ignore_index=True)
tong.round(4).to_csv(os.path.join(OUT, "D4_bang_tong_hop.csv"), index=False, encoding="utf-8-sig")
print(tong.round(3).to_string(index=False))
print("\nXong. Bảng ở ketqua/, hình ở hinh/.")
