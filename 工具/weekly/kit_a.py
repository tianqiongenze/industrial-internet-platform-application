# -*- coding: utf-8 -*-
"""16 周实训代码库 A（W01~W08）：脚本全文含 jupytext 分隔符与挖空标记
标记约定：
  # %% [markdown]  /  # %%   —— notebook 单元切分
"""

META_A = {
    1: dict(name="平台调研数据比对", proj="platform-survey", desc="用数据方法完成平台选型调研，产出三维评分对比图"),
    2: dict(name="平台部署预检", proj="deploy-preflight", desc="docker-compose 静态校验 + 磁盘/端口预检，输出部署前报告"),
    3: dict(name="MQTT载荷自测", proj="mqtt-onboard", desc="机床遥测载荷构造与协议校验（主题/JSON/采样统计）"),
    4: dict(name="Modbus点位核对", proj="modbus-check", desc="本地寄存器解码、×10还原及物理范围核对；现场三方一致性待验"),
    5: dict(name="物模型校验器", proj="thing-model-validator", desc="物模型 JSON 规范校验：命名/量程/阈值出处/台账分离"),
    6: dict(name="反控安全校验", proj="rpc-safety", desc="RPC 限幅与角色权限矩阵测试，安全红线断言"),
    7: dict(name="告警逻辑仿真", proj="alarm-sim", desc="持续判别+迟滞清除的状态机仿真与三态时间线"),
    8: dict(name="时序SQL工坊", proj="ts-sql-workshop", desc="DDL 校验 + SQLite 教学代理完成降采样/聚合/超限三查询"),
}

SCRIPTS_A = {}

SCRIPTS_A[1] = r'''# -*- coding: utf-8 -*-
"""实训1：平台调研数据比对 —— 用数据方法完成工业互联网平台选型"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "Noto Sans CJK SC", "PingFang SC", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_shots")
os.makedirs(OUT, exist_ok=True)

# %% [markdown]
# ## 任务背景
# 启明智造需要选择工业互联网平台技术路线。作为平台实施工程师，
# 你要完成主流平台三维评分（功能 / 成本 / 开放性），用数据支撑选型决策。
# 验收标准：① 评分表合理（权重和为 1）② 排序结论明确 ③ 对比图已保存。

# %%
# 三家候选平台的课堂示例评分（1~5 分制，不是厂商实测或采购结论）
raw = pd.DataFrame({
    "平台": ["ThingsBoard 社区版", "华为云 IoT", "某商业教学套件"],
    "功能评分": [4.5, 4.8, 3.5],
    "成本评分": [5.0, 3.0, 2.0],      # 越高越便宜
    "开放性评分": [5.0, 3.5, 2.5],
})
print("=== 课堂示例评分（5 分制） ===")
print(raw.to_string(index=False))

# %%
#@ANS 设定三维评分权重（功能/成本/开放性），并断言权重和为 1
W = {"功能评分": 0.4, "成本评分": 0.3, "开放性评分": 0.3}
assert abs(sum(W.values()) - 1) < 1e-9, "权重和必须为 1"
#@END
#@ANS 按权重加权合成综合得分（向量化：评分矩阵 × 权重 Series 后按行求和，保留两位小数）
raw["综合得分"] = (raw[list(W)].astype(float) * pd.Series(W)).sum(axis=1).round(2)
#@END
rank = raw.sort_values("综合得分", ascending=False).reset_index(drop=True)
print("\n=== 加权评分排序 ===")
print(rank[["平台", "综合得分"]].to_string(index=False))
winner = rank.iloc[0]
runner_up = rank.iloc[1]
print(f"推荐（课堂示例）：{winner['平台']}，{winner['综合得分']:.2f} 分，领先第二名 {winner['综合得分'] - runner_up['综合得分']:.2f} 分")
print("选型边界：示例评分非厂商实测；实际选型须复核报价、许可、数据主权和现场兼容性。")

# %%
# 三维对比条形图
fig, ax = plt.subplots(figsize=(8.6, 4.2))
x = range(len(raw)); w = 0.24
for i, col in enumerate(["功能评分", "成本评分", "开放性评分"]):
    ax.bar([xi + (i - 1) * w for xi in x], raw[col], w, label=col)
ax.set_xticks(list(x)); ax.set_xticklabels(raw["平台"], fontsize=10)
ax.set_ylim(0, 5.5); ax.set_ylabel("得分（5 分制）")
ax.set_title("工业互联网平台选型三维对比", fontsize=12.5, fontweight="bold")
fig.text(0.5, 0.01, "课堂示例评分｜非厂商实测或采购结论", ha="center", fontsize=9, color="#475569")
ax.legend(fontsize=9); ax.grid(axis="y", alpha=0.3)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(os.path.join(OUT, "w01_platform_rank.png"), dpi=140)
print("\n[图已保存] w01_platform_rank.png")

# %% [markdown]
# ## 自检与结论
# - 结论模板：推荐 ______，理由是 ______（用上表的数字说话）
# - 思考：如果甲方最在乎"数据自主可控"，权重该怎么改？
'''

