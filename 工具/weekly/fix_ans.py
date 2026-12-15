# -*- coding: utf-8 -*-
# DEPRECATED (2026-11-14, G7 round2)：本脚本为一次性修复脚本，其目标已达成且不再维护。
# 挖空/答案标记的处理逻辑已由 build.py 的 hollow()（#@ANS...#@END → TODO(学生)）统一承接；
# kit_a.py / kit_b.py 中的标记已为最终正确形态，重跑本脚本会破坏现有标记。请勿再执行。
"""修复挖空标记：清理旧标记 → 按正确缩进重插 → 修 hollow 匹配"""

import re
from collections import defaultdict

HERE = __import__("os").path.dirname(__import__("os").path.abspath(__file__))

# ---------- 1. 清理旧标记 ----------
for fname in ("kit_a.py", "kit_b.py"):
    p = HERE + "/" + fname
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"[ \t]*#@ANS .*\n", "", s)
    s = re.sub(r"[ \t]*#@END[ \t]*\n", "", s)
    open(p, "w", encoding="utf-8").write(s)
print("1. 旧标记已清理")

# ---------- 2. 正确重插 ----------
PATCHES = [
    ("kit_a.py", "cfg = yaml.safe_load(f)", "用 yaml.safe_load 解析 compose 配置"),
    (
        "kit_a.py",
        'free_gb = __import__("shutil").disk_usage("/").free / 1024**3',
        "用 shutil.disk_usage 统计根分区空闲容量",
    ),
    (
        "kit_a.py",
        "speed = 3000 + 3000 * abs(math.sin(t / 3.8)) + random.gauss(0, 250)",
        "按工况模型构造主轴转速（sin 波动+高斯噪声）",
    ),
    (
        "kit_a.py",
        'ok_topic = re.fullmatch(r"v1/devices/me/telemetry", TOPIC) is not None',
        "用正则校验 MQTT 主题格式",
    ),
    (
        "kit_a.py",
        'decoded = raw / 10 if enc == "×10" else raw',
        "按点位表编码还原物理量（×10 编码除以 10）",
    ),
    (
        "kit_a.py",
        'bad_name = [p["id"] for p in THING_MODEL["properties"] if not pat.fullmatch(p["id"])]',
        "用正则校验标识符命名（小写下划线）",
    ),
    (
        "kit_a.py",
        "if not isinstance(rate, (int, float)) or not (0 <= rate <= 120):",
        "实现限幅校验：rate 必须为数字且在 [0,120]",
    ),
    (
        "kit_a.py",
        "cnt = cnt + 1 if v >= TRIG else 0",
        "实现持续判别计数器：连续越限 ≥12 点（60s）才触发",
    ),
    (
        "kit_a.py",
        'cols = re.findall(r"^\\s*(\\w+)\\s", m.group(1), re.M) if m else []',
        "用正则从 DDL 提取超级表列名",
    ),
    (
        "kit_b.py",
        's = raw.mask(~raw.between(0, VIB_MAX)).interpolate(method="time").ffill().bfill()',
        "量程过滤+时间插值：剔除超量程尖峰并补齐缺失",
    ),
    (
        "kit_b.py",
        'd_vib = ((g["vib"] - 1.6) / (2.8 - 1.6)).clip(0, 1.2)',
        "计算振动劣化度：从正常中位 1.6 起算到报警线 2.8",
    ),
    (
        "kit_b.py",
        "score = 2 ** (-E / c_factor(256))",
        "计算异常分数 s=2^(-E[h]/c(n))，越接近 1 越异常",
    ),
    (
        "kit_b.py",
        'ok3 = all(5 <= w["refreshSec"] <= 600 for w in dashboard["widgets"])',
        "审计各组件刷新周期是否在 5~600s 合理区间",
    ),
    (
        "kit_b.py",
        "if alarm_id in self._idempotent:",
        "实现幂等键检查：同一告警不得重复建单",
    ),
    (
        "kit_b.py",
        'if d["device"] not in tokens:',
        "校验数据源引用的设备是否已在 Token 表注册",
    ),
    ("kit_b.py", "dt = time.perf_counter() - t0", "计时统计 N 次读点耗时，换算吞吐量"),
    (
        "kit_b.py",
        'got = sum(full * w // sum(x[1] for x in items) for k, w in [(k, w) for k, w in items]\n                  if submission["checks"].get(k))',
        "按评分细则累加各验收点得分",
    ),
]
by_file = defaultdict(list)
for fname, anchor, hint in PATCHES:
    by_file[fname].append((anchor, hint))

for fname, items in by_file.items():
    p = HERE + "/" + fname
    s = open(p, encoding="utf-8").read()
    done = 0
    for anchor, hint in items:
        idx = s.find(anchor)
        if idx < 0:
            print("  !! 未找到锚点:", fname, anchor[:40])
            continue
        line_start = s.rfind("\n", 0, idx) + 1
        end_idx = idx + len(anchor)
        indent = re.match(r"[ \t]*", s[line_start:]).group(0)
        block = (
            indent
            + "#@ANS "
            + hint
            + "\n"
            + s[line_start:end_idx]
            + "\n"
            + indent
            + "#@END"
        )
        s = s[:line_start] + block + s[end_idx:]
        done += 1
    open(p, "w", encoding="utf-8").write(s)
    print(f"2. {fname}: 正确插入 {done} 处挖空标记")

# ---------- 3. 修 hollow 缩进匹配 ----------
pb = HERE + "/build.py"
b = open(pb, encoding="utf-8").read()
b = b.replace(
    'm = re.match(r"#@ANS\\s*(.*)", lines[i])',
    'm = re.match(r"\\s*#@ANS\\s*(.*)", lines[i])',
)
b = b.replace(
    'while i < len(lines) and not lines[i].startswith("#@END"):',
    'while i < len(lines) and not re.match(r"\\s*#@END", lines[i]):',
)
open(pb, "w", encoding="utf-8").write(b)
print("3. hollow 缩进匹配已修")
