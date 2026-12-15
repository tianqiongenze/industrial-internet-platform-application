# -*- coding: utf-8 -*-
# DEPRECATED (2026-11-14, G7 round2)：本脚本为一次性修复脚本，其目标已达成且不再维护。
# 挖空/答案标记的处理逻辑已由 build.py 的 hollow()（#@ANS...#@END → TODO(学生)）统一承接；
# kit_a.py / kit_b.py 中的标记已为最终正确形态，重跑本脚本会破坏现有标记。请勿再执行。
"""修复 ANS 块内的缩进破坏：按每周上下文恢复正确缩进"""
import re

HERE = __import__("os").path.dirname(__import__("os").path.abspath(__file__))

# (文件, ANS提示前缀, 目标缩进列表)  —— 列表对应块内非空代码行
FIXES = [
    ("kit_a.py", "用 yaml.safe_load", [8]),
    ("kit_a.py", "按工况模型构造主轴转速", [4]),
    ("kit_a.py", "按点位表编码还原", [4]),
    ("kit_a.py", "实现限幅校验", [4]),
    ("kit_a.py", "实现持续判别计数器", [4]),
    ("kit_b.py", "量程过滤+时间插值", [0]),
    ("kit_b.py", "实现幂等键检查", [8]),
    ("kit_b.py", "校验数据源引用的设备", [4]),
    ("kit_b.py", "按评分细则累加", [4, 10]),
]

for fname, hint, indents in FIXES:
    p = HERE + "/" + fname
    s = open(p, encoding="utf-8").read()
    m = re.search(r"^([ \t]*)#@ANS " + re.escape(hint) + r"\n(.*?)^([ \t]*)#@END[ \t]*\n",
                  s, re.M | re.S)
    if not m:
        print("!! 未找到块：", fname, hint); continue
    body_lines = [l for l in m.group(2).splitlines() if l.strip()]
    if len(body_lines) != len(indents):
        print(f"!! 行数不匹配 {fname} {hint}: {len(body_lines)} vs {indents} -> 原文 {m.group(2)[:60]!r}")
        continue
    new_block = (m.group(1) + "#@ANS " + hint + "\n"
                 + "\n".join(" " * i + l.strip() for l, i in zip(body_lines, indents)) + "\n"
                 + m.group(1) + "#@END\n")
    s = s[:m.start()] + new_block + s[m.end():]
    open(p, "w", encoding="utf-8").write(s)
    print(f"OK {fname} {hint} -> 缩进 {indents}")
