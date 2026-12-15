# -*- coding: utf-8 -*-
# W14 工程入口；教学清单静态校验，非平台联调

# -*- coding: utf-8 -*-
"""实训14：教学接口清单交叉核对；不接触真实设备 Token。"""

from copy import deepcopy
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
# 使用设备登记表、点位表、数据源清单三件套做本地静态校验。
# 真实凭据只在受控密钥系统中管理；本地 PASS 不代表平台已联调。

# %%
device_table = [
    {"device": "CNC-01", "owner": "接入组"},
    {"device": "CNC-02", "owner": "接入组"},
    {"device": "CNC-03", "owner": "接入组"},
    {"device": "workshop-plc", "owner": "建模组"},
]
point_table = [
    {"device": "CNC-01", "telemetry": ["spindle_speed", "vibration", "bearing_temp"]},
    {"device": "CNC-02", "telemetry": ["spindle_speed", "vibration", "bearing_temp"]},
    {"device": "CNC-03", "telemetry": ["spindle_speed", "vibration", "bearing_temp"]},
    {
        "device": "workshop-plc",
        "telemetry": ["x_position", "spindle_load", "air_pressure"],
    },
]
datasource = PARAMS["datasource"]  # 教学清单；真实平台接线待验


# %%
def validate(devices, points, sources):
    problems = []
    ids = [row["device"] for row in devices]
    if len(ids) != len(set(ids)):
        problems.append("设备登记表存在重复设备 ID")
    registered = set(ids)
    point_map = {}
    for row in points:
        device = row["device"]
        if device in point_map:
            problems.append(f"点位表重复设备：{device}")
        point_map[device] = set(row["telemetry"])
        if device not in registered:
            problems.append(f"点位表未登记设备：{device}")
    for source in sources:
        widget = source["widget"]
        if source["kind"] == "api":
            if source.get("path") != "/api/workorders?status=open":
                problems.append(f"组件 {widget} 的工单 API 契约不匹配")
            continue
        if source["kind"] != "telemetry":
            problems.append(f"组件 {widget} 数据源类型不支持")
            continue
        # @ANS 核对组件设备与遥测键；教学冲突须定位到组件
        device, key = source["device"], source["key"]
        if device not in registered:
            problems.append(f"组件 {widget} 引用未登记设备：{device}")
        elif key not in point_map.get(device, set()):
            problems.append(f"组件 {widget} 的遥测键 {key} 不在 {device} 点位表")
        # @END
    return problems


print("=== 教学清单静态校验 ===")
problems = validate(device_table, point_table, datasource)
for problem in problems:
    print("  [冲突]", problem)
print(
    f"设备 {len(device_table)}｜点位 {len(point_table)}｜数据源 {len(datasource)}｜冲突 {len(problems)}"
)
repaired = deepcopy(datasource)
repaired[1].update(device="CNC-02", key="vibration")
print(
    "修正教学冲突后：",
    "PASS" if not validate(device_table, point_table, repaired) else "FAIL",
)

# %%
print("本地静态校验不证明平台数据绑定；真实联调须按配置和运行证据单独验收。")
