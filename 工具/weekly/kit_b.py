# -*- coding: utf-8 -*-
"""16 周实训代码库 B（W09~W16）"""

META_B = {
    9: dict(name="数据清洗与降采样", proj="data-cleaning", desc="复现清洗基准线并完成参数敏感性实验"),
    10: dict(name="健康度评分", proj="health-score", desc="三维劣化度加权评分与权重实验"),
    11: dict(name="孤立森林检测", proj="iforest-anomaly", desc="手写孤立森林核心算法并对照 3σ"),
    12: dict(name="大屏JSON生成", proj="dashboard-gen", desc="六宫格大屏 JSON 构造与数据源审计"),
    13: dict(name="工单状态机", proj="workorder-fsm", desc="告警建单幂等与闭环 KPI 状态机测试"),
    14: dict(name="接口一致性校验", proj="integration-check", desc="接口三件套交叉校验与冲突报告"),
    15: dict(name="负载自检与KPI", proj="loadtest-kpi", desc="本地吞吐自测与三流 KPI 自查"),
    16: dict(name="机试自动评分", proj="exam-grader", desc="机试配置项核查评分与成绩单输出"),
}

SCRIPTS_B = {}

SCRIPTS_B[9] = r'''# -*- coding: utf-8 -*-
"""实训9：数据清洗与降采样 —— 复现基准线 + 参数敏感性实验"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "Noto Sans CJK SC", "PingFang SC", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护", "analysis", "output")
os.makedirs(os.path.join(HERE, "_shots"), exist_ok=True)

# %% [markdown]
# ## 任务背景
# 复现课程清洗基准线：30240 行 → 量程过滤 → 时间插值 → 5min 降采样。
# CNC-02 基准：振动缺失103、量程外46；温度缺失96、量程外58；聚合2016行。
# 然后做参数敏感性实验：把振动量程上限 8 → 15，观察尖峰剔除数变化。

# %%
df = pd.read_csv(os.path.join(DATA, "telemetry_7days.csv"), parse_dates=["ts"])
cnc02 = df[df["device"] == "CNC-02"].set_index("ts").copy()
raw = cnc02["vibration"]
n_missing = int(raw.isna().sum())
n_spike = int((raw.notna() & ~raw.between(0, 8)).sum())
temp = cnc02["bearing_temp"]
n_temp_missing = int(temp.isna().sum())
n_temp_spike = int((temp.notna() & ~temp.between(30, 90)).sum())
print(f"基准复现：振动缺失 {n_missing}/103、量程外 {n_spike}/46；温度缺失 {n_temp_missing}/96、量程外 {n_temp_spike}/58")

# %%
VIB_MAX = 8.0     # ← 参数实验：改成 15 再跑一遍，观察差异
#@ANS 量程过滤+时间插值：剔除超量程尖峰并补齐缺失
s = raw.mask(~raw.between(0, VIB_MAX)).interpolate(method="time").ffill().bfill()
#@END
cnc02["vibration_clean"] = s
cnc02["temp_clean"] = temp.mask(~temp.between(30, 90)).interpolate(method="time").ffill().bfill()
agg = cnc02.resample("5min").agg(vib_mean=("vibration_clean", "mean"),
                                 vib_max=("vibration_clean", "max"), temp_mean=("temp_clean", "mean")).dropna()
print(f"清洗参数 VIB_MAX={VIB_MAX}：聚合后 {len(agg)} 行（基准 2016）")
agg.to_csv(os.path.join(HERE, "_shots", "cleaned_5min_w09.csv"), encoding="utf-8-sig")

# %%
fig, ax = plt.subplots(figsize=(10.5, 3.8))
ax.plot(agg.index, agg["vib_mean"], lw=1.0, color="#2563EB", label="5min 均值")
ax.axhline(2.8, color="#EF4444", ls="--", lw=1.2, label="教学示例预警线 2.8 mm/s")
ax.axvspan(pd.Timestamp("2026-11-06 12:00"), pd.Timestamp("2026-11-09"), color="#FEE2E2", alpha=0.5,
           label="退化真值区间")
ax.set_title("CNC-02 清洗聚合全景（注意周六起振动抬升）", fontsize=12, fontweight="bold")
ax.legend(fontsize=9); ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "_shots", "w09_cleaning.png"), dpi=140)
print("[图已保存] w09_cleaning.png")
print("\n参数实验：将 VIB_MAX 改为 15 后记录聚合均值差异；10~15 区间样本可能保留，投运量程须核对传感器与设备依据。")
'''

