# -*- coding: utf-8 -*-
# W03 MQTT载荷自测 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 参数由 config.json 驱动。

# -*- coding: utf-8 -*-
"""实训3：MQTT 载荷自测 —— 可复现的离线教学近似，非真实平台发布。"""

import os
import json
import re
import math
import random
import pandas as pd

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
with open(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"),
    encoding="utf-8",
) as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]


# %% [markdown]
# ## 任务背景
# 真实联调前先在代码层自测：模拟器每 5 秒产出一条遥测，载荷是否合规？
# 本实训构造 10 个采样点，做两类校验：① 主题格式 ② JSON 必备键。
# 公式参考实时模拟器，但昼夜工况、机型负载和退化爬升已简化；平台侧联调须另行采证。

# %%
TOPIC = PARAMS["topic"]
N_SAMPLES = PARAMS["n_samples"]
DEGRADE = PARAMS["degrade"]
SEED = PARAMS["seed"]


def read_point(t, running=True, degrade=0.0, rng=None):
    """教学近似工况；固定随机种子由调用方设置。"""
    rng = rng or random.Random(SEED)
    if not running:
        return {
            "spindle_speed": 0,
            "vibration": 0.12,
            "bearing_temp": 36.0,
            "motor_current": 0.3,
            "feed_rate": 0,
            "status": "idle",
        }
    # @ANS 按工况模型构造主轴转速（sin 波动+高斯噪声）
    speed = 3000 + 3000 * abs(math.sin(t / 3.8)) + rng.gauss(0, 250)
    # @END
    return {
        "spindle_speed": round(speed, 1),
        "vibration": round(
            1.35 + 0.45 * speed / 8000 + rng.gauss(0, 0.12) + 1.3 * degrade, 3
        ),
        "bearing_temp": round(
            42 + 24 * speed / 8000 + rng.gauss(0, 1.2) + 12 * degrade, 1
        ),
        "motor_current": round(
            22 * (0.45 + 0.35 * speed / 8000) + rng.gauss(0, 0.5), 2
        ),
        "feed_rate": round(80 + rng.gauss(0, 8), 1),
        "status": "running",
    }


# %%
if isinstance(N_SAMPLES, bool) or not isinstance(N_SAMPLES, int) or N_SAMPLES < 1:
    raise ValueError("采样点数必须为正整数")
if isinstance(SEED, bool) or not isinstance(SEED, int):
    raise ValueError("随机种子必须为整数")
if (
    isinstance(DEGRADE, bool)
    or not isinstance(DEGRADE, (int, float))
    or not math.isfinite(DEGRADE)
    or not 0 <= DEGRADE <= 1
):
    raise ValueError("教学退化系数必须在0到1之间")
rng = random.Random(SEED)
rows = []
for i in range(N_SAMPLES):
    p = read_point(t=i, running=i % 7 != 3, degrade=DEGRADE, rng=rng)
    p["ts"] = 1731400000000 + i * 5000
    rows.append(p)
df = pd.DataFrame(rows)
print(f"=== {len(rows)} 个教学采样点（seed={SEED}） ===")
print(
    df[["spindle_speed", "vibration", "bearing_temp", "status"]]
    .round(2)
    .to_string(index=False)
)
print(
    "\n振动统计：mean=%.3f  max=%.3f（合成值）"
    % (df["vibration"].mean(), df["vibration"].max())
)

# %%
print("=== 协议校验 ===")
# @ANS 用正则校验 MQTT 主题格式
ok_topic = re.fullmatch(r"v1/devices/me/telemetry", TOPIC) is not None
# @END
print(f"① 主题格式 {TOPIC} -> {'PASS' if ok_topic else 'FAIL'}")
MUST_KEYS = {
    "spindle_speed",
    "vibration",
    "bearing_temp",
    "motor_current",
    "feed_rate",
    "status",
}
bad = []
for i, p in enumerate(rows):
    payload = json.dumps(p)  # 候选MQTT载荷，未实际发布
    back = json.loads(payload)
    if not MUST_KEYS <= back.keys():
        bad.append(i)
print(
    f"② JSON 必备键（{len(rows)} 条）-> {'PASS（0 缺键）' if not bad else 'FAIL ' + str(bad)}"
)
print(f"③ 载荷示例：{json.dumps(rows[0])[:88]}...")
print(
    "\n结论："
    + ("离线载荷结构自测PASS" if ok_topic and not bad else "离线载荷结构自测FAIL")
    + "；真实 MQTT 发布、Token、QoS 与平台接收须在机房逐项验收。"
)
if not ok_topic or bad:
    raise SystemExit(2)
