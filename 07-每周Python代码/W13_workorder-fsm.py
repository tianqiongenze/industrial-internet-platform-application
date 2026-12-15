# -*- coding: utf-8 -*-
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
