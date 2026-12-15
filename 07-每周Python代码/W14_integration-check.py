# -*- coding: utf-8 -*-
"""实训14：教学接口清单交叉核对；不接触真实设备 Token。"""

from copy import deepcopy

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
datasource = [
    {"widget": "rt-curve", "kind": "telemetry", "device": "CNC-02", "key": "vibration"},
    {
        "widget": "topology",
        "kind": "telemetry",
        "device": "CNC-04",
        "key": "status",
    },  # 教学冲突
    {"widget": "workorder", "kind": "api", "path": "/api/workorders?status=open"},
]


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
