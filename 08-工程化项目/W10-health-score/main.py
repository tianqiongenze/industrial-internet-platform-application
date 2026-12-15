# -*- coding: utf-8 -*-
# W10 健康度评分 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# -*- coding: utf-8 -*-
"""实训10：健康度评分 —— 三维劣化度加权 + 权重实验"""

import argparse
import os
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import json

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--config", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"))
cfg_path = os.path.abspath(parser.parse_args().config)
with open(cfg_path, encoding="utf-8") as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]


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
    HERE, "..", "..", "01-贯穿项目工程-数控机加车间预测性维护", "analysis", "output"
)
live_input = os.environ.get("TELEMETRY_INPUT")
live_output = os.environ.get("TELEMETRY_OUTPUT_DIR", "")
if live_input and not live_output:
    raise ValueError("现场导出模式须设置 TELEMETRY_OUTPUT_DIR")
OUT = os.path.abspath(live_output) if live_input else os.path.join(os.path.dirname(cfg_path), "_shots")
if live_input and os.path.realpath(OUT) == os.path.realpath(os.path.join(HERE, "_shots")):
    raise ValueError("现场输出目录不能是教学基准 _shots")
os.makedirs(OUT, exist_ok=True)
RATED = PARAMS["rated"]

# %% [markdown]
# ## 任务背景
# 健康度三步法：选维度（振动/温度/负载）→ 定劣化度（从正常中位起算）→ 加权合成。
# 基准：CNC-01 92.7 / CNC-02 35.1 / CNC-03 95.0（近 24h 均值）。

# %%
W = PARAMS["weights"]  # ← 权重实验：改 config.json 试 0.70/0.20/0.10
df = pd.read_csv(live_input or os.path.join(DATA, "telemetry_7days.csv"))
required = {"ts", "device", "status", "vibration", "bearing_temp", "motor_current"}
missing = required - set(df.columns)
if missing:
    raise ValueError(f"遥测缺少必需列：{', '.join(sorted(missing))}")
df["ts"] = pd.to_datetime(df["ts"], errors="coerce")
run = df[(df["status"] == "running")].dropna(subset=["vibration", "bearing_temp"])
if run.empty:
    raise ValueError("输入数据没有运行态遥测")
unknown = set(run["device"].dropna()) - set(RATED)
if unknown:
    raise ValueError(f"设备额定电流未配置：{', '.join(sorted(unknown))}")
if run["ts"].isna().all():
    raise ValueError("运行态遥测缺少有效时间戳")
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
if health.empty:
    raise ValueError("聚合后无有效健康度，检查时间戳和电流值")
health.to_csv(os.path.join(OUT, "health_1h.csv"), encoding="utf-8-sig")
grade = health.apply(
    lambda col: col.map(
        lambda score: None if pd.isna(score) else
        ("良好" if score >= 85 else ("关注" if score >= 70 else "检修"))
    )
)
grade.to_csv(os.path.join(OUT, "health_grade_1h.csv"), encoding="utf-8-sig")

# %%
print("=== 最近 24h 平均健康度 ===")
last = health_raw.iloc[-24:].mean().round(1)  # 基准按未封顶口径（红线 92.7/35.1/95.0）
for m, v in last.items():
    print(f"  {m}: {v}")
print("最新有效小时分级：", " / ".join(f"{m} {v}" for m, v in grade.iloc[-1].items() if pd.notna(v)))
if live_input:
    print("现场导出模式：离线三设备基准不作为通过条件")
else:
    print("\n基准对照：92.7 / 35.1 / 95.0（±1 分内为复现成功）")

# %%
fig, ax = plt.subplots(figsize=(10.5, 4.2))
colors = {"CNC-01": "#2563EB", "CNC-02": "#EF4444", "CNC-03": "#10B981"}
for m, c in colors.items():
    if m in health:
        ax.plot(health.index, health[m], lw=1.6, label=m, color=c)
ax.axhline(85, ls="--", lw=1.1, color="#94A3B8")
ax.axhline(70, ls="--", lw=1.1, color="#F59E0B")
ax.set_title(f"健康度曲线（权重 {W}）", fontsize=12.5, fontweight="bold")
ax.set_ylim(20, 100)
ax.legend(ncol=3, fontsize=10)
ax.grid(alpha=0.3)  # 封顶[0,100]，ylim 同步（B6）
fig.tight_layout()
fig.savefig(os.path.join(OUT, "w10_health.png"), dpi=140)
print("[图已保存] w10_health.png")
print(
    "\n权重实验提示：把 W 改为 {vib:0.70, temp:0.20, load:0.10}，CNC-02 分数会更低 —— 权重决定结论的灵敏度。"
)
