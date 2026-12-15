# -*- coding: utf-8 -*-
# DEPRECATED (2026-11-14, G7 round2)：本脚本为一次性修复脚本，其目标已达成且不再维护。
# 挖空/答案标记的处理逻辑已由 build.py 的 hollow()（#@ANS...#@END → TODO(学生)）统一承接；
# kit_a.py / kit_b.py 中的标记已为最终正确形态，重跑本脚本会破坏现有标记。请勿再执行。
"""行级修复 ANS 块缩进：按 hint 定位，重排块内代码行"""
HERE = __import__("os").path.dirname(__import__("os").path.abspath(__file__))

# hint 子串 -> 块内各行目标缩进
FIXES = {
    "用 yaml.safe_load": [8],
    "按工况模型构造主轴转速": [4],
    "按点位表编码还原": [4],
    "实现限幅校验": [4],
    "实现持续判别计数器": [4],
    "量程过滤+时间插值": [0],
    "实现幂等键检查": [8],
    "校验数据源引用的设备": [4],
    "按评分细则累加": [4, 10],
}

for fname in ("kit_a.py", "kit_b.py"):
    p = HERE + "/" + fname
    lines = open(p, encoding="utf-8").read().splitlines()
    out, i, fixed = [], 0, 0
    while i < len(lines):
        ln = lines[i]
        hit = next((k for k in FIXES if k in ln and ln.strip().startswith("#@ANS")), None)
        if hit:
            indents = FIXES[hit]
            out.append(ln)
            i += 1
            body = []
            while i < len(lines) and not lines[i].strip().startswith("#@END"):
                if lines[i].strip():
                    body.append(lines[i].strip())
                i += 1
            if len(body) == len(indents):
                out += [" " * ind + b for b, ind in zip(body, indents)]
                fixed += 1
            else:
                print(f"!! {fname} {hit}: 行数 {len(body)} vs {indents} —— 保持原样")
                out += body
            out.append(lines[i])   # #@END 行
        else:
            out.append(ln)
        i += 1
    open(p, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"{fname}: 修复 {fixed} 块缩进")
