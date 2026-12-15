# -*- coding: utf-8 -*-
"""
启明智造·数控机加车间预测性维护 —— 设备遥测数据集生成器（离线教学版）
=====================================================================
项目背景：启明智造有限公司机加车间 3 台数控机床需要完成"采-传-存-用"
          端到端数字化改造，本脚本按教学仿真工况生成 7 天历史遥测数据，
          供第 9~11 周工业大数据分析与 AI 异常检测实训使用。

设备清单（与 ThingsBoard 物模型一一对应）：
  CNC-01  VMC850 立式加工中心   （健康）
  CNC-02  CK6150 数控车床       （第 5 天周五 2026-11-06 00:00 起注入主轴轴承早期退化，72h 缓变爬坡）
  CNC-03  VMC850 立式加工中心   （健康）

遥测点位（5 个数值量 + 1 个状态量）：
  spindle_speed  主轴转速     rpm
  vibration      主轴振动     mm/s   （2.8 为教学示例预警线，非通用标准限值）
  bearing_temp   轴承温度     ℃     （报警阈值 70）
  motor_current  主轴电机电流 A
  feed_rate      进给倍率     %
  status         运行状态     running/idle

运行：python gen_dataset.py   →  output/telemetry_7days.csv
"""
import numpy as np
import pandas as pd
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
os.makedirs(OUT, exist_ok=True)

RNG = np.random.default_rng(2024)

MACHINES = {
    "CNC-01": {"type": "VMC850立式加工中心",  "rated_current": 22.0},
    "CNC-02": {"type": "CK6150数控车床",      "rated_current": 18.0},
    "CNC-03": {"type": "VMC850立式加工中心",  "rated_current": 22.0},
}

START = pd.Timestamp("2026-11-02 00:00:00")   # 周一开始，共 7 天
MINUTES = 7 * 24 * 60                          # 1 分钟粒度 = 10080 点/台
idx = pd.date_range(START, periods=MINUTES, freq="min")


def workload_mask(ts):
    """白班高负载 / 夜班低负载 / 周日检修停机"""
    is_sunday = ts.dayofweek == 6
    day = (ts.hour >= 8) & (ts.hour < 20)
    run_p = np.where(is_sunday, 0.05, np.where(day, 0.90, 0.40))
    return RNG.random(len(ts)) < run_p


def degrade_factor(ts, machine):
    """CNC-02 主轴轴承退化因子（统一口径，与代码行为及 03 真值标签对齐）：
    注入起点 = 第 5 天周五零点 2026-11-06 00:00（hours=96，自 START 2026-11-02 00:00 起算），
    经 72h 线性爬坡至 2026-11-09 00:00 满幅（早期劣化节奏）。
    评估真值窗口自 2026-11-06 12:00 起（见 03_iforest_anomaly.py 真值标签，保守滞后 12h 起算）。
    注：注入起点（周五零点）与评估真值起点（周五中午）相差 12h，属"注入早、判真晚"的保守口径，二者均不改。"""
    if machine != "CNC-02":
        return 0.0
    hours = (ts - START).total_seconds() / 3600
    return np.clip((hours - 96) / 72, 0, 1)   # 96h=周五零点起注入；72h 爬坡（数据生成逻辑，红线禁改）


def simulate(machine):
    ts = pd.DataFrame(index=idx)
    running = workload_mask(idx)
    deg = degrade_factor(idx, machine)

    n = len(idx)
    speed = np.where(running,
                     3000 + 3000 * np.abs(np.sin(idx.hour / 3.8)) + RNG.normal(0, 250, n),
                     0.0)
    vib = np.where(running,
                   1.35 + 0.45 * (speed / 8000) + RNG.normal(0, 0.12, n) + 1.3 * deg,
                   np.abs(RNG.normal(0.12, 0.05, n)))
    temp = np.where(running,
                    42 + 24 * (speed / 8000) + RNG.normal(0, 1.2, n) + 12 * deg,
                    36 + 4 * np.sin(idx.hour / 24 * 2 * np.pi) + RNG.normal(0, 0.5, n))
    current = np.where(running,
                       MACHINES[machine]["rated_current"] * (0.45 + 0.35 * (speed / 8000))
                       + RNG.normal(0, 0.5, n),
                       0.3)
    feed = np.where(running, 80 + RNG.normal(0, 8, n), 0.0)
    status = np.where(running, "running", "idle")

    ts["spindle_speed"] = np.round(speed, 1)
    ts["vibration"] = np.round(vib, 3)
    ts["bearing_temp"] = np.round(temp, 1)
    ts["motor_current"] = np.round(current, 2)
    ts["feed_rate"] = np.round(feed, 1)
    ts["status"] = status
    ts["device"] = machine
    ts["degrade_factor"] = np.round(deg, 3)      # 真值标注，仅用于教学验证
    return ts.reset_index().rename(columns={"index": "ts"})


frames = [simulate(m) for m in MACHINES]
df = pd.concat(frames, ignore_index=True)

# ---- 注入"脏数据"供第 9 周清洗实训：1% 缺失 + 0.5% 超量程尖峰 ----
# 教学要点：工业清洗用"物理量程过滤"而非统计 3σ，避免误删真实退化信号
num_cols = ["spindle_speed", "vibration", "bearing_temp", "motor_current", "feed_rate"]
for c in num_cols:
    miss = RNG.random(len(df)) < 0.01
    df.loc[miss, c] = np.nan
    spike = RNG.random(len(df)) < 0.005
    if c == "vibration":        # 振动传感器故障尖峰 10~30 mm/s（超常用量程 8）
        df.loc[spike, c] = RNG.uniform(10, 30, int(spike.sum())).round(3)
    elif c == "bearing_temp":   # 温度传感器故障尖峰 95~180 ℃（超物理量程 90）
        df.loc[spike, c] = RNG.uniform(95, 180, int(spike.sum())).round(1)
    else:                       # 其余列 ×4~9
        df.loc[spike, c] = df.loc[spike, c] * RNG.uniform(4, 9, int(spike.sum()))

out = os.path.join(OUT, "telemetry_7days.csv")
df.to_csv(out, index=False, encoding="utf-8-sig")
print("生成完成：", out)
print(df.groupby("device")[["vibration", "bearing_temp"]].mean().round(2))
print("总行数：", len(df))