SCRIPTS_A[2] = r'''# -*- coding: utf-8 -*-
"""实训2：平台部署预检 —— compose 静态检查 + 磁盘/端口自检"""
import os, socket, shutil, subprocess
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护"))

# %% [markdown]
# ## 任务背景
# 平台部署前先完成预检，并记录不能由静态检查证明的现场条件。
# 先完成三项预检：compose 文件合法性、磁盘容量、端口占用。
# 验收标准：三项检查全部输出 PASS（或给出明确整改建议）。

# %%
compose_path = os.path.join(ROOT, "docker-compose.yml")
print("=== ① docker-compose.yml 静态校验 ===")
results = []
try:
    with open(compose_path, encoding="utf-8") as f:
#@ANS 用 yaml.safe_load 解析 compose 配置
        cfg = yaml.safe_load(f)
#@END
    if not isinstance(cfg, dict) or not isinstance(cfg.get("services"), dict):
        raise ValueError("compose 缺少 services 映射")
    svcs = cfg["services"]
    must = {"thingsboard", "tdengine"}
    ok1 = must <= set(svcs)
    print(f"服务定义：{sorted(svcs)} -> {'PASS' if ok1 else 'FAIL（缺少 ' + str(must - set(svcs)) + '）'}")
    results.append(("compose 服务定义", ok1))
    tb_ports = {str(p).rsplit(":", 2)[-2] if ":" in str(p) else str(p) for p in svcs.get("thingsboard", {}).get("ports", [])}
    ok2 = {"8080", "1883"} <= tb_ports
    print(f"ThingsBoard 端口映射（8080/1883）：{sorted(tb_ports)} -> {'PASS' if ok2 else 'FAIL'}")
    results.append(("端口映射", ok2))
    declared = cfg.get("volumes", {})
    tb_vols = svcs.get("thingsboard", {}).get("volumes", [])
    td_vols = svcs.get("tdengine", {}).get("volumes", [])
    ok3 = isinstance(declared, dict) and all((name in declared and any(str(v).startswith(name + ":") for v in mounts)) for name, mounts in (("thingsboard-data", tb_vols), ("tdengine-data", td_vols)))
    print(f"双服务数据卷声明与挂载：{'PASS' if ok3 else 'FAIL（核对 thingsboard-data / tdengine-data）'}")
    results.append(("双服务数据卷", ok3))
    compose_cli = shutil.which("docker-compose")
    if compose_cli:
        check = subprocess.run([compose_cli, "-f", compose_path, "config", "-q"], capture_output=True, text=True, timeout=20)
        print(f"Compose 原生配置校验：{'PASS' if check.returncode == 0 else 'FAIL（' + check.stderr.strip()[:160] + '）'}")
        results.append(("Compose 原生配置", check.returncode == 0))
    else:
        print("Compose 原生配置校验：待验（本机无 docker-compose 命令）")
        results.append(("Compose 原生配置", None))
except Exception as e:
    print("compose 解析失败：", e); results.append(("compose 解析", False))

# %%
print("\n=== ② 磁盘容量预检（要求 ≥ 20GB 空闲） ===")
#@ANS 用 shutil.disk_usage 统计根分区空闲容量
free_gb = shutil.disk_usage(ROOT).free / 1024**3
#@END
disk_ok = free_gb >= 20
print(f"工程目录所在文件系统空闲：{free_gb:.1f} GB -> {'PASS' if disk_ok else 'FAIL（请清理磁盘或改用降配方案）'}；Docker数据卷实际所在磁盘须另核")
results.append(("磁盘容量", disk_ok))

# %%
print("\n=== ③ 端口占用预检（8080/1883/6041 应可用） ===")
for port in (8080, 1883, 6041):
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", port)); verdict = "PASS（可绑定）"; ok = True
    except OSError:
        verdict = "WARN（已被占用：若为本方案容器则正常，否则需改映射）"; ok = None
    finally:
        s.close()
    print(f"port {port}: {verdict}")
    results.append((f"端口 {port}", ok))

# %%
print("\n=== 预检汇总 ===")
hard = [name for name, ok in results if ok is False]
uncertain = [name for name, ok in results if ok is None]
print("硬性 FAIL 项：", hard or "无")
print("待人工核对项：", uncertain or "无")
print("结论：", "FAIL（先整改）" if hard else "REVIEW（先核对待验项与Docker数据卷磁盘，再决定部署）" if uncertain else "静态预检PASS（仍须核对Docker数据卷磁盘及部署后健康状态）")
if hard:
    raise SystemExit(2)
if uncertain:
    raise SystemExit(3)
'''