SCRIPTS_B[10] = r'''# -*- coding: utf-8 -*-
"""实训10：健康度评分 —— 三维劣化度加权 + 权重实验"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "Noto Sans CJK SC", "PingFang SC", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护", "analysis", "output")
os.makedirs(os.path.join(HERE, "_shots"), exist_ok=True)
RATED = {"CNC-01": 22.0, "CNC-02": 18.0, "CNC-03": 22.0}

# %% [markdown]
# ## 任务背景
# 健康度三步法：选维度（振动/温度/负载）→ 定劣化度（从正常中位起算）→ 加权合成。
# 基准：CNC-01 92.7 / CNC-02 35.1 / CNC-03 95.0（近 24h 均值）。

# %%
W = {"vib": 0.45, "temp": 0.35, "load": 0.20}     # ← 权重实验：试 0.70/0.20/0.10
df = pd.read_csv(os.path.join(DATA, "telemetry_7days.csv"), parse_dates=["ts"])
run = df[(df["status"] == "running")].dropna(subset=["vibration", "bearing_temp"])
g = (run.groupby(["device", pd.Grouper(key="ts", freq="1h")])
        .agg(vib=("vibration", "mean"), temp=("bearing_temp", "mean"),
             cur=("motor_current", "mean")).reset_index())
#@ANS 计算振动劣化度：从正常中位 1.6 起算到报警线 2.8
d_vib = ((g["vib"] - 1.6) / (2.8 - 1.6)).clip(0, 1.2)
#@END
d_temp = ((g["temp"] - 58.0) / (70.0 - 58.0)).clip(0, 1.2)
d_load = ((g["cur"] / g["device"].map(RATED) - 0.8) / 0.2).clip(0, 1.2)
g["health_raw"] = (100 * (1 - (W["vib"] * d_vib + W["temp"] * d_temp + W["load"] * d_load)) / 0.98).round(1)
g["health"] = g["health_raw"].clip(0, 100)   # 发布封顶[0,100]（与 analysis/02_health_score 同源，B6）
health_raw = g.pivot(index="ts", columns="device", values="health_raw").dropna(how="all")
health = g.pivot(index="ts", columns="device", values="health").dropna(how="all")

# %%
print("=== 最近 24h 平均健康度 ===")
last = health_raw.iloc[-24:].mean().round(1)   # 基准按未封顶口径（红线 92.7/35.1/95.0）
for m, v in last.items():
    print(f"  {m}: {v}")
print("\n基准对照：92.7 / 35.1 / 95.0（±1 分内为复现成功）")

# %%
fig, ax = plt.subplots(figsize=(10.5, 4.2))
colors = {"CNC-01": "#2563EB", "CNC-02": "#EF4444", "CNC-03": "#10B981"}
for m, c in colors.items():
    ax.plot(health.index, health[m], lw=1.6, label=m, color=c)
ax.axhline(85, ls="--", lw=1.1, color="#94A3B8"); ax.axhline(70, ls="--", lw=1.1, color="#F59E0B")
ax.set_title(f"健康度曲线（权重 {W}）", fontsize=12.5, fontweight="bold")
ax.set_ylim(20, 100); ax.legend(ncol=3, fontsize=10); ax.grid(alpha=0.3)   # 封顶[0,100]，ylim 同步（B6）
fig.tight_layout(); fig.savefig(os.path.join(HERE, "_shots", "w10_health.png"), dpi=140)
print("[图已保存] w10_health.png")
print("\n权重实验提示：把 W 改为 {vib:0.70, temp:0.20, load:0.10}，CNC-02 分数会更低 —— 权重决定结论的灵敏度。")
'''

