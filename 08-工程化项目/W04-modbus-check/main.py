# -*- coding: utf-8 -*-
# W04工程入口：仅离线核对

# -*- coding: utf-8 -*-
"""实训4：Modbus 离线点位核对；现场三方一致性须另验。"""
import pandas as pd
import json
import os
# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"), encoding="utf-8") as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]


# %% [markdown]
# ## 任务背景
# 本地模拟六个寄存器值，按点位表还原并核验物理范围。
# 真实 PLC/网关/平台遥测三方一致性须在机房现场另行采证。

# %%
POINT_TABLE = [
    # 地址, 名称, 单位, 编码, 解码后的物理合理范围
    (40001, "X轴位置", "μm", "原值", (0, 32767)),
    (40002, "主轴负载", "%", "原值", (0, 100)),
    (40003, "气源压力", "kPa", "×10", (40, 80)),
    (40004, "冷却液液位", "%", "原值", (0, 100)),
    (40005, "车间温度", "℃", "×10", (18, 32)),
    (40006, "设备运行字", "bit", "bit0=运行", (0, 3)),
]
# 教学样本，不代表终端 A 的真实 pymodbus 从站输出。
RAW = {40001: 11986, 40002: 63, 40003: 641, 40004: 77, 40005: 246, 40006: 0b01}
DIVISOR = PARAMS["scale_divisor"]
if isinstance(DIVISOR, bool) or not isinstance(DIVISOR, (int, float)) or DIVISOR <= 0:
    raise ValueError("scale_divisor须为正数")

# %%
rows = []
for addr, name, unit, enc, rng in POINT_TABLE:
    raw = RAW[addr]
#@ANS 按点位表编码还原物理量（×10 编码除以 10）
    decoded = raw / DIVISOR if enc == "×10" else raw
#@END
    shown = f"{decoded:.1f} {unit}" if enc == "×10" else f"{decoded} {unit}"
    ok = rng[0] <= decoded <= rng[1]
    rows.append({"地址": addr, "名称": name, "寄存器读数": raw, "编码": enc,
                 "还原值": shown, "合理范围": f"{rng[0]}~{rng[1]}", "核对": "PASS" if ok else "FAIL"})
df = pd.DataFrame(rows)
print("=== 六点位离线编码与物理范围核对单 ===")
print(df.to_string(index=False))

# %%
fails = df[df["核对"] == "FAIL"]
print("\n=== 核对结论 ===")
print("离线六点位编码与范围 PASS；真实 PLC/网关/平台三方一致性待现场验收" if fails.empty
      else f"发现 {len(fails)} 处不一致，需排查：\n{fails[['名称', '还原值']].to_string(index=False)}")
print("工程纪律：任何点位变更必须走变更单并同步三方。")