SCRIPTS_A[3] = r'''# -*- coding: utf-8 -*-
"""实训3：MQTT 载荷自测 —— 可复现的离线教学近似，非真实平台发布。"""
import os, json, re, math, random
import pandas as pd

# %% [markdown]
# ## 任务背景
# 真实联调前先在代码层自测：模拟器每 5 秒产出一条遥测，载荷是否合规？
# 本实训构造 10 个采样点，做两类校验：① 主题格式 ② JSON 必备键。
# 公式参考实时模拟器，但昼夜工况、机型负载和退化爬升已简化；平台侧联调须另行采证。

# %%
TOPIC = "v1/devices/me/telemetry"
N_SAMPLES = 10
DEGRADE = 0.2
SEED = 42
def read_point(t, running=True, degrade=0.0, rng=None):
    """教学近似工况；固定随机种子由调用方设置。"""
    rng = rng or random.Random(SEED)
    if not running:
        return {"spindle_speed": 0, "vibration": 0.12, "bearing_temp": 36.0,
                "motor_current": 0.3, "feed_rate": 0, "status": "idle"}
#@ANS 按工况模型构造主轴转速（sin 波动+高斯噪声）
    speed = 3000 + 3000 * abs(math.sin(t / 3.8)) + rng.gauss(0, 250)
#@END
    return {"spindle_speed": round(speed, 1),
            "vibration": round(1.35 + 0.45 * speed / 8000 + rng.gauss(0, .12) + 1.3 * degrade, 3),
            "bearing_temp": round(42 + 24 * speed / 8000 + rng.gauss(0, 1.2) + 12 * degrade, 1),
            "motor_current": round(22 * (0.45 + 0.35 * speed / 8000) + rng.gauss(0, .5), 2),
            "feed_rate": round(80 + rng.gauss(0, 8), 1), "status": "running"}

# %%
if isinstance(N_SAMPLES, bool) or not isinstance(N_SAMPLES, int) or N_SAMPLES < 1:
    raise ValueError("采样点数必须为正整数")
if isinstance(SEED, bool) or not isinstance(SEED, int):
    raise ValueError("随机种子必须为整数")
if isinstance(DEGRADE, bool) or not isinstance(DEGRADE, (int, float)) or not math.isfinite(DEGRADE) or not 0 <= DEGRADE <= 1:
    raise ValueError("教学退化系数必须在0到1之间")
rng = random.Random(SEED)
rows = []
for i in range(N_SAMPLES):
    p = read_point(t=i, running=i % 7 != 3, degrade=DEGRADE, rng=rng)
    p["ts"] = 1731400000000 + i * 5000
    rows.append(p)
df = pd.DataFrame(rows)
print(f"=== {len(rows)} 个教学采样点（seed={SEED}） ===")
print(df[["spindle_speed", "vibration", "bearing_temp", "status"]].round(2).to_string(index=False))
print("\n振动统计：mean=%.3f  max=%.3f（合成值）" % (df["vibration"].mean(), df["vibration"].max()))

# %%
print("=== 协议校验 ===")
#@ANS 用正则校验 MQTT 主题格式
ok_topic = re.fullmatch(r"v1/devices/me/telemetry", TOPIC) is not None
#@END
print(f"① 主题格式 {TOPIC} -> {'PASS' if ok_topic else 'FAIL'}")
MUST_KEYS = {"spindle_speed", "vibration", "bearing_temp", "motor_current", "feed_rate", "status"}
bad = []
for i, p in enumerate(rows):
    payload = json.dumps(p)          # 候选MQTT载荷，未实际发布
    back = json.loads(payload)
    if not MUST_KEYS <= back.keys():
        bad.append(i)
print(f"② JSON 必备键（{len(rows)} 条）-> {'PASS（0 缺键）' if not bad else 'FAIL ' + str(bad)}")
print(f"③ 载荷示例：{json.dumps(rows[0])[:88]}...")
print("\n结论：" + ("离线载荷结构自测PASS" if ok_topic and not bad else "离线载荷结构自测FAIL") + "；真实 MQTT 发布、Token、QoS 与平台接收须在机房逐项验收。")
if not ok_topic or bad:
    raise SystemExit(2)
'''