SCRIPTS_B[11] = r'''# -*- coding: utf-8 -*-
"""实训11：孤立森林检测 —— 手写 iForest 核心 + 对照 3σ"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "Noto Sans CJK SC", "PingFang SC", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护", "analysis", "output")
os.makedirs(os.path.join(HERE, "_shots"), exist_ok=True)
G = 0.5772156649

def c_factor(n):
    if n <= 1:
        return 0.0
    if n == 2:
        return 1.0
    return 2.0 * (np.log(n - 1) + G) - 2.0 * (n - 1) / n

# %% [markdown]
# ## 任务背景
# 手写孤立森林三件套：建树（随机特征+随机切点）、路径长度、森林评分。
# 口诀：离群点「又少又怪，随便切几刀就孤立」→ 路径短 → 分数高。

# %%
class INode:
    __slots__ = ("f", "p", "l", "r", "size")
    def __init__(self, size): self.size = size; self.f = self.p = None; self.l = self.r = None

def build(X, h):
    n = INode(len(X))
    if len(X) <= 1 or h <= 0: return n
    f = np.random.randint(X.shape[1]); lo, hi = X[:, f].min(), X[:, f].max()
    if lo == hi: return n
    p = np.random.uniform(lo, hi); n.f, n.p = f, p
    m = X[:, f] < p; n.l = build(X[m], h - 1); n.r = build(X[~m], h - 1)
    return n

def path_len(x, node, d=0):
    while node.f is not None:
        node, d = (node.l if x[node.f] < node.p else node.r), d + 1
    return d + c_factor(node.size)

# %%
np.random.seed(42)
agg = pd.read_csv(os.path.join(DATA, "cleaned_5min.csv"), parse_dates=["ts"])
run = agg[(agg["vib_mean"] > 1.0) & agg["temp_mean"].between(35, 90)].copy()
X = run[["vib_mean", "temp_mean"]].values
rng = np.random.default_rng(42)
trees = [build(X[rng.choice(len(X), 256, replace=False)], 8) for _ in range(100)]
E = np.array([np.mean([path_len(x, tr) for tr in trees]) for x in X])
#@ANS 计算异常分数 s=2^(-E[h]/c(n))，越接近 1 越异常
score = 2 ** (-E / c_factor(256))
#@END
th = np.quantile(score, 0.97); anom = score > th
truth = (run["ts"] >= "2026-11-06 12:00").values
precision = (anom & truth).sum() / max(anom.sum(), 1)
mu, sd = X[:, 0].mean(), X[:, 0].std()
anom3 = X[:, 0] > mu + 3 * sd

# %%
print(f"稳态样本：{len(X)}｜孤立森林检出 {anom.sum()} 点，精确率 {precision:.0%}（基准 33 点 / 97%）")
precision3 = (anom3 & truth).sum() / max(anom3.sum(), 1)
recall = (anom & truth).sum() / max(truth.sum(), 1)
recall3 = (anom3 & truth).sum() / max(truth.sum(), 1)
print(f"同一教学真值窗口：iForest 精确率 {precision:.1%}、召回率 {recall:.1%}；"
      f"3σ 检出 {anom3.sum()} 点，精确率 {precision3:.1%}、召回率 {recall3:.1%}")
print("两法阈值与输入维度不同；此对照说明本教学数据上的取舍，不证明普遍优越。")

# %%
fig, ax = plt.subplots(figsize=(8.6, 4.6))
ax.scatter(X[~anom, 0], X[~anom, 1], s=8, c="#CBD5E1", label="正常")
ax.scatter(X[anom, 0], X[anom, 1], s=16, c="#EF4444", label="孤立森林·异常")
ax.axvline(2.8, color="#F59E0B", ls="--", lw=1.2, label="固定阈值 2.8")
ax.set_xlabel("5min 振动均值 (mm/s)"); ax.set_ylabel("5min 温度均值 (℃)")
ax.set_title(f"特征空间检测结果（精确率 {precision:.0%}）", fontsize=12, fontweight="bold")
ax.legend(fontsize=9); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "_shots", "w11_iforest.png"), dpi=140)
print("[图已保存] w11_iforest.png")
'''

