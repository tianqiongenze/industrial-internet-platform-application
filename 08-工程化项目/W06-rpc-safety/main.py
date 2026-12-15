# -*- coding: utf-8 -*-
# W06工程入口：教学安全规则模拟

# -*- coding: utf-8 -*-
"""实训6：反控安全校验 —— 限幅与角色权限矩阵断言"""
import json
import math
from typing import Any
import argparse
import os
# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--config", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"))
cfg_path = os.path.abspath(parser.parse_args().config)
with open(cfg_path, encoding="utf-8") as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]


# %% [markdown]
# ## 任务背景
# 云端反控 = 高权限动作。下发前必须过两道闸：
# ① 参数限幅（set_feed_override ∈ [0,120]）② 角色权限（停机仅工程师可发）。
# 本实训用断言测试把安全逻辑钉死——测试不过，代码不上线。

# %%
def set_feed_override(rate: object) -> dict[str, Any]:
    """限幅校验：越界直接拒绝"""
#@ANS 实现限幅校验：rate 必须为数字且在 [0,120]
    if isinstance(rate, bool) or not isinstance(rate, (int, float)) or (isinstance(rate, float) and not math.isfinite(rate)) or not (PARAMS["rate_min"] <= rate <= PARAMS["rate_max"]):
#@END
        return {"ack": False, "reason": f"rate out of range [{low},{high}]"}
    return {"ack": True, "rate": rate}

PERMISSION = {  # 角色 -> 允许的服务
    "engineer": {"stop_machine", "set_feed_override", "query_tool_life"},
    "operator": {"set_feed_override", "query_tool_life"},
    "observer": set(),
}

def dispatch(role: str, service: str, params: object = None) -> dict[str, Any]:
    if service not in PERMISSION.get(role, set()):
        return {"ack": False, "reason": f"role {role} denied {service}"}
    if service == "set_feed_override":
        if not isinstance(params, dict) or "rate" not in params:
            return {"ack": False, "reason": "missing rate"}
        return set_feed_override(params["rate"])
    if service == "stop_machine":
        if not isinstance(params, dict) or params.get("confirm") is not True:
            return {"ack": False, "reason": "second confirmation required"}
    return {"ack": True}

# %%
print("=== 限幅测试用例 ===")
low, high = PARAMS["rate_min"], PARAMS["rate_max"]
if not all(type(x) in (float, int) and 0 <= x <= 120 for x in (low, high)) or low > high:
    parser.error("实验边界须满足 0 <= rate_min <= rate_max <= 120")
cases = [(90, low <= 90 <= high), (0, low == 0), (120, high == 120), (low, True), (high, True), (low-1, False), (high+1, False), (200, False), (-5, False), ("90", False), (True, False), (float("nan"), False), (float("inf"), False)]
all_pass = True
for rate, expect in cases:
    got = set_feed_override(rate)["ack"]
    tag = "PASS" if got == expect else "FAIL"
    all_pass &= (got == expect)
    print(f"set_feed_override({rate!r:>6}) -> ack={got} 期望={expect}  {tag}")

# %%
print("\n=== 角色权限矩阵测试 ===")
matrix = [("engineer", "stop_machine", True), ("operator", "stop_machine", False),
          ("observer", "stop_machine", False), ("observer", "query_tool_life", False),
          ("operator", "set_feed_override", True)]
for role, svc, expect in matrix:
    got = dispatch(role, svc, {"rate": low, "confirm": True})["ack"]
    tag = "PASS" if got == expect else "FAIL"
    all_pass &= (got == expect)
    print(f"{role:>9} 调用 {svc:<18} ack={got} 期望={expect}  {tag}")

for bad_params in (None, {}, {"rate": True}, {"rate": float("nan")}):
    got = dispatch("operator", "set_feed_override", bad_params)["ack"]
    all_pass &= not got
    print(f"缺失/非法参数 {bad_params!r} -> ack={got} 期望=False  {'PASS' if not got else 'FAIL'}")
for missing_confirm in (None, {}, {"confirm": False}, {"confirm": 1}):
    got = dispatch("engineer", "stop_machine", missing_confirm)["ack"]
    all_pass &= not got
    print(f"停机缺二次确认 {missing_confirm!r} -> ack={got} 期望=False  {'PASS' if not got else 'FAIL'}")

print("\n=== 汇总 ===")
print("教学模拟校验通过；真实设备上线仍须现场安全验收" if all_pass else "存在 FAIL，禁止上线！")
print("安全三条纪律：权限 · 限幅 · 二次确认；真实反控还需后端挑战令牌、审计与现场联锁")
if not all_pass:
    raise SystemExit(2)