SCRIPTS_A[4] = r'''# -*- coding: utf-8 -*-
"""实训4：Modbus 离线点位核对；现场三方一致性须另验。"""
import pandas as pd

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
DIVISOR = 10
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
'''

SCRIPTS_A[5] = r'''# -*- coding: utf-8 -*-
"""实训5：物模型校验器 —— 规范四查（命名/量程/出处/台账分离）"""
import json
import re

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
pat = re.compile(r"^[a-z][a-z0-9_]*$")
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
'''

SCRIPTS_A[6] = r'''# -*- coding: utf-8 -*-
"""实训6：反控安全校验 —— 限幅与角色权限矩阵断言"""
import math

# %% [markdown]
# ## 任务背景
# 云端反控 = 高权限动作。下发前必须过两道闸：
# ① 参数限幅（set_feed_override ∈ [0,120]）② 角色权限（停机仅工程师可发）。
# 本实训用断言测试把安全逻辑钉死——测试不过，代码不上线。

# %%
def set_feed_override(rate):
    """限幅校验：越界直接拒绝"""
#@ANS 实现限幅校验：rate 必须为数字且在 [0,120]
    if isinstance(rate, bool) or not isinstance(rate, (int, float)) or (isinstance(rate, float) and not math.isfinite(rate)) or not (0 <= rate <= 120):
#@END
        return {"ack": False, "reason": "rate out of range [0,120]"}
    return {"ack": True, "rate": rate}

PERMISSION = {  # 角色 -> 允许的服务
    "engineer": {"stop_machine", "set_feed_override", "query_tool_life"},
    "operator": {"set_feed_override", "query_tool_life"},
    "observer": set(),
}

def dispatch(role, service, params=None):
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
cases = [(90, True), (0, True), (120, True), (200, False), (-5, False), ("90", False), (True, False), (float("nan"), False), (float("inf"), False)]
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
    got = dispatch(role, svc, {"rate": 90, "confirm": True})["ack"]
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
'''

