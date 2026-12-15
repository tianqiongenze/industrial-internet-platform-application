# -*- coding: utf-8 -*-
"""W12 · 5学时 · 对映PPT《低代码监控大屏开发》｜对映notebook W12_教师版.ipynb（06-Jupyter实训 同名课次）
实训12：大屏 JSON 生成 —— 六宫格构造与数据源审计"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "_shots"), exist_ok=True)

# %% [markdown]
# ## 任务背景
# 大屏六宫格：拓扑/实时曲线/告警/健康榜/趋势/工单。低代码平台背后是 JSON，
# 本实训程序化生成大屏定义并做"数据源审计"——每个组件必须可追溯。

# %%
def widget(wid, title, source, refresh, x, y, w, h):
    return {"id": wid, "title": title, "dataSource": source, "bindingStatus": "UNVERIFIED",
            "refreshSec": refresh, "layout": {"x": x, "y": y, "w": w, "h": h}}

dashboard = {"name": "机加车间监控大屏", "artifactType": "teaching-dashboard-spec", "thingsBoardImportable": False, "dataMode": "DECLARED_ONLY", "layout": "grid-6",
             "widgets": [
                 widget("topology", "车间设备拓扑", "entity:CNC-01/02/03.status", 5, 0, 0, 4, 2),
                 widget("rt-curve", "实时遥测曲线", "timeseries:CNC-02.vibration", 5, 4, 0, 4, 2),
                 widget("alarm", "告警中心", "alarms:spindle_overheat", 10, 8, 0, 4, 2),
                 widget("health", "设备健康榜", "external:health_1h.csv", 60, 0, 2, 4, 2),
                 widget("trend", "健康度趋势", "external:health_1h.csv", 300, 4, 2, 4, 2),
                 widget("workorder", "待办工单", "api:/api/workorders?status=open", 30, 8, 2, 4, 2),
             ]}
dashboard["widgets"][1]["plannedOverlay"] = {"dataSource": "external:W11/anomalies.csv", "bindingStatus": "UNVERIFIED", "note": "CNC-02异常标记须按设备ID和时间戳对齐；本脚本不读取或绑定CSV"}

# %%
print("=== 六宫格组件清单 ===")
for wdg in dashboard["widgets"]:
    print(f"  {wdg['id']:<10} {wdg['title']:<10} 数据源={wdg['dataSource']:<38} 刷新={wdg['refreshSec']}s")

# %%
print("\n=== 审计三查 ===")
ok1 = len(dashboard["widgets"]) <= 7
print(f"① 组件数 ≤7：{len(dashboard['widgets'])} -> {'PASS' if ok1 else 'FAIL'}")
ok2 = all(w["dataSource"] and w["bindingStatus"] == "UNVERIFIED" for w in dashboard["widgets"]) and dashboard["widgets"][1]["plannedOverlay"]["bindingStatus"] == "UNVERIFIED"
print(f"② 数据源声明非空且标明未接线：{'PASS' if ok2 else 'FAIL'}")
#@ANS 审计各组件刷新周期是否在 5~600s 合理区间
ok3 = all(5 <= w["refreshSec"] <= 600 for w in dashboard["widgets"])
#@END
print(f"③ 刷新周期合理（5~600s）：{'PASS' if ok3 else 'FAIL'}")
path = os.path.join(HERE, "_shots", "dashboard.json")
with open(path, "w", encoding="utf-8") as output:
    json.dump(dashboard, output, ensure_ascii=False, indent=2)
print(f"\n[已导出] {os.path.basename(path)}（教学规格；非 ThingsBoard 可直接导入配置）")
