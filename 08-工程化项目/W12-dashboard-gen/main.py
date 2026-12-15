# -*- coding: utf-8 -*-
# W12 大屏JSON生成 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# -*- coding: utf-8 -*-
"""实训12：大屏 JSON 生成 —— 六宫格构造与数据源审计"""

import json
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


HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(os.path.dirname(cfg_path), "_shots"), exist_ok=True)

# %% [markdown]
# ## 任务背景
# 大屏六宫格：拓扑/实时曲线/告警/健康榜/趋势/工单。低代码平台背后是 JSON，
# 本实训程序化生成大屏定义并做"数据源审计"——每个组件必须可追溯。


# %%
def widget(wid: str, title: str, source: str, refresh: int, x: int, y: int, w: int, h: int) -> dict[str, object]:
    return {
        "id": wid,
        "title": title,
        "dataSource": source,
        "bindingStatus": "UNVERIFIED",
        "refreshSec": refresh,
        "layout": {"x": x, "y": y, "w": w, "h": h},
    }


dashboard: dict[str, Any] = {
    "name": "机加车间监控大屏",
    "artifactType": "teaching-dashboard-spec",
    "thingsBoardImportable": False,
    "dataMode": "DECLARED_ONLY",
    "layout": "grid-6",
    "widgets": [
        widget("topology", "车间设备拓扑", "entity:CNC-01/02/03.status", 5, 0, 0, 4, 2),
        widget(
            "rt-curve", "实时遥测曲线", "timeseries:CNC-02.vibration", 5, 4, 0, 4, 2
        ),
        widget("alarm", "告警中心", "alarms:spindle_overheat", 10, 8, 0, 4, 2),
        widget("health", "设备健康榜", "external:health_1h.csv", 60, 0, 2, 4, 2),
        widget("trend", "健康度趋势", "external:health_1h.csv", 300, 4, 2, 4, 2),
        widget(
            "workorder", "待办工单", "api:/api/workorders?status=open", 30, 8, 2, 4, 2
        ),
    ],
}
dashboard["widgets"][1]["plannedOverlay"] = {
    "dataSource": "external:W11/anomalies.csv",
    "bindingStatus": "UNVERIFIED",
    "note": "CNC-02异常标记须按设备ID和时间戳对齐；本脚本不读取或绑定CSV",
}

# %%
print("=== 六宫格组件清单 ===")
for wdg in dashboard["widgets"]:
    print(
        f"  {wdg['id']:<10} {wdg['title']:<10} 数据源={wdg['dataSource']:<38} 刷新={wdg['refreshSec']}s"
    )

# %%
print("\n=== 审计三查 ===")
ok1 = len(dashboard["widgets"]) <= PARAMS["max_widgets"]
print(f"① 组件数 ≤{PARAMS['max_widgets']}：{len(dashboard['widgets'])} -> {'PASS' if ok1 else 'FAIL'}")
ok2 = all(w["dataSource"] and w["bindingStatus"] == "UNVERIFIED" for w in dashboard["widgets"]) and dashboard["widgets"][1]["plannedOverlay"]["bindingStatus"] == "UNVERIFIED"
print(f"② 数据源声明非空且标明未接线：{'PASS' if ok2 else 'FAIL'}")
# @ANS 审计各组件刷新周期是否在 5~600s 合理区间
ok3 = all(
    PARAMS["refresh_min"] <= w["refreshSec"] <= PARAMS["refresh_max"]
    for w in dashboard["widgets"]
)
# @END
print(f"③ 刷新周期声明在{PARAMS['refresh_min']}~{PARAMS['refresh_max']}s：{'PASS' if ok3 else 'FAIL'}")
if not (ok1 and ok2 and ok3):
    raise SystemExit(2)
path = os.path.join(os.path.dirname(cfg_path), "_shots", "dashboard.json")
with open(path, "w", encoding="utf-8") as output:
    json.dump(dashboard, output, ensure_ascii=False, indent=2)
print(f"\n[已导出] {os.path.basename(path)}（教学规格；非 ThingsBoard 可直接导入配置）")
