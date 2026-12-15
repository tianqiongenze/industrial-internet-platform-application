# -*- coding: utf-8 -*-
"""
实训 9-1：工业时序数据清洗与聚合（贯穿项目·数据分析子系统 第一步）
================================================================
对应课程：第 9 周「工业大数据清洗与统计聚合」
输入：output/telemetry_7days.csv（预置离线模拟数据；真实平台导出须另行指定输入）
输出：output/cleaned_5min.csv + 图 output/fig-01-cleaning.png
要点：缺失值插值 → 物理量程过滤（剔除传感器故障尖峰）→ 5 分钟滚动窗口降采样聚合
      工业清洗第一原则用"物理量程过滤"而非统计 3σ——3σ 会误删真实退化信号(vib↑)，
      故 3σ 不用于本步清洗，留给第 11 周做异常检测方法（与下方 clean_series 实现一致）。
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

# ---------- 1. 读取与初检 ----------
input_path = live_input or os.path.join(BASELINE_OUT, "telemetry_7days.csv")
df = pd.read_csv(input_path, parse_dates=["ts"])
cnc02 = df[df["device"] == "CNC-02"].set_index("ts").copy()
if cnc02.empty:
    raise ValueError("输入数据没有 CNC-02 遥测，不能生成清洗图")
col = "vibration"
raw = cnc02[col]

print("清洗前缺失数：", raw.isna().sum())
print("振动量程外非缺失值数：", (raw.notna() & ~raw.between(0, 8)).sum())

# ---------- 2. 量程过滤：物理不可能的值 = 传感器故障（工业清洗第一原则） ----------
RANGE = {"vibration": (0, 8), "bearing_temp": (30, 90)}

def clean_series(raw, col):
    s = raw.copy()
    missing = s.isna()
    bad = s.notna() & ~s.between(*RANGE[col])
    print(f"  {col}: 缺失 {missing.sum()} 个，量程外非缺失值 {bad.sum()} 个 → 剔除并插值")
    return s.mask(bad).interpolate(method="time").ffill().bfill()

print("量程清洗：")
cnc02["vibration_clean"] = clean_series(raw, "vibration")
cnc02["temp_clean"] = clean_series(cnc02["bearing_temp"], "bearing_temp")
print("提示：统计 3σ 在此不用于清洗——真实退化信号(vib↑)会被误删，3σ 留给第 11 周做检测方法")

# ---------- 3. 降采样：5 分钟均值聚合（时序库连续查询同款逻辑） ----------
agg = cnc02.resample("5min").agg(
    vib_mean=("vibration_clean", "mean"),
    vib_max=("vibration_clean", "max"),
    temp_mean=("temp_clean", "mean"),
)
agg = agg.dropna()
agg.to_csv(os.path.join(OUT, "cleaned_5min.csv"), encoding="utf-8-sig")
print("聚合后行数：", len(agg))

# ---------- 5. 可视化 ----------
fig, axes = plt.subplots(2, 1, figsize=(11, 6.4), sharex=True)
first_day = agg.index.min().normalize()
day = agg.loc[(agg.index >= first_day) & (agg.index < first_day + pd.Timedelta(days=1))]
axes[0].plot(day.index, raw.reindex(day.index), ".", ms=2.5, color="#94A3B8",
             label="原始（含缺失/尖峰）")
axes[0].plot(day.index, day["vib_mean"], "-", color="#2563EB", lw=1.6,
             label="清洗+5min聚合后")
axes[0].axhline(2.8, color="#EF4444", ls="--", lw=1.4, label="教学示例预警线 2.8 mm/s")
axes[0].set_ylabel("主轴振动 (mm/s)")
axes[0].set_title("CNC-02 主轴振动：清洗前 → 清洗聚合后（第 1 天 24h）", fontsize=12.5,
                  fontweight="bold")
axes[0].legend(fontsize=9, loc="upper right")
axes[0].grid(alpha=0.3)

axes[1].plot(agg.index, agg["vib_mean"], color="#2563EB", lw=1.1, label="5min 均值")
axes[1].plot(agg.index, agg["vib_max"], color="#F59E0B", lw=0.7, alpha=0.8, label="5min 最大值")
axes[1].axhline(2.8, color="#EF4444", ls="--", lw=1.4)
if not live_input:
    axes[1].axvspan(pd.Timestamp("2026-11-06 12:00"), pd.Timestamp("2026-11-09"),
                    color="#FEE2E2", alpha=0.5, label="离线仿真退化真值区间")
axes[1].set_ylabel("主轴振动 (mm/s)")
axes[1].set_xlabel("日期")
axes[1].set_title("CNC-02 5 分钟聚合曲线（离线仿真与现场数据须区分）",
                  fontsize=12.5, fontweight="bold")
axes[1].legend(fontsize=9, loc="upper left")
axes[1].grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig-01-cleaning.png"), dpi=150, bbox_inches="tight")
print("图已保存：fig-01-cleaning.png")
if live_input:
    print("现场导出模式：图中不标离线退化真值；课程103/46、96/58基准不作为现场通过条件。")
