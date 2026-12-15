# -*- coding: utf-8 -*-
# W05工程入口：8个示例属性预检

# -*- coding: utf-8 -*-
"""实训5：物模型校验器 —— 规范四查（命名/量程/出处/台账分离）"""
import json
import re
import os
# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"), encoding="utf-8") as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]


# %% [markdown]
# ## 任务背景
# 物模型是甲方验收最先检查的文档。本实训实现"规范四查"自动校验：
# ① 标识符命名 ② 量程完整 ③ 阈值出处 ④ 静态台账与动态遥测分离。

# %%
THING_MODEL = {
    "properties": [
        {"id": "spindle_speed", "type": "double", "unit": "rpm", "range": [0, 8000], "static": False},
        {"id": "vibration", "type": "double", "unit": "mm/s", "range": [0, 8],
         "alarm": 2.8, "ref": "教学示例预警线", "static": False},
        {"id": "bearing_temp", "type": "double", "unit": "℃", "range": [30, 90],
         "alarm": 70, "ref": "教学示例阈值，设备依据待核", "static": False},
        {"id": "motor_current", "type": "double", "unit": "A", "range": [0, 30], "static": False},
        {"id": "feed_rate", "type": "double", "unit": "%", "range": [0, 120], "static": False},
        {"id": "status", "type": "string", "static": False},
        {"id": "machine_type", "type": "string", "static": True},
        {"id": "rated_current", "type": "double", "unit": "A", "static": True},
    ],
    "telemetry_keys": ["spindle_speed", "vibration", "bearing_temp", "motor_current", "feed_rate", "status"],
}

# %%
print("=== ① 命名规范（小写下划线） ===")
pat = re.compile(PARAMS["naming_regex"])
#@ANS 用正则校验标识符命名（小写下划线）
bad_name = [p["id"] for p in THING_MODEL["properties"] if not pat.fullmatch(p["id"])]
#@END
print("违规标识符：", bad_name or "无 —— PASS")

print("\n=== ② 量程完整性（动态遥测数值属性必须有 range，静态台账属性除外） ===")
bad_range = [p["id"] for p in THING_MODEL["properties"]
             if p["type"] == "double" and not p.get("static") and "range" not in p]
print("缺量程：", bad_range or "无 —— PASS")

# %%
print("\n=== ③ 报警阈值出处（有 alarm 必须有 ref） ===")
bad_ref = [p["id"] for p in THING_MODEL["properties"] if "alarm" in p and "ref" not in p]
print("无出处阈值：", bad_ref or "无 —— PASS（拍脑袋阈值在验收会被打回）")
teaching_refs = [p["id"] for p in THING_MODEL["properties"]
                 if "alarm" in p and str(p.get("ref", "")).startswith("教学示例")]
print("教学示例阈值（投运前需设备依据）：", teaching_refs or "无")

print("\n=== ④ 静态台账分离（static=True 不得进入时序上报） ===")
mixed = [p["id"] for p in THING_MODEL["properties"]
         if p.get("static") and p["id"] in THING_MODEL["telemetry_keys"]]
print("疑似混入时序的台账：", mixed or "无 —— PASS")

# %%
report = dict(命名=len(bad_name), 量程=len(bad_range), 出处=len(bad_ref), 台账分离=len(mixed))
print("=== 校验汇总 ===")
print(json.dumps(report, ensure_ascii=False))
print("结论：", "四查通过，仅适用于教学评审；投运前须补齐示例阈值的机型、测点和制造商依据" if sum(report.values()) == 0 else "存在问题，整改后复查")
if sum(report.values()):
    raise SystemExit(2)