SCRIPTS_B[12] = r'''# -*- coding: utf-8 -*-
"""实训12：大屏 JSON 生成 —— 六宫格构造与数据源审计"""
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
'''

SCRIPTS_B[13] = r'''# -*- coding: utf-8 -*-
"""实训13：工单状态机 —— 幂等建单与闭环KPI（教学时钟）"""
import time

# %% [markdown]
# ## 任务背景
# 告警→建单→接单→闭环；同一告警幂等，不以修改已完成记录伪造KPI。

# %%
class WorkOrderSystem:
    def __init__(self, clock=None):
        self.orders, self._idempotent = {}, {}
        self._clock = clock if clock is not None else time.time

    def create(self, alarm_id, device, severity):
        if not alarm_id or not device:
            raise ValueError("alarm_id 和 device 不能为空")
        #@ANS 实现幂等键检查：同一告警不得重复建单
        if alarm_id in self._idempotent:
            return {
                "ok": False,
                "reason": "duplicated",
                "orderId": self._idempotent[alarm_id],
            }
        #@END
        oid = f"WO-{len(self.orders) + 1:04d}"
        self.orders[oid] = {
            "device": device,
            "severity": severity,
            "alarm": alarm_id,
            "status": "待接单",
            "created": self._clock(),
        }
        self._idempotent[alarm_id] = oid
        return {"ok": True, "orderId": oid}

    def take(self, oid, team):
        if not team:
            raise ValueError("接单班组不能为空")
        o = self.orders.get(oid)
        if o is None:
            raise KeyError(oid)
        if o["status"] != "待接单":
            raise ValueError(f"非法流转：{o['status']}→处理中")
        o["status"], o["team"] = "处理中", team
        return o

    def close(self, oid):
        o = self.orders.get(oid)
        if o is None:
            raise KeyError(oid)
        if o["status"] != "处理中":
            raise ValueError(f"非法流转：{o['status']}→已闭环")
        closed = self._clock()
        if closed < o["created"]:
            raise ValueError("系统时钟早于建单时间，不能计算闭环时长")
        o["status"], o["closed"] = "已闭环", closed
        return round((o["closed"] - o["created"]) / 60, 1)  # 闭环时长（分钟）


# %%
tick = [1_000_000.0]
sys1 = WorkOrderSystem(clock=lambda: tick[0])
print("=== 幂等与全流程测试 ===")
r1 = sys1.create("ALM-001", "CNC-02", "CRITICAL")
r2 = sys1.create("ALM-001", "CNC-02", "CRITICAL")  # 重复告警
print(f"首次建单：{r1}")
print(f"重复告警：{r2}  -> {'PASS（未重复建单）' if not r2['ok'] else 'FAIL'}")
oid = r1["orderId"]
try:
    sys1.close(oid)
except ValueError as error:
    print(f"未接单拒绝闭环：{error}")
sys1.take(oid, "机加班组A")
tick[0] += 150 * 60  # 可控教学时钟推进2.5小时，不篡改已完成工单记录
mins = sys1.close(oid)
print(f"闭环时长：{mins} 分钟（教学时钟推进2.5小时）")

# %%
print("\n=== KPI 度量 ===")
print(
    f"工单 {oid} 闭环时长：{mins} min（目标 <240min）-> {'PASS' if mins < 240 else 'FAIL'}"
)
print(
    "闭环率 = 已闭环 / 全部 =",
    f"{sum(1 for o in sys1.orders.values() if o['status'] == '已闭环')}/{len(sys1.orders)}",
)
'''

