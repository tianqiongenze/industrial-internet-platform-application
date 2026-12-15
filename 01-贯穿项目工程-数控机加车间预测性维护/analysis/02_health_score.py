# -*- coding: utf-8 -*-
"""
实训 10-1：设备健康度综合评分（贯穿项目·数据分析子系统 第二步）
================================================================
对应课程：第 10 周「工业设备运行健康度评估与趋势预测基础」
思路：对振动/温度/负载三个维度分别计算"相对报警阈值的劣化度"，
      加权合成健康分（≥85 良好 / 70~85 关注 / <70 检修）。
      原始归一化评分 100*(1-deg)/0.98 在近乎无劣化时段可达 ~102（归一化伪影）；
      发布口径封顶 [0,100]（health_1h.csv 与 fig-02），课程基准 92.7/35.1/95.0
      按未封顶口径保留（数据诚信红线，第五轮 B6）。
输出：output/health_1h.csv（封顶[0,100]）+ 图 output/fig-02-health.png
"""
import pandas as pd
import matplotlib.pyplot as plt
import os

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
BASELINE_OUT = os.path.join(HERE, "output")
live_input = os.environ.get("TELEMETRY_INPUT")
live_output = os.environ.get("TELEMETRY_OUTPUT_DIR")
if live_input and not live_output:
    raise ValueError("现场导出模式须设置 TELEMETRY_OUTPUT_DIR，避免覆盖教学基准")
OUT = os.path.abspath(live_output) if live_input else BASELINE_OUT
if live_input and os.path.realpath(OUT) == os.path.realpath(BASELINE_OUT):
    raise ValueError("现场输出目录不能是教学基准 output")
os.makedirs(OUT, exist_ok=True)
input_path = live_input or os.path.join(BASELINE_OUT, "telemetry_7days.csv")
df = pd.read_csv(input_path)
required = {"ts", "device", "status", "vibration", "bearing_temp", "motor_current"}
missing = required - set(df.columns)
if missing:
    raise ValueError(f"遥测缺少必需列：{', '.join(sorted(missing))}")
df["ts"] = pd.to_datetime(df["ts"], errors="coerce")
df = df.dropna(subset=["vibration", "bearing_temp"])

W = {"vib": 0.45, "temp": 0.35, "load": 0.20}        # 教学权重（工程中由 FMEA 定）
RATED = {"CNC-01": 22.0, "CNC-02": 18.0, "CNC-03": 22.0}

# ---- 1h 窗口"运行态"均值（先聚合、后评分，向量化计算） ----
run = df[df["status"] == "running"]
if run.empty:
    raise ValueError("输入数据没有运行态遥测，不能计算健康度")
unknown = set(run["device"].dropna()) - set(RATED)
if unknown:
    raise ValueError(f"设备额定电流未配置：{', '.join(sorted(unknown))}")
if run["ts"].isna().all():
    raise ValueError("运行态遥测缺少有效时间戳")
g = (run.groupby(["device", pd.Grouper(key="ts", freq="1h")])
        .agg(vib=("vibration", "mean"),
             temp=("bearing_temp", "mean"),
             cur=("motor_current", "mean"))
        .reset_index())

# ---- 劣化度 d∈[0,1.2]：从"正常工况中位水平"起算，越接近报警线越劣化 ----
d_vib = ((g["vib"] - 1.6) / (2.8 - 1.6)).clip(0, 1.2)
d_temp = ((g["temp"] - 58.0) / (70.0 - 58.0)).clip(0, 1.2)
d_load = ((g["cur"] / g["device"].map(RATED) - 0.8) / 0.2).clip(0, 1.2)
deg = W["vib"] * d_vib + W["temp"] * d_temp + W["load"] * d_load
# 原始归一化评分：deg<0.02（近乎无劣化）时 100*(1-deg)/0.98 可达 ~102，属 /0.98 归一化伪影。
g["health_raw"] = (100 * (1 - deg) / 0.98).round(1)
# 发布口径：健康度封顶 [0,100]，消除 >100 与"0~100"声称的矛盾（第五轮 B6）。
g["health"] = g["health_raw"].clip(0, 100)

health_raw = g.pivot(index="ts", columns="device", values="health_raw").dropna(how="all")
health = g.pivot(index="ts", columns="device", values="health").dropna(how="all")
if health.empty:
    raise ValueError("聚合后无有效健康度，检查时间戳和电流值")
health.to_csv(os.path.join(OUT, "health_1h.csv"), encoding="utf-8-sig")   # 发布封顶版（max≤100）

fig, ax = plt.subplots(figsize=(11.5, 5.2))
colors = {"CNC-01": "#2563EB", "CNC-02": "#EF4444", "CNC-03": "#10B981"}
for m in colors:
    if m in health:
        ax.plot(health.index, health[m], lw=1.8, label=m, color=colors[m])
ax.axhline(85, color="#94A3B8", ls="--", lw=1.2)
ax.axhline(70, color="#F59E0B", ls="--", lw=1.2)
label_x = health.index[min(2, len(health.index) - 1)]
ax.text(label_x, 86.5, "良好线 85", fontsize=9.5, color="#64748B")
ax.text(label_x, 71.5, "检修预警线 70", fontsize=9.5, color="#B45309")
ax.set_ylim(40, 100)   # 发布口径封顶 [0,100]，ylim 同步（第五轮 B6）
ax.set_ylabel("健康度评分（0~100）")
ax.set_xlabel("日期")
title = ("现场导出遥测健康度曲线（1小时粒度；无离线真值）" if live_input else
         "启明智造机加车间 3 台数控机床 7 天健康度曲线（1 小时粒度）\nCNC-02 自周六起健康度跌破 85 良好线 —— 与注入的轴承退化真值吻合")
ax.set_title(title,
             fontsize=12.5, fontweight="bold")
ax.legend(ncol=3, fontsize=10.5, loc="lower left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig-02-health.png"), dpi=150, bbox_inches="tight")

# 课程基准线（红线保留 92.7/35.1/95.0）：以未封顶原始评分计近 24h 均值。
# 封顶仅作用于发布产物（health_1h.csv / fig-02），不改基准口径（数据诚信红线）。
last = health_raw.iloc[-24:].mean().round(1)
print("最近最多24个小时的平均健康度（未封顶）：" if live_input else "最近 24h 平均健康度（基准口径，未封顶）：")
for m, v in last.items():
    print(f"  {m}: {v}")
last_capped = health.iloc[-24:].mean().round(1)
print("发布口径（封顶[0,100]后）近 24h 均值：",
      " / ".join(f"{m} {v}" for m, v in last_capped.items()))
if live_input:
    print("现场导出模式：离线基准92.7/35.1/95.0不作为通过条件；评分仍按发布口径封顶[0,100]。")
else:
    print("说明：原始归一化评分在近乎无劣化时段可达 ~102，发布版已封顶[0,100]；"
          "基准 92.7/35.1/95.0 按未封顶口径保留。")
print("图已保存：fig-02-health.png")
