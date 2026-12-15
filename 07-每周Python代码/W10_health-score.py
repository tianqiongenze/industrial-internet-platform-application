# -*- coding: utf-8 -*-
"""W10 · 5学时 · 对映PPT《设备健康度评估》｜对映notebook W10_教师版.ipynb（06-Jupyter实训 同名课次）
实训10：健康度评分 —— 三维劣化度加权 + 权重实验"""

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
RATED = {"CNC-01": 22.0, "CNC-02": 18.0, "CNC-03": 22.0}

# %% [markdown]
# ## 任务背景
# 健康度三步法：选维度（振动/温度/负载）→ 定劣化度（从正常中位起算）→ 加权合成。
# 基准：CNC-01 92.7 / CNC-02 35.1 / CNC-03 95.0（近 24h 均值）。

# %%
W = {"vib": 0.45, "temp": 0.35, "load": 0.20}  # ← 权重实验：试 0.70/0.20/0.10
df = pd.read_csv(os.path.join(DATA, "telemetry_7days.csv"), parse_dates=["ts"])
run = df[(df["status"] == "running")].dropna(subset=["vibration", "bearing_temp"])
g = (
    run.groupby(["device", pd.Grouper(key="ts", freq="1h")])
    .agg(
        vib=("vibration", "mean"),
        temp=("bearing_temp", "mean"),
        cur=("motor_current", "mean"),
    )
    .reset_index()
)
# @ANS 计算振动劣化度：从正常中位 1.6 起算到报警线 2.8
d_vib = ((g["vib"] - 1.6) / (2.8 - 1.6)).clip(0, 1.2)
# @END
d_temp = ((g["temp"] - 58.0) / (70.0 - 58.0)).clip(0, 1.2)
d_load = ((g["cur"] / g["device"].map(RATED) - 0.8) / 0.2).clip(0, 1.2)
g["health_raw"] = (
    100 * (1 - (W["vib"] * d_vib + W["temp"] * d_temp + W["load"] * d_load)) / 0.98
).round(1)
g["health"] = g["health_raw"].clip(
    0, 100
)  # 发布封顶[0,100]（与 analysis/02_health_score 同源，B6）
health_raw = g.pivot(index="ts", columns="device", values="health_raw").dropna(
    how="all"
)
health = g.pivot(index="ts", columns="device", values="health").dropna(how="all")

# %%
print("=== 最近 24h 平均健康度 ===")
last = health_raw.iloc[-24:].mean().round(1)  # 基准按未封顶口径（红线 92.7/35.1/95.0）
for m, v in last.items():
    print(f"  {m}: {v}")
print("\n基准对照：92.7 / 35.1 / 95.0（±1 分内为复现成功）")

# %%
fig, ax = plt.subplots(figsize=(10.5, 4.2))
colors = {"CNC-01": "#2563EB", "CNC-02": "#EF4444", "CNC-03": "#10B981"}
for m, c in colors.items():
    ax.plot(health.index, health[m], lw=1.6, label=m, color=c)
ax.axhline(85, ls="--", lw=1.1, color="#94A3B8")
ax.axhline(70, ls="--", lw=1.1, color="#F59E0B")
ax.set_title(f"健康度曲线（权重 {W}）", fontsize=12.5, fontweight="bold")
ax.set_ylim(20, 100)
ax.legend(ncol=3, fontsize=10)
ax.grid(alpha=0.3)  # 封顶[0,100]，ylim 同步（B6）
fig.tight_layout()
fig.savefig(os.path.join(HERE, "_shots", "w10_health.png"), dpi=140)
print("[图已保存] w10_health.png")
print(
    "\n权重实验提示：把 W 改为 {vib:0.70, temp:0.20, load:0.10}，CNC-02 分数会更低 —— 权重决定结论的灵敏度。"
)