SCRIPTS_B[14] = r'''# -*- coding: utf-8 -*-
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
    {"device": "workshop-plc", "telemetry": ["x_position", "spindle_load", "air_pressure"]},
]
datasource = [
    {"widget": "rt-curve", "kind": "telemetry", "device": "CNC-02", "key": "vibration"},
    {"widget": "topology", "kind": "telemetry", "device": "CNC-04", "key": "status"},  # 教学冲突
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
print(f"设备 {len(device_table)}｜点位 {len(point_table)}｜数据源 {len(datasource)}｜冲突 {len(problems)}")
repaired = deepcopy(datasource)
repaired[1].update(device="CNC-02", key="vibration")
print("修正教学冲突后：", "PASS" if not validate(device_table, point_table, repaired) else "FAIL")

# %%
print("本地静态校验不证明平台数据绑定；真实联调须按配置和运行证据单独验收。")
'''

SCRIPTS_B[15] = r'''# -*- coding: utf-8 -*-
"""实训15：合成函数微基准与三流现场验收清单。"""
import math
import random
import statistics
import time

# %% [markdown]
# ## 任务背景
# 本机合成函数的调用速率，不是MQTT、平台、时序库或工单系统吞吐。
# 现场三流指标必须保留原始数据、时间窗口、版本和签字。

# %%
def read_point(t, rng):
    speed = 3000 + 3000 * abs(math.sin(t / 3.8)) + rng.gauss(0, 250)
    return {"spindle_speed": round(speed, 1), "vibration": round(1.35 + 0.45 * speed / 8000, 3)}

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


N = 200000
REPEATS = 3
READ_RATE_NEED = 0.6  # 3台设备/5秒=0.6次读取/秒；每次返回2个遥测值
median_s, samples = benchmark_reads(N, REPEATS)
reads_per_s = N / median_s
print("=== ① 本机合成函数微基准（LOCAL_ONLY） ===")
print(f"调用{N}次×{REPEATS}轮；耗时秒数：{[round(x, 3) for x in samples]}")
print(f"中位数调用速率：{reads_per_s:,.0f}次读取/秒；折合{reads_per_s * 2:,.0f}个遥测值/秒")
print(f"教学输入需求：{READ_RATE_NEED:.1f}次读取/秒，即{READ_RATE_NEED * 2:.1f}个遥测值/秒")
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
'''

