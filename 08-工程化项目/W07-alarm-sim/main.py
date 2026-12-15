# -*- coding: utf-8 -*-
# W07工程入口：离线告警状态机仿真

# -*- coding: utf-8 -*-
"""实训7：告警逻辑仿真 —— 持续判别 + 迟滞清除的状态机"""

import os
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.dates import date2num
from collections.abc import Callable
from datetime import datetime
import json

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
with open(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"),
    encoding="utf-8",
) as _cfg_f:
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

# %% [markdown]
# ## 任务背景
# 告警防抖三要素：① 持续 60s 才触发（12 个间隔 × 5s）② 迟滞 5℃ 才清除
# ③ 量程前置过滤。本实训用合成序列覆盖三个教学点，画出告警三态时间线。

# %%
np.random.seed(7)
t = pd.date_range("2026-11-09 10:00:00", periods=300, freq="5s")
temp = 55 + np.random.normal(0, 0.8, 300)
temp[20] = 999  # 量程外故障读数，前置过滤
temp[40:51] = (
    71.5  # TC-01 防抖：越限 71.5℃ 共 11 点(首末相隔50s<60s)后边界内回落，回落即重置计时（覆盖防抖分支，不应触发）
)
temp[120:200] = 72 + np.random.normal(0, 0.5, 80)  # 持续超限 —— 应触发
temp[200:] = 63.5  # 回落低于迟滞线 —— 应清除
s = pd.Series(temp, index=t, name="bearing_temp")

TRIG, HOLD, CLEAR, CLEAR_HOLD = (
    PARAMS["trig"],
    PARAMS["hold"],
    PARAMS["clear"],
    PARAMS["clear_hold"],
)  # 70℃ / 12间隔=60s / 65℃ / 60间隔=5min（config.json）
start = previous = None
events = []
state = "normal"
filtered = 0
for ts, v in s.items():
    if not isinstance(ts, pd.Timestamp):
        raise TypeError("需要时间戳索引")
    if previous is not None and ts - previous != pd.Timedelta(seconds=5):
        start = None
    previous = ts
    if not 30 <= v <= 90:
        filtered += 1
        start = None
        continue
    active = v >= TRIG if state == "normal" else v < CLEAR
    if not active:
        start = None
        continue
    if start is None:
        start = ts
    #@ANS 按首末时间戳之差判定是否达到触发或清除时长
    duration = HOLD if state == "normal" else CLEAR_HOLD
    if ts - start >= pd.Timedelta(seconds=5 * duration):
        events.append((ts, "TRIGGER" if state == "normal" else "CLEAR"))
        state = "alarm" if state == "normal" else "normal"
        start = None
    #@END

# %%
print("=== 告警事件时间线 ===")
for ts, ev in events:
    print(f"{ts}  {ev}")
trig = [e for e in events if e[1] == "TRIGGER"]
print(
    f"\n防抖验证：索引40至50 71.5℃ 越限 11 点(首末相隔50s<60s)边界内回落未触发 -> {'PASS' if not any(e[1] == 'TRIGGER' and e[0] < t[60] for e in trig) else 'FAIL'}"
)
print(
    f"触发验证：持续超限段触发 {len(trig)} 次 -> {'PASS' if len(trig) >= 1 else 'FAIL'}"
)
clears = [e for e in events if e[1] == "CLEAR"]
checks = [
    not any(e[0] < t[60] for e in trig),
    len(trig) == 1 and trig[0][0] == t[120 + HOLD],
    len(clears) == 1,
    clears[0][0] == t[200 + CLEAR_HOLD] if clears else False,
    filtered == 1,
]
print(
    f"迟滞清除验证：持续低于{CLEAR}℃ 满{CLEAR_HOLD * 5}秒后清除 {len(clears)} 次 -> {'PASS' if checks[2] and checks[3] else 'FAIL'}"
)
print(f"量程前置过滤：{filtered}个无效读数 -> {'PASS' if checks[4] else 'FAIL'}")
if not all(checks):
    raise SystemExit(2)

# %%
fig, ax = plt.subplots(figsize=(10.5, 4.2))
ax.plot(
    s.index,
    s.where(s.between(30, 90)).to_numpy(),
    lw=1.2,
    color="#2563EB",
    label="轴承温度（5s 采样；量程外剔除）",
)
ax.axhline(TRIG, color="#EF4444", ls="--", lw=1.2, label=f"触发线 {TRIG}℃")
ax.axhline(CLEAR, color="#F59E0B", ls="--", lw=1.2, label=f"迟滞清除线 {CLEAR}℃")
for ts, ev in events:
    convert_date: Callable[[datetime], float] = date2num
    x = convert_date(ts.to_pydatetime())
    y = 76 if ev == "TRIGGER" else 75
    ax.axvline(x, color="#EF4444" if ev == "TRIGGER" else "#10B981", lw=1.6)
    ax.text(
        x,
        y,
        ev,
        fontsize=9,
        ha="center",
        color="#EF4444" if ev == "TRIGGER" else "#047857",
        fontweight="bold",
    )
ax.set_ylim(48, 80)
ax.set_ylabel("℃")
ax.set_title(
    "告警状态机仿真：防抖 / 触发 / 迟滞清除 三态验证", fontsize=12.5, fontweight="bold"
)
ax.legend(fontsize=9, loc="lower right")
ax.grid(alpha=0.3)
fig.tight_layout()
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_shots"), exist_ok=True)
fig.savefig(
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "_shots", "w07_alarm_sim.png"
    ),
    dpi=140,
)
print("\n[图已保存] w07_alarm_sim.png")