SCRIPTS_A[7] = r'''# -*- coding: utf-8 -*-
"""实训7：告警逻辑仿真 —— 持续判别 + 迟滞清除的状态机"""

import os
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.dates import date2num
from collections.abc import Callable
from datetime import datetime

plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei",
    "Noto Sans CJK SC",
    "PingFang SC",
    "SimHei",
    "Arial Unicode MS",
]
plt.rcParams["axes.unicode_minus"] = False

# %% [markdown]
# ## 任务背景
# 告警防抖三要素：① 持续 60s 才触发（12 个间隔 × 5s）② 迟滞 5℃ 才清除
# ③ 量程前置过滤。本实训用合成序列覆盖三个教学点，画出告警三态时间线。

# %%
np.random.seed(7)
t = pd.date_range("2026-11-09 10:00:00", periods=300, freq="5s")
temp = 55 + np.random.normal(0, 0.8, 300)
temp[20] = 999  # 量程外故障读数，前置过滤
temp[40:51] = (
    71.5  # TC-01 防抖：越限 71.5℃ 共 11 点(首末相隔50s<60s)后边界内回落，回落即重置计时（覆盖防抖分支，不应触发）
)
temp[120:200] = 72 + np.random.normal(0, 0.5, 80)  # 持续超限 —— 应触发
temp[200:] = 63.5  # 回落低于迟滞线 —— 应清除
s = pd.Series(temp, index=t, name="bearing_temp")

TRIG, HOLD, CLEAR, CLEAR_HOLD = 70.0, 12, 65.0, 60  # 70℃ / 12间隔=60s / 65℃ / 60间隔=5min
start = previous = None
events = []
state = "normal"
filtered = 0
for ts, v in s.items():
    if not isinstance(ts, pd.Timestamp):
        raise TypeError("需要时间戳索引")
    if previous is not None and ts - previous != pd.Timedelta(seconds=5):
        start = None
    previous = ts
    if not 30 <= v <= 90:
        filtered += 1
        start = None
        continue
    active = v >= TRIG if state == "normal" else v < CLEAR
    if not active:
        start = None
        continue
    if start is None:
        start = ts
    #@ANS 按首末时间戳之差判定是否达到触发或清除时长
    duration = HOLD if state == "normal" else CLEAR_HOLD
    if ts - start >= pd.Timedelta(seconds=5 * duration):
        events.append((ts, "TRIGGER" if state == "normal" else "CLEAR"))
        state = "alarm" if state == "normal" else "normal"
        start = None
    #@END

# %%
print("=== 告警事件时间线 ===")
for ts, ev in events:
    print(f"{ts}  {ev}")
trig = [e for e in events if e[1] == "TRIGGER"]
print(
    f"\n防抖验证：索引40至50 71.5℃ 越限 11 点(首末相隔50s<60s)边界内回落未触发 -> {'PASS' if not any(e[1] == 'TRIGGER' and e[0] < t[60] for e in trig) else 'FAIL'}"
)
print(
    f"触发验证：持续超限段触发 {len(trig)} 次 -> {'PASS' if len(trig) >= 1 else 'FAIL'}"
)
clears = [e for e in events if e[1] == "CLEAR"]
checks = [
    not any(e[0] < t[60] for e in trig),
    len(trig) == 1 and trig[0][0] == t[120 + HOLD],
    len(clears) == 1,
    clears[0][0] == t[200 + CLEAR_HOLD] if clears else False,
    filtered == 1,
]
print(
    f"迟滞清除验证：持续低于{CLEAR}℃ 满{CLEAR_HOLD * 5}秒后清除 {len(clears)} 次 -> {'PASS' if checks[2] and checks[3] else 'FAIL'}"
)
print(f"量程前置过滤：{filtered}个无效读数 -> {'PASS' if checks[4] else 'FAIL'}")
if not all(checks):
    raise SystemExit(2)

# %%
fig, ax = plt.subplots(figsize=(10.5, 4.2))
ax.plot(
    s.index,
    s.where(s.between(30, 90)).to_numpy(),
    lw=1.2,
    color="#2563EB",
    label="轴承温度（5s 采样；量程外剔除）",
)
ax.axhline(TRIG, color="#EF4444", ls="--", lw=1.2, label=f"触发线 {TRIG}℃")
ax.axhline(CLEAR, color="#F59E0B", ls="--", lw=1.2, label=f"迟滞清除线 {CLEAR}℃")
for ts, ev in events:
    convert_date: Callable[[datetime], float] = date2num
    x = convert_date(ts.to_pydatetime())
    y = 76 if ev == "TRIGGER" else 75
    ax.axvline(x, color="#EF4444" if ev == "TRIGGER" else "#10B981", lw=1.6)
    ax.text(
        x,
        y,
        ev,
        fontsize=9,
        ha="center",
        color="#EF4444" if ev == "TRIGGER" else "#047857",
        fontweight="bold",
    )
ax.set_ylim(48, 80)
ax.set_ylabel("℃")
ax.set_title(
    "告警状态机仿真：防抖 / 触发 / 迟滞清除 三态验证", fontsize=12.5, fontweight="bold"
)
ax.legend(fontsize=9, loc="lower right")
ax.grid(alpha=0.3)
fig.tight_layout()
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_shots"), exist_ok=True)
fig.savefig(
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "_shots", "w07_alarm_sim.png"
    ),
    dpi=140,
)
print("\n[图已保存] w07_alarm_sim.png")
'''