SCRIPTS_B[16] = r'''# -*- coding: utf-8 -*-
"""实训16：按正式A/B卷评分结构计算；人工核验结果须附证据。"""
from decimal import Decimal, ROUND_HALF_UP
import math

# %% [markdown]
# ## 任务背景
# 正式试卷：任务1~4原始90分折算功能60分；规范25分；效率15分。
# 该脚本只计算人工核验后的分数，不连接平台，不自动判断学生操作。

# %%
RUBRIC = [
    ("任务1 设备接入", [("device_created", 8), ("telemetry_3points", 12)]),
    ("任务2 物模型", [("profile_bound", 8), ("attrs_6_with_range", 8), ("static_ok", 4)]),
    ("任务3 告警规则", [("rule_set", 10), ("hysteresis", 8), ("alarm_active_evidence", 7)]),
    ("任务4 曲线组件", [("curve_bound", 12), ("threshold_line", 8), ("naming_ok", 5)]),
]
GRADE_THRESHOLDS = {"excellent": 90, "good": 75, "pass": 60}


def time_score(minutes):
    if not isinstance(minutes, (int, float)) or isinstance(minutes, bool) or not math.isfinite(minutes) or minutes < 0:
        raise ValueError("完成用时须为非负有限分钟数")
    if minutes <= 25:
        return 15
    if minutes <= 30:
        return 13
    if minutes <= 40:
        return 10
    return max(0, 10 - 2 * math.ceil((minutes - 40) / 2))


def grade(submission, thresholds=GRADE_THRESHOLDS):
    if not isinstance(submission, dict):
        raise ValueError("评分输入须为字典")
    if not isinstance(thresholds, dict) or not (0 < thresholds.get("pass", 0) < thresholds.get("good", 0) < thresholds.get("excellent", 0) <= 100):
        raise ValueError("评级阈值须递增且不超过100")
    if submission.get("mode") not in {"DEMO", "MANUAL_VERIFIED"}:
        raise ValueError("须标明DEMO或MANUAL_VERIFIED模式")
    if not isinstance(submission.get("engineering_score"), int) or isinstance(submission["engineering_score"], bool) or not 0 <= submission["engineering_score"] <= 25:
        raise ValueError("工程规范须由教师按正式细则核定0~25分")
    for field in ("core_link_confirmed", "redline"):
        if not isinstance(submission.get(field), bool):
            raise ValueError(f"{field}须由教师明确核定")
    checks, evidence = submission.get("checks"), submission.get("evidence")
    if not isinstance(checks, dict) or not isinstance(evidence, dict):
        raise ValueError("功能检查与证据须为字典")
    expected = {key for _, items in RUBRIC for key, _ in items}
    if set(checks) != expected or set(evidence) != expected:
        raise ValueError("11项功能检查与证据编号须完整且不能多列")
    if any(value not in {"PASS", "FAIL"} for value in checks.values()):
        raise ValueError("每项检查须为PASS或FAIL")
    if any(not isinstance(value, str) or not value.strip() for value in evidence.values()):
        raise ValueError("每项检查须有证据编号")
    if any(not isinstance(submission.get(field), str) or not submission[field].strip() for field in ("engineering_evidence", "time_evidence")):
        raise ValueError("规范与完成用时须有证据编号")
    if submission["redline"] and (not isinstance(submission.get("redline_evidence"), str) or not submission["redline_evidence"].strip()):
        raise ValueError("红线清零须有监考证据编号")
    if submission["mode"] == "MANUAL_VERIFIED" and any(value.startswith("DEMO-") for value in (*evidence.values(), submission["engineering_evidence"], submission["time_evidence"])):
        raise ValueError("真实评分不能沿用DEMO证据编号")
    detail = []
    # @ANS 按正式细则：失败项扣该项50%，90分原始功能项折算为60分
    function_half = sum(weight * (2 if checks[key] == "PASS" else 1) for _, items in RUBRIC for key, weight in items)
    function_score = int((Decimal(function_half) * 60 / 180).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    # @END
    for task, items in RUBRIC:
        detail.append((task, sum(weight * (1 if checks[key] == "PASS" else 0.5) for key, weight in items)))
    efficiency = time_score(submission["minutes"])
    raw_total = function_score + submission["engineering_score"] + efficiency
    reason = "正常"
    if submission["redline"]:
        total, reason = 0, "红线清零"
    elif not submission["core_link_confirmed"] or any(checks[key] == "FAIL" for key in ("device_created", "telemetry_3points", "rule_set", "alarm_active_evidence")):
        total, reason = min(raw_total, thresholds["pass"] - 1), "核心链路未通过：总评不及格"
    else:
        total = raw_total
    label = "优" if total >= thresholds["excellent"] else "良" if total >= thresholds["good"] else "及格" if total >= thresholds["pass"] else "不及格"
    return {"total": total, "raw_total": raw_total, "function": function_score,
            "engineering": submission["engineering_score"], "time": efficiency,
            "label": label, "reason": reason, "detail": detail, "mode": submission["mode"]}


checks = {key: "PASS" for _, items in RUBRIC for key, _ in items}
checks["attrs_6_with_range"] = "FAIL"
submission = {"mode": "DEMO", "student": "教学样例-非真实考生", "checks": checks,
              "evidence": {key: f"DEMO-{key}" for key in checks},
              "engineering_score": 22, "engineering_evidence": "DEMO-规范核定",
              "minutes": 35, "time_evidence": "DEMO-录屏计时",
              "core_link_confirmed": True, "redline": False}

# %%
result = grade(submission)
print("=== 教学样例评分计算（DEMO，非真实考生成绩） ===")
print(f"功能{result['function']}/60｜规范{result['engineering']}/25｜时间{result['time']}/15")
print(f"原始总分{result['raw_total']}；规则后总分{result['total']}/100；{result['label']}；{result['reason']}")
print("11项功能及规范/计时的证据编号均为DEMO；真实评分须教师核验平台、录屏和日志。")
'''
