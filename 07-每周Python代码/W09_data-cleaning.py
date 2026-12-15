# -*- coding: utf-8 -*-
"""W09 · 5学时 · 对映PPT《数据清洗与统计聚合》｜对映notebook W09_数据清洗与降采样_教师版.ipynb
实训9：数据清洗与降采样 —— 复现基准线 + 参数敏感性实验"""

import os
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei",
    "Noto Sans CJK SC",
    "PingFang SC",
    "SimHei",
    "Arial Unicode MS",
]
plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(
    HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护", "analysis", "output"
)
os.makedirs(os.path.join(HERE, "_shots"), exist_ok=True)

# %% [markdown]
# ## 任务背景
# 复现课程清洗基准线：30240 行 → 量程过滤 → 时间插值 → 5min 降采样。
# CNC-02 基准：振动缺失103、量程外46；温度缺失96、量程外58；聚合2016行。
# 然后做参数敏感性实验：把振动量程上限 8 → 15，观察尖峰剔除数变化。

# %%
df = pd.read_csv(os.path.join(DATA, "telemetry_7days.csv"), parse_dates=["ts"])
cnc02 = df[df["device"] == "CNC-02"].set_index("ts").copy()
raw = cnc02["vibration"]
n_missing = int(raw.isna().sum())
n_spike = int((raw.notna() & ~raw.between(0, 8)).sum())
temp = cnc02["bearing_temp"]
n_temp_missing = int(temp.isna().sum())
n_temp_spike = int((temp.notna() & ~temp.between(30, 90)).sum())
print(f"基准复现：振动缺失 {n_missing}/103、量程外 {n_spike}/46；温度缺失 {n_temp_missing}/96、量程外 {n_temp_spike}/58")

# %%
VIB_MAX = 8.0  # ← 参数实验：改成 15 再跑一遍，观察差异
# @ANS 量程过滤+时间插值：剔除超量程尖峰并补齐缺失
s = raw.mask(~raw.between(0, VIB_MAX)).interpolate(method="time").ffill().bfill()
# @END
cnc02["vibration_clean"] = s
cnc02["temp_clean"] = temp.mask(~temp.between(30, 90)).interpolate(method="time").ffill().bfill()
agg = (
    cnc02.resample("5min")
    .agg(vib_mean=("vibration_clean", "mean"), vib_max=("vibration_clean", "max"), temp_mean=("temp_clean", "mean"))
    .dropna()
)
print(f"清洗参数 VIB_MAX={VIB_MAX}：聚合后 {len(agg)} 行（基准 2016）")
agg.to_csv(os.path.join(HERE, "_shots", "cleaned_5min_w09.csv"), encoding="utf-8-sig")

# %%
fig, ax = plt.subplots(figsize=(10.5, 3.8))
ax.plot(agg.index, agg["vib_mean"], lw=1.0, color="#2563EB", label="5min 均值")
ax.axhline(2.8, color="#EF4444", ls="--", lw=1.2, label="教学示例预警线 2.8 mm/s")
ax.axvspan(
    pd.Timestamp("2026-11-06 12:00"),
    pd.Timestamp("2026-11-09"),
    color="#FEE2E2",
    alpha=0.5,
    label="退化真值区间",
)
ax.set_title(
    "CNC-02 清洗聚合全景（注意周六起振动抬升）", fontsize=12, fontweight="bold"
)
ax.legend(fontsize=9)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "_shots", "w09_cleaning.png"), dpi=140)
print("[图已保存] w09_cleaning.png")
print(
    "\n参数实验：将 VIB_MAX 改为 15 后记录聚合均值差异；10~15 区间样本可能保留，投运量程须核对传感器与设备依据。"
)