SCRIPTS_A[8] = r'''# -*- coding: utf-8 -*-
"""实训8：时序 SQL 工坊 —— DDL 校验 + SQLite 教学代理三查询"""
import os, re, sqlite3
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护"))
DATA = os.path.join(ROOT, "analysis", "output", "cleaned_5min.csv")

# %% [markdown]
# ## 任务背景
# 校验 tdengine_init.sql 的"列 ↔ 物模型属性"映射，再用 SQLite 教学代理
# 教学代理展示查询思路；输入已是 5 分钟均值，不能替代原生遥测查询验收。

# %%
sql_path = os.path.join(ROOT, "sql", "tdengine_init.sql")
ddl = open(sql_path, encoding="utf-8").read()
m = re.search(r"CREATE STABLE IF NOT EXISTS cnc_telemetry \((.*?)\)\s*TAGS", ddl, re.S)
#@ANS 用正则从 DDL 提取超级表列名
cols = re.findall(r"^\s*(\w+)\s", m.group(1), re.M) if m else []
#@END
print("=== ① DDL 校验：超级表列 ===")
print("列清单：", [c for c in cols if c != "ts"])
expect = {"spindle_speed", "vibration", "bearing_temp", "motor_current", "feed_rate", "status"}
print("与物模型属性对应：", "PASS" if expect <= set(cols) else "FAIL")

# %%
print("\n=== ② SQLite 教学代理：建表导入（5min 聚合数据） ===")
df = pd.read_csv(DATA, parse_dates=["ts"])
df = df[df["vib_mean"] > 0].copy()
df.insert(0, "device", "CNC-02")     # cleaned_5min 为单设备表，补设备标签列
conn = sqlite3.connect(":memory:")
df.to_sql("cnc_telemetry", conn, index=False, if_exists="replace")
print(f"导入 {len(df)} 行（device/vib_mean/temp_mean/ts）")

# %%
print("\n=== ③ 查询一：每 30 分钟振动降采样均值（对照 TDengine INTERVAL(30m)） ===")
q1 = """SELECT strftime('%Y-%m-%d %H:%M', ts, 'start of day') d,
       (strftime('%H', ts)*2 + strftime('%M', ts)/30) halfhour,
       AVG(vib_mean) vib_mean
       FROM cnc_telemetry WHERE device='CNC-02' GROUP BY d, halfhour ORDER BY d, halfhour LIMIT 6"""
r1 = pd.read_sql(q1, conn)
print(r1.round(3).to_string(index=False))

# %%
print("\n=== ④ 查询二：正常期与退化期均值对照（非每小时聚合） ===")
q2 = """SELECT CASE WHEN ts < '2026-11-06' THEN '正常期' ELSE '退化期' END phase,
       AVG(vib_mean) vib, AVG(temp_mean) temp, COUNT(*) n
       FROM cnc_telemetry WHERE device='CNC-02' AND vib_mean>0 GROUP BY phase"""
r2 = pd.read_sql(q2, conn)
print(r2.round(3).to_string(index=False))
print("\n=== ⑤ 查询三：5 分钟均值筛查（非瞬时告警判定，案例线 2.8） ===")
q3 = "SELECT ts, vib_mean FROM cnc_telemetry WHERE vib_mean > 2.8 ORDER BY ts DESC LIMIT 5"
r3 = pd.read_sql(q3, conn)
print(r3.round(3).to_string(index=False) if not r3.empty else "（5min 均值未过 2.8，瞬时值筛查见第 7 周告警）")
conn.close()
'''
