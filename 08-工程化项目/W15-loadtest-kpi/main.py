# -*- coding: utf-8 -*-
# W15 工程入口；本地函数微基准，非平台压测

# -*- coding: utf-8 -*-
"""实训15：合成函数微基准与三流现场验收清单。"""

import math
import random
import statistics
import time
import json
import os

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
with open(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"),
    encoding="utf-8",
) as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]


# %% [markdown]
# ## 任务背景
# 本机合成函数的调用速率，不是MQTT、平台、时序库或工单系统吞吐。
# 现场三流指标必须保留原始数据、时间窗口、版本和签字。


# %%
def read_point(t, rng):
    speed = 3000 + 3000 * abs(math.sin(t / 3.8)) + rng.gauss(0, 250)
    return {
        "spindle_speed": round(speed, 1),
        "vibration": round(1.35 + 0.45 * speed / 8000, 3),
    }


def benchmark_reads(count, repeats):
    if count <= 0 or repeats <= 0:
        raise ValueError("count和repeats必须为正整数")
    samples = []
    for attempt in range(repeats):
        rng = random.Random(42 + attempt)
        for i in range(1000):
            read_point(i, rng)  # 热身不计入计时
        t0 = time.perf_counter()
        for i in range(count):
            read_point(i, rng)
        # @ANS 每轮只计合成函数调用耗时；使用多轮中位数
        elapsed = time.perf_counter() - t0
        # @END
        samples.append(elapsed)
    return statistics.median(samples), samples


N = PARAMS["n_samples"]
REPEATS = PARAMS["repeat_count"]
READ_RATE_NEED = PARAMS["read_rate_need"]  # 3台设备/5秒；每次返回2个遥测值
median_s, samples = benchmark_reads(N, REPEATS)
reads_per_s = N / median_s
print("=== ① 本机合成函数微基准（LOCAL_ONLY） ===")
print(f"调用{N}次×{REPEATS}轮；耗时秒数：{[round(x, 3) for x in samples]}")
print(
    f"中位数调用速率：{reads_per_s:,.0f}次读取/秒；折合{reads_per_s * 2:,.0f}个遥测值/秒"
)
print(
    f"教学输入需求：{READ_RATE_NEED:.1f}次读取/秒，即{READ_RATE_NEED * 2:.1f}个遥测值/秒"
)
print("不计算平台容量余量；该函数不含网络、持久化、并发或端到端延迟。")

# %%
print("\n=== ② 三流 KPI 现场验收清单 ===")
kpi = [
    ("实时流", "遥测刷新≤5s", "W03本地载荷不证明平台刷新"),
    ("实时流", "告警防抖60s", "规则链现场触发与清除待验"),
    ("分析流", "健康榜与脚本同源", "W10离线CSV存在，W12大屏未绑定"),
    ("分析流", "AI标记与曲线同源", "W11离线检测存在，线上精确率待验"),
    ("业务流", "告警→建单<1min", "W13仅本机Mock契约"),
    ("业务流", "闭环率目标100%", "真实工单服务未联调"),
]
for flow, target, evidence in kpi:
    print(f"{flow}｜{target}｜UNVERIFIED｜{evidence}")
print("结论：六项平台KPI均待现场验收；不得以本机函数速率替代平台压测。")
