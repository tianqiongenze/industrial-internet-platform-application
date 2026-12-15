# -*- coding: utf-8 -*-
"""16 周实训总生成器：
① 脚本落盘 07-每周Python代码/
② pp03 真跑捕获输出 → 终端风格截图 PNG
③ notebook 三件套（学生版/教师版/教师版_executed）
④ 工程化项目目录 08-工程化项目/
用法：/opt/anaconda3/envs/pp03/bin/python build.py
"""

import os
import ast
import sys
import io
import json
import base64
import re
import subprocess
import contextlib
import traceback
import shutil
import hashlib
import unicodedata
import json as _json
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(
    0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)  # 工具/ 目录（gen_weekdocs）
from kit_a import META_A, SCRIPTS_A
from kit_b import META_B, SCRIPTS_B

BASE = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
DIR_CODE = os.path.join(BASE, "07-每周Python代码")
DIR_NB = os.path.join(BASE, "06-Jupyter实训")
DIR_PROJ = os.path.join(BASE, "08-工程化项目")
DIR_SHOT = os.path.join(BASE, "05-PPT素材图", "runshots")
PY = "/opt/anaconda3/envs/pp03/bin/python"
for d in (DIR_CODE, DIR_NB, DIR_PROJ, DIR_SHOT):
    os.makedirs(d, exist_ok=True)

META = {**META_A, **META_B}
SCRIPTS = {**SCRIPTS_A, **SCRIPTS_B}

# ---------- B1：各周真实参数 + main.py 配置接线 ----------
# 每周 params 写入 config.json（真实参数）；bindings 把 07 单文件版的关键硬编码参数
# 替换为 PARAMS[...]  lookup，使 08 main.py 真实 json.load 同目录 config.json 并驱动行为。
# 07 单文件版与 notebook 保持硬编码（独立可跑），08 工程版配置驱动，二者参数值一致、输出一致。
CONFIG_SPEC = {
    1: dict(
        params={"weights": {"功能评分": 0.4, "成本评分": 0.3, "开放性评分": 0.3}},
        bindings=[
            (
                'W = {"功能评分": 0.4, "成本评分": 0.3, "开放性评分": 0.3}',
                'W = PARAMS["weights"]',
            )
        ],
    ),
    2: dict(
        params={
            "min_free_gb": 20,
            "ports": [8080, 1883, 6041],
            "tb_ports": ["8080", "1883"],
            "services": ["thingsboard", "tdengine"],
        },
        bindings=[
            ('must = {"thingsboard", "tdengine"}', 'must = set(PARAMS["services"])'),
            ('{"8080", "1883"} <= tb_ports', 'set(PARAMS["tb_ports"]) <= tb_ports'),
            ("for port in (8080, 1883, 6041):", 'for port in PARAMS["ports"]:'),
            ("disk_ok = free_gb >= 20", 'disk_ok = free_gb >= PARAMS["min_free_gb"]'),
        ],
    ),
    3: dict(
        params={"topic": "v1/devices/me/telemetry", "n_samples": 10, "degrade": 0.2, "seed": 42},
        bindings=[
            ('TOPIC = "v1/devices/me/telemetry"', 'TOPIC = PARAMS["topic"]'),
            ("N_SAMPLES = 10", 'N_SAMPLES = PARAMS["n_samples"]'),
            ("DEGRADE = 0.2", 'DEGRADE = PARAMS["degrade"]'),
            ("SEED = 42", 'SEED = PARAMS["seed"]'),
        ],
    ),
    4: dict(
        params={"scale_divisor": 10},
        bindings=[
            (
                'DIVISOR = 10',
                'DIVISOR = PARAMS["scale_divisor"]',
            )
        ],
    ),
    5: dict(
        params={"naming_regex": "^[a-z][a-z0-9_]*$"},
        bindings=[
            (
                'pat = re.compile(r"^[a-z][a-z0-9_]*$")',
                'pat = re.compile(PARAMS["naming_regex"])',
            )
        ],
    ),
    6: dict(
        params={"rate_min": 0, "rate_max": 120},
        bindings=[
            (
                "if isinstance(rate, bool) or not isinstance(rate, (int, float)) or (isinstance(rate, float) and not math.isfinite(rate)) or not (0 <= rate <= 120):",
                'if isinstance(rate, bool) or not isinstance(rate, (int, float)) or (isinstance(rate, float) and not math.isfinite(rate)) or not (PARAMS["rate_min"] <= rate <= PARAMS["rate_max"]):',
            )
        ],
    ),
    7: dict(
        params={"trig": 70.0, "hold": 12, "clear": 65.0, "clear_hold": 60},
        bindings=[
            (
                "TRIG, HOLD, CLEAR, CLEAR_HOLD = 70.0, 12, 65.0, 60  # 70℃ / 12间隔=60s / 65℃ / 60间隔=5min",
                'TRIG, HOLD, CLEAR, CLEAR_HOLD = PARAMS["trig"], PARAMS["hold"], PARAMS["clear"], PARAMS["clear_hold"]   # 70℃ / 12间隔=60s / 65℃ / 60间隔=5min（config.json）',
            )
        ],
    ),
    8: dict(
        params={"vib_alarm": 2.8},
        bindings=[
            (
                'q3 = "SELECT ts, vib_mean FROM cnc_telemetry WHERE vib_mean > 2.8 ORDER BY ts DESC LIMIT 5"',
                "q3 = f\"SELECT ts, vib_mean FROM cnc_telemetry WHERE vib_mean > {PARAMS['vib_alarm']} ORDER BY ts DESC LIMIT 5\"",
            )
        ],
    ),
    9: dict(
        params={"vib_max": 8.0},
        bindings=[
            (
                "VIB_MAX = 8.0     # ← 参数实验：改成 15 再跑一遍，观察差异",
                'VIB_MAX = PARAMS["vib_max"]     # ← 参数实验：改 config.json 的 vib_max 为 15 再跑，观察差异',
            )
        ],
    ),
    10: dict(
        params={
            "weights": {"vib": 0.45, "temp": 0.35, "load": 0.20},
            "rated": {"CNC-01": 22.0, "CNC-02": 18.0, "CNC-03": 22.0},
        },
        bindings=[
            (
                'W = {"vib": 0.45, "temp": 0.35, "load": 0.20}     # ← 权重实验：试 0.70/0.20/0.10',
                'W = PARAMS["weights"]     # ← 权重实验：改 config.json 试 0.70/0.20/0.10',
            ),
            (
                'RATED = {"CNC-01": 22.0, "CNC-02": 18.0, "CNC-03": 22.0}',
                'RATED = PARAMS["rated"]',
            ),
        ],
    ),
    11: dict(
        params={"n_trees": 100, "sample": 256, "seed": 42, "quantile": 0.97},
        bindings=[
            ("np.random.seed(42)", 'np.random.seed(PARAMS["seed"])'),
            (
                "rng = np.random.default_rng(42)",
                'rng = np.random.default_rng(PARAMS["seed"])',
            ),
            (
                "trees = [build(X[rng.choice(len(X), 256, replace=False)], 8) for _ in range(100)]",
                'trees = [build(X[rng.choice(len(X), PARAMS["sample"], replace=False)], 8) for _ in range(PARAMS["n_trees"])]',
            ),
            (
                "th = np.quantile(score, 0.97); anom = score > th",
                'th = np.quantile(score, PARAMS["quantile"]); anom = score > th',
            ),
            (
                "score = 2 ** (-E / c_factor(256))",
                'score = 2 ** (-E / c_factor(PARAMS["sample"]))',
            ),
        ],
    ),
    12: dict(
        params={"max_widgets": 7, "refresh_min": 5, "refresh_max": 600},
        bindings=[
            (
                'ok1 = len(dashboard["widgets"]) <= 7',
                'ok1 = len(dashboard["widgets"]) <= PARAMS["max_widgets"]',
            ),
            (
                'ok3 = all(5 <= w["refreshSec"] <= 600 for w in dashboard["widgets"])',
                'ok3 = all(PARAMS["refresh_min"] <= w["refreshSec"] <= PARAMS["refresh_max"] for w in dashboard["widgets"])',
            ),
        ],
    ),
    13: dict(
        params={"kpi_target_min": 240, "mock_api_port": 8013},
        bindings=[
            (
                "{'PASS' if mins < 240 else 'FAIL'}",
                "{'PASS' if mins < PARAMS['kpi_target_min'] else 'FAIL'}",
            )
        ],
    ),
    14: dict(
        params={
            "datasource": [
                {
                    "widget": "rt-curve",
                    "kind": "telemetry",
                    "device": "CNC-02",
                    "key": "vibration",
                },
                {
                    "widget": "topology",
                    "kind": "telemetry",
                    "device": "CNC-04",
                    "key": "status",
                },
                {
                    "widget": "workorder",
                    "kind": "api",
                    "path": "/api/workorders?status=open",
                },
            ]
        },
        bindings=[
            (
                'datasource = [\n    {"widget": "rt-curve", "kind": "telemetry", "device": "CNC-02", "key": "vibration"},\n    {"widget": "topology", "kind": "telemetry", "device": "CNC-04", "key": "status"},  # 教学冲突\n    {"widget": "workorder", "kind": "api", "path": "/api/workorders?status=open"},\n]',
                'datasource = PARAMS["datasource"]  # 教学清单；真实平台接线待验',
            )
        ],
    ),
    15: dict(
        params={"n_samples": 200000, "repeat_count": 3, "read_rate_need": 0.6},
        bindings=[
            ("N = 200000", 'N = PARAMS["n_samples"]'),
            ("REPEATS = 3", 'REPEATS = PARAMS["repeat_count"]'),
            (
                "READ_RATE_NEED = 0.6  # 3台设备/5秒=0.6次读取/秒；每次返回2个遥测值",
                'READ_RATE_NEED = PARAMS["read_rate_need"]  # 3台设备/5秒；每次返回2个遥测值',
            ),
        ],
    ),
    16: dict(
        params={"grade_excellent": 90, "grade_good": 75, "grade_pass": 60},
        bindings=[
            (
                'GRADE_THRESHOLDS = {"excellent": 90, "good": 75, "pass": 60}',
                'GRADE_THRESHOLDS = {"excellent": PARAMS["grade_excellent"], "good": PARAMS["grade_good"], "pass": PARAMS["grade_pass"]}',
            )
        ],
    ),
}

# 配置加载引导（注入 08 main.py 头部；07 单文件版/notebook 不含此段，保持独立可跑）
CONFIG_BOOTSTRAP = """# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"), encoding="utf-8") as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]

"""


def inject_config_after_imports(body):
    """在脚本导入与Matplotlib后端设置之后插入配置读取，避免E402。"""
    nodes = ast.parse(body).body
    doc_end = 0
    if (
        nodes
        and isinstance(nodes[0], ast.Expr)
        and isinstance(nodes[0].value, ast.Constant)
        and isinstance(nodes[0].value.value, str)
    ):
        doc_end = nodes[0].end_lineno
        nodes = nodes[1:]
    insertion_line = doc_end
    imported = set()
    for node in nodes:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            insertion_line = node.end_lineno
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            continue
        if (
            isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Attribute)
            and isinstance(node.value.func.value, ast.Name)
            and node.value.func.value.id == "matplotlib"
            and node.value.func.attr == "use"
        ):
            insertion_line = node.end_lineno
            continue
        break
    missing = "".join(
        f"import {name}\n" for name in ("json", "os") if name not in imported
    )
    lines = body.splitlines(keepends=True)
    return (
        "".join(lines[:insertion_line])
        + missing
        + CONFIG_BOOTSTRAP
        + "".join(lines[insertion_line:])
    )


# ---------- B5：W13 本机演示工单 HTTP API（仅 stdlib）----------
MOCK_API_W13 = r'''# -*- coding: utf-8 -*-
"""W13 Mock 工单服务 —— 极简工单 HTTP API（仅 Python 标准库，零第三方依赖）
=====================================================================
对应 lessons_data.py W13 承诺："课程提供 Python 极简工单 API（零依赖、字段可控、能演示全流程）"。
业务闭环四节点：告警 → 建单 → 处理 → 闭环；幂等键防重复建单；FSM 流转约束。

端点（FSM：待接单 → 处理中 → 已闭环）：
  GET  /health                     健康检查
  POST /workorders                 建单 {alarm_id, device, severity}（同 alarm_id 幂等）
  GET  /workorders                 查询全部工单
  GET  /api/workorders?status=open 查询未闭环工单（W12拟接列表契约）
  GET  /workorders/<id>            查询单个工单
  POST /workorders/<id>/take       接单 {team}：待接单 → 处理中
  POST /workorders/<id>/close      闭环：处理中 → 已闭环（返回闭环时长 KPI）

运行：python mock_api.py [--port 8013] [--host 127.0.0.1]
验证：curl -s http://127.0.0.1:8013/health
"""
import json
import time
import threading
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

# FSM 合法流转（非法流转一律 409）
FSM = {"待接单": {"处理中"}, "处理中": {"已闭环"}, "已闭环": set()}
_lock = threading.Lock()
_orders = {}        # orderId -> dict
_idempotent = {}    # alarm_id -> orderId


def _create(alarm_id, device, severity):
    with _lock:
        if alarm_id in _idempotent:                      # 幂等：同一告警不重复建单
            return 200, {"ok": False, "reason": "duplicated",
                         "orderId": _idempotent[alarm_id]}
        oid = f"WO-{len(_orders) + 1:04d}"
        _orders[oid] = {"orderId": oid, "alarm_id": alarm_id, "device": device,
                        "severity": severity, "status": "待接单",
                        "created": time.time(), "team": None, "closed": None}
        _idempotent[alarm_id] = oid
        return 201, {"ok": True, "orderId": oid, "status": "待接单"}


def _transition(oid, target, team=None):
    with _lock:
        o = _orders.get(oid)
        if o is None:
            return 404, {"ok": False, "reason": "not_found"}
        if target not in FSM.get(o["status"], set()):
            return 409, {"ok": False, "reason": "illegal_transition",
                         "from": o["status"], "to": target}
        o["status"] = target
        if target == "处理中":
            o["team"] = team or "未指定班组"
        if target == "已闭环":
            o["closed"] = time.time()
        kpi = round((o["closed"] - o["created"]) / 60, 1) if o["closed"] else None
        return 200, {"ok": True, "orderId": oid, "status": target, "kpi_min": kpi}


class Handler(BaseHTTPRequestHandler):
    server_version = "WorkOrderMock/1.0"

    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        if not n:
            return {}
        try:
            return json.loads(self.rfile.read(n).decode("utf-8"))
        except Exception:
            return {}

    def do_GET(self):
        parsed = urlsplit(self.path)
        path = parsed.path.rstrip("/")
        if path == "/app":
            body = (Path(__file__).with_name("workorder_demo.html")).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/health":
            return self._send(200, {"ok": True, "service": "workorder-mock",
                                    "orders": len(_orders)})
        if path in ("/workorders", "/api/workorders"):
            status = parse_qs(parsed.query).get("status", [None])[0]
            if status not in (None, "open"):
                return self._send(400, {"ok": False, "reason": "unsupported_status"})
            with _lock:
                orders = [dict(o) for o in _orders.values()
                          if status is None or o["status"] != "已闭环"]
            return self._send(200, {"ok": True, "orders": orders})
        if path.startswith("/workorders/"):
            oid = path.split("/")[2]
            o = _orders.get(oid)
            return self._send(200 if o else 404,
                              {"ok": bool(o), "order": o} if o else {"ok": False, "reason": "not_found"})
        return self._send(404, {"ok": False, "reason": "no_such_endpoint"})

    def do_POST(self):
        path = self.path.split("?")[0].rstrip("/")
        data = self._read_json()
        if path == "/workorders":
            if not data.get("alarm_id"):
                return self._send(400, {"ok": False, "reason": "alarm_id_required"})
            code, obj = _create(data["alarm_id"], data.get("device", "unknown"),
                                data.get("severity", "CRITICAL"))
            return self._send(code, obj)
        parts = path.split("/")
        if len(parts) == 4 and parts[1] == "workorders" and parts[3] in ("take", "close"):
            oid = parts[2]
            target = "处理中" if parts[3] == "take" else "已闭环"
            code, obj = _transition(oid, target, data.get("team"))
            return self._send(code, obj)
        return self._send(404, {"ok": False, "reason": "no_such_endpoint"})

    def log_message(self, fmt, *args):
        print("[mock_api] " + (fmt % args))


def main():
    ap = argparse.ArgumentParser(description="W13 极简工单 HTTP API（stdlib）")
    ap.add_argument("--host", default="127.0.0.1")
    with (Path(__file__).with_name("config.json")).open(encoding="utf-8") as cfg_file:
        default_port = json.load(cfg_file)["params"]["mock_api_port"]
    ap.add_argument("--port", type=int, default=default_port)
    args = ap.parse_args()
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Mock 工单服务已启动：http://{args.host}:{args.port}（GET /health 自检；Ctrl+C 停止）")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")
        srv.shutdown()


if __name__ == "__main__":
    main()
'''


# ---------- ① 落盘 ----------
def write_scripts():
    for wk in range(1, 17):
        p = os.path.join(DIR_CODE, f"W{wk:02d}_{META[wk]['proj']}.py")
        open(p, "w", encoding="utf-8").write(SCRIPTS[wk])
    print(f"[1] 已落盘 {len(SCRIPTS)} 个实训脚本 → 07-每周Python代码/")


# ---------- ② 真跑 + 终端截图 ----------
def render_shot(week, text, savefig_hint=False, env_label="pp03 环境实测"):
    """把 stdout 渲染成终端风格 PNG"""
    if week == 1:
        text = text.replace("原始调研数据", "课堂示例评分")
        env_label = "pp03 本地示例运行（非厂商实测）"
    if week == 2:
        observed = text.splitlines()

        def state(prefix):
            line = next((item for item in observed if item.startswith(prefix)), "")
            return (
                "FAIL"
                if "FAIL" in line
                else "REVIEW"
                if "WARN" in line or "待验" in line
                else "PASS"
                if "PASS" in line
                else "未取得"
            )

        text = "\n".join(
            [
                f"服务定义：{state('服务定义：')}",
                f"ThingsBoard 端口映射：{state('ThingsBoard 端口映射')}",
                f"双服务数据卷：{state('双服务数据卷')}",
                f"Compose 原生配置：{state('Compose 原生配置')}",
                f"工程目录磁盘：{state('工程目录所在文件系统')}（Docker数据卷磁盘另核）",
                *[
                    f"端口 {port}：{state('port ' + str(port) + ':')}"
                    for port in (8080, 1883, 6041)
                ],
                next(
                    (item for item in observed if item.startswith("结论：")),
                    "结论：未取得",
                ),
                "静态预检≠部署验收；完整输出见 _shots/run.log。",
            ]
        )
        env_label = "pp03 本地静态预检（非部署验收）"
    if week == 3:
        keys = ("=== 10 个教学采样点", "振动统计：", "① 主题格式", "② JSON 必备键", "结论：")
        text = "\n".join(line for line in text.splitlines() if line.startswith(keys))
        text += "\n完整10条载荷见Notebook执行版；此图不是平台接收截图。"
        env_label = "pp03 离线载荷结构自测（非MQTT联调）"

    def wrap_line(line, limit=72):
        parts, current, width = [], "", 0
        for char in line:
            units = 2 if unicodedata.east_asian_width(char) in ("F", "W") else 1
            if current and width + units > limit:
                parts.append(current)
                current, width = "", 0
            current += char
            width += units
        return parts + [current] if current or not parts else parts

    lines = [part for line in text.splitlines() for part in wrap_line(line)]
    if len(lines) > 18:
        lines = lines[:9] + ["……（中间省略，完整输出见 Notebook 执行版）"] + lines[-7:]
    text = "\n".join(lines)
    fig_h = max(3.2, 0.28 * len(lines) + 1.2)
    fig = plt.figure(figsize=(8.4, fig_h), facecolor="#0F172A")
    fig.text(
        0.012,
        0.96,
        f"● ● ●  W{week:02d} 实训运行记录 — {env_label}",
        color="#7DD3FC",
        fontsize=8.5,
        family="PingFang SC",
        va="top",
    )
    fig.text(
        0.016,
        0.87 if week in (1, 2, 3) else 0.80,
        text,
        color="#E2E8F0",
        fontsize=8.3,
        family=["Menlo", "PingFang SC"],
        va="top",
        linespacing=1.42,
    )
    out = os.path.join(DIR_SHOT, f"W{week:02d}_run.png")
    fig.savefig(out, dpi=500, facecolor="#0F172A", bbox_inches="tight")
    plt.close(fig)
    return out


def run_scripts():
    outs = {}
    for wk in range(1, 17):
        name = f"W{wk:02d}_{META[wk]['proj']}.py"
        r = subprocess.run(
            [PY, name], cwd=DIR_CODE, capture_output=True, text=True, timeout=300
        )
        log = r.stdout + ("\n[stderr] " + r.stderr if r.returncode != 0 else "")
        outs[wk] = dict(rc=r.returncode, log=log)
        render_shot(wk, log if log.strip() else "(无输出)")
        flag = "OK " if r.returncode == 0 else "ERR"
        print(
            f"[2] {flag} W{wk:02d} rc={r.returncode} 输出 {len(r.stdout.splitlines())} 行"
        )
        if r.returncode != 0:
            print("    ---- stderr 前 12 行 ----")
            print("\n".join(r.stderr.splitlines()[:12]))
    return outs


# ---------- ③ notebook ----------
def split_cells(script_text):
    """按 jupytext 分隔符切 cell → [(type, source)]"""
    cells, cur_type, cur = [], None, []
    for line in script_text.splitlines():
        if line.startswith("# %% [markdown]"):
            if cur:
                cells.append((cur_type, "\n".join(cur)))
            cur_type, cur = "markdown", []
            continue
        if line.startswith("# %%"):
            if cur:
                cells.append((cur_type, "\n".join(cur)))
            cur_type, cur = "code", []
            continue
        cur.append(line)
    if cur:
        cells.append((cur_type, "\n".join(cur)))
    out = []
    for t, s in cells:
        s = s.strip("\n")
        if t == "markdown":
            s = "\n".join(
                line[2:]
                if line.startswith("# ")
                else (line[1:] if line.startswith("#") else line)
                for line in s.splitlines()
            )
        if s.strip():
            out.append((t, s))
    return out


def hollow(cells):
    """学生版挖空：#@ANS 提示 ... #@END → TODO 注释"""
    out = []
    for t, s in cells:
        if t != "code":
            out.append((t, s))
            continue
        lines, res, i = s.splitlines(), [], 0
        while i < len(lines):
            m = re.match(r"\s*#@ANS\s*(.*)", lines[i])
            if m:
                hint = m.group(1).strip() or "完成该步骤"
                i += 1
                block = []
                while i < len(lines) and not re.match(r"\s*#@END", lines[i]):
                    block.append(lines[i])
                    i += 1
                i += 1  # skip #@END
                indentation = (
                    re.match(r"\s*", block[0]).group(0)
                    if block
                    else re.match(r"\s*", lines[i - 1]).group(0)
                )
                res.append(f"{indentation}# TODO(学生)：{hint}（参考实现见教师版）")
                if len(block) == 1 and block[0].strip().startswith("if ") and block[0].strip().endswith(":"):
                    res.append(f"{indentation}if True:  # TODO 默认拒绝")
                else:
                    res.append(f"{indentation}...  # 请在此完成")
            else:
                res.append(lines[i])
                i += 1
        out.append((t, "\n".join(res)))
    return out


def nb_json(cells, executed=False):
    def src(s):
        return [line + "\n" for line in s.splitlines()]

    nb_cells = []
    for i, (t, s) in enumerate(cells):
        cell_id = hashlib.sha1(f"{i}:{t}:{s}".encode("utf-8")).hexdigest()[:16]
        if t == "markdown":
            nb_cells.append(
                {
                    "cell_type": "markdown",
                    "id": cell_id,
                    "metadata": {},
                    "source": src(s),
                }
            )
        else:
            nb_cells.append(
                {
                    "cell_type": "code",
                    "id": cell_id,
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": src(s),
                }
            )
    return {
        "cells": nb_cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.12.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def exec_cells(cells, cwd, file_hint):
    """执行 code cells：捕获 stdout + matplotlib 图 → outputs"""
    import matplotlib

    matplotlib.use("Agg")
    previous_cwd = os.getcwd()
    os.chdir(cwd)
    g = {"__file__": file_hint, "__name__": "__main__"}
    nb_cells = []
    exec_count = 0
    for t, s in cells:
        if t == "markdown":
            nb_cells.append(("markdown", s, None))
            continue
        exec_count += 1
        buf_out = io.StringIO()
        # 移除 jupytext/ANS 标记行
        code = "\n".join(
            line
            for line in s.splitlines()
            if not line.startswith("#@ANS") and not line.startswith("#@END")
        )
        plt.close("all")
        err = None
        try:
            with contextlib.redirect_stdout(buf_out):
                exec(compile(code, file_hint, "exec"), g)
        except Exception:
            err = traceback.format_exc(limit=3)
        outputs = []
        if buf_out.getvalue():
            outputs.append(
                {
                    "output_type": "stream",
                    "name": "stdout",
                    "text": [line + "\n" for line in buf_out.getvalue().splitlines()],
                }
            )
        figs = [plt.figure(n) for n in plt.get_fignums()]
        for f in figs:
            bio = io.BytesIO()
            f.savefig(bio, format="png", dpi=110, bbox_inches="tight")
            outputs.append(
                {
                    "output_type": "display_data",
                    "data": {"image/png": base64.b64encode(bio.getvalue()).decode()},
                    "metadata": {},
                }
            )
        plt.close("all")
        if err:
            outputs.append(
                {
                    "output_type": "error",
                    "ename": "Exception",
                    "evalue": err.splitlines()[-1],
                    "traceback": err.splitlines(),
                }
            )
        nb_cells.append(("code", s, (exec_count, outputs)))
    os.chdir(previous_cwd)
    return nb_cells


def save_nb(path, cells_built):
    nb = {
        "cells": [],
        "metadata": nb_json([("markdown", "x")])["metadata"],
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    for i, item in enumerate(cells_built):
        cell_id = hashlib.sha1(f"{i}:{item[0]}:{item[1]}".encode("utf-8")).hexdigest()[
            :16
        ]
        if item[0] == "markdown":
            nb["cells"].append(
                {
                    "cell_type": "markdown",
                    "id": cell_id,
                    "metadata": {},
                    "source": [line + "\n" for line in item[1].splitlines()],
                }
            )
        else:
            _, s, ec = item
            nb["cells"].append(
                {
                    "cell_type": "code",
                    "id": cell_id,
                    "execution_count": ec[0] if ec else None,
                    "metadata": {},
                    "outputs": ec[1] if ec else [],
                    "source": [line + "\n" for line in s.splitlines()],
                }
            )
    _json.dump(nb, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def build_notebooks(run_logs):
    from gen_weekdocs import WK

    for wk in range(1, 17):
        m = META[wk]
        wkdoc = WK[wk]
        head_md = (
            f"## 本周国标与架构衔接（软件工程流程）\n"
            f"- **GB/T 8566 过程**：{wkdoc['gbt']}\n"
            f"- **TOGAF ADM 阶段**：{wkdoc['togaf']}\n"
            f"- **工程文档四件套**：`08-工程化项目/W{wk:02d}-{wkdoc['proj']}/docs/`"
            f"（D1 需求规格 GB/T 9385 · D2 设计说明 · D3 测试用例与报告 GB/T 9386 · D4 交付验收单 GB/T 25000.10）\n"
            f"- **实训分层**：基础层（必做）→ 进阶层（参数实验，+5 分内）→ 挑战层（创新 ≤+3，须先更新 D2 设计说明）\n"
            f"- **治理规则**：需求/接口变更走 CR 流程；决策留痕升级 ADR（治理手册第 8 章）"
        )
        # Notebook 内没有 __file__；路径以 Notebook 所在目录为基准。
        notebook_path_expr = "os.path.dirname(os.path.abspath(__file__))"
        cells = [("markdown", head_md)] + [
            (t, s.replace(notebook_path_expr, "os.getcwd()"))
            for t, s in split_cells(SCRIPTS[wk])
        ]
        stu = hollow(cells)
        name_stu = f"W{wk:02d}_{m['name']}_学生版.ipynb"
        name_tea = f"W{wk:02d}_{m['name']}_教师版.ipynb"
        name_exe = f"W{wk:02d}_{m['name']}_教师版_executed.ipynb"
        # 学生版 / 教师版（未执行）
        _json.dump(
            nb_json(stu),
            open(os.path.join(DIR_NB, name_stu), "w", encoding="utf-8"),
            ensure_ascii=False,
            indent=1,
        )
        _json.dump(
            nb_json(cells),
            open(os.path.join(DIR_NB, name_tea), "w", encoding="utf-8"),
            ensure_ascii=False,
            indent=1,
        )
        # 教师版 executed：真跑
        built = exec_cells(
            cells, DIR_NB, os.path.join(DIR_CODE, f"W{wk:02d}_{m['proj']}.py")
        )
        save_nb(os.path.join(DIR_NB, name_exe), built)
        print(f"[3] W{wk:02d} notebook ×3（学生版/教师版/教师版_executed）")


# ---------- ④ 工程化项目 ----------
def build_projects():
    for wk in range(1, 17):
        m = META[wk]
        d = os.path.join(DIR_PROJ, f"W{wk:02d}-{m['proj']}")
        os.makedirs(d, exist_ok=True)
        # 已维护项目含独立 CLI、测试和签认说明。生成器只为缺失项目初始化骨架。
        if os.path.isfile(os.path.join(d, "main.py")):
            print(f"[4] 保留现有工程 {d}")
            continue
        extra_tree = (
            "├── mock_api.py        # W13 本机演示工单 HTTP API（stdlib）\n"
            if wk == 13
            else ""
        )
        readme = f"""# W{wk:02d} 工程化实训项目：{m["name"]}

> 贯穿项目里程碑对应：第 {wk} 周 ｜ 工程名：`{m["proj"]}`

## 一、工程目标
{m["desc"]}

## 二、目录结构
```
W{wk:02d}-{m["proj"]}/
├── README.md          # 本文件（工程说明与验收）
├── main.py            # 工程入口（python main.py 直接运行；json.load 同目录 config.json）
├── config.json        # 关键参数抽离（由 main.py 加载，参数改动不动代码）
{extra_tree}├── requirements.txt   # 依赖清单
├── docs/              # 国标四件套 D1~D4
└── _shots/            # 运行留档（run.log + 本周实际产物，build.py 真跑生成）
```

## 三、运行方式
```bash
pip install -r requirements.txt
python main.py            # 默认运行（自动加载 config.json）
```

## 四、验收标准（对照六步法检查清单）
1. 程序一次运行成功且输出完整；
2. 关键参数已抽离至 config.json 并由 main.py 加载（json.load），修改配置不需改代码；
3. 输出结果与课程基准线一致（见 06-Jupyter实训 教师版 executed）；
4. 六步法任务单本周页完成并双签字。

## 五、与课程的衔接
- 单文件脚本版：`07-每周Python代码/W{wk:02d}_{m["proj"]}.py`
- Notebook 版：`06-Jupyter实训/W{wk:02d}_{m["name"]}_学生版.ipynb`（学生）
- 本工程版即"交付形态"：期末集成时本目录纳入项目仓库统一管理。
"""
        current_tier = "C" if wk in (14, 15) else "B"
        readme += f"""
## 六、四档实测判定表

| 档位 | 可核验判据 | 本周状态 |
|---|---|---|
| A 真实联调通过 | 在真实平台/设备或已批准的机房环境完成端到端联调，有运行日志和验收签认 | 未取得此证据 |
| B 本地模拟通过 | 本地脚本与工程入口可运行，输出与教学预期一致；不代表真实联调 | {"当前档位" if current_tier == "B" else "仅本地步骤通过"} |
| C 待集成核验 | 仍有跨组件接口、业务指标或现场条件未验收 | {"当前档位" if current_tier == "C" else "真实平台侧仍待核验"} |
| D 失败/无证据 | 运行失败或关键验收证据缺失，应停止声称通过并整改 | 非当前档位 |

本周判定：**{current_tier}**。依据为本目录`_shots/run.log`中的本地运行结果；该日志仅证明相应教学脚本在记录环境中执行。
"""
        if wk == 6:
            readme += "\nW06反控仅为教学模拟校验；真实设备接入与上线须完成现场安全审批和验收。\n"
        if wk == 2:
            readme += "\nW02仅为本地静态预检；端口占用标REVIEW，需核占用进程；工程目录空闲不等于Docker数据卷磁盘空闲，部署后须核两服务健康状态。`docker-compose config -q`通过亦非部署验收。退出码0=静态通过、2=硬性FAIL、3=待人工核对。\n"
        if wk == 3:
            readme += "\nW03是固定种子的离线教学近似：与实时模拟器的昼夜工况、机型负载、退化爬升并非逐值同源；本工程只验证候选MQTT主题与载荷，不发布消息。Token、QoS、平台接收和连续上报须在机房独立采证。\n"
        # 各周入口并未统一实现 --verbose；不可把忽略未知参数写成有效使用方式。
        readme = readme.replace("python main.py --verbose  # 详细输出（如适用）\n", "")
        if wk == 13:
            readme += """

## 七、本机工单 HTTP 契约测试

`mock_api.py` 是内存态教学模拟服务，默认监听 `127.0.0.1`；默认端口取自 `config.json.params.mock_api_port`，`--port` 可覆盖。运行 `python -m unittest discover -s tests -v` 可启动临时本机服务，验证建单、重复告警幂等、非法流转、接单与闭环。测试显式绕过系统代理访问 loopback。

该服务无身份鉴权、数据库持久化或跨进程幂等保证，仅供本地演示；真实平台工单接入与上线验收仍需完成认证授权、持久化、事件可靠性、并发和接口契约验证。`main.py` 的本地状态机输出与 `mock_api.py` 的 HTTP 契约是两个独立证据。
"""
        if wk == 14:
            readme = readme.replace("pip install -r requirements.txt\n", "")
            readme += "\nW14教学清单故意保留CNC-04未登记冲突；脚本在内存修正并复测。无真实Token落盘；静态PASS不代表W12/W13或平台真实联调。`python -m unittest discover -s tests -v`验证本地契约。\n"
        if wk == 12:
            readme = readme.replace("pip install -r requirements.txt\n", "")
            readme = readme.replace(
                "python main.py --verbose  # 详细输出（如适用）\n", ""
            )
            readme += "\n`dashboard.json` 是教学组件规格，`thingsBoardImportable=false`，所有数据源标UNVERIFIED；不能直接导入ThingsBoard或充当已接通的大屏。\n"
        if wk == 13:
            readme = readme.replace("pip install -r requirements.txt\n", "")
            readme = readme.replace(
                "python main.py --verbose  # 详细输出（如适用）\n", ""
            )
            readme += "\n`main.py`以可控时钟演示150分钟KPI，不篡改已闭环工单。`mock_api.py`仅为本机内存态HTTP模拟，提供W12拟接的`GET /api/workorders?status=open`；真实平台未联调。\n"
        if wk == 4:
            readme += "\nW04工程入口仅使用内置模拟寄存器值；真实PLC、网关、平台三方一致性须现场记录原始值、点位表、最新遥测与时间戳并签认。\n"
        if wk == 5:
            readme += "\nW05仅对8个示例属性做四查；4事件3服务及阈值设备依据须人工复核。ref文字不等于已取得制造商依据。\n"
        if wk == 6:
            readme += "\nW06只模拟限幅、角色与confirm标记检查；confirm可由调用方伪造，真实反控须后端挑战令牌、审计、审批与现场物理联锁。\n"
        if wk == 7:
            readme += "\nW07仅用300个合成5秒点验证量程过滤、防抖、触发与清除；ThingsBoard规则链、通知及现场签认须另验。\n"
        if wk == 9:
            readme += "\nW09独立读取analysis/output/telemetry_7days.csv，仅输出CNC-02清洗聚合表和图；W10重读原始遥测，W11读取核心分析流程的analysis/output/cleaned_5min.csv，均不直接消费本项目输出。VIB_MAX敏感性需实测差异。\n"
        if wk == 15:
            readme = readme.replace("pip install -r requirements.txt\n", "")
            readme += "\nW15仅测本机合成函数微基准；输出的读取次数/秒与遥测值个数/秒都不是平台吞吐。六项平台KPI均为UNVERIFIED，真实负载与业务KPI须在机房实测。\n"
        if wk == 16:
            readme = readme.replace("pip install -r requirements.txt\n", "")
            readme += "\nW16脚本只按正式A/B卷结构计算人工核验后的分数；DEMO数据不是考生成绩。真实成绩须平台状态、录屏/日志和监考签核。\n"
        open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(readme)
        open(os.path.join(d, "requirements.txt"), "w", encoding="utf-8").write(
            f"# W{wk:02d}仅使用Python标准库，无第三方运行依赖\n"
            if wk in (5, 6, 12, 13, 14, 15, 16)
            else "pandas>=2.0,<4\nmatplotlib>=3.8,<4\n"
            if wk == 1
            else "PyYAML>=6.0,<7\n"
            if wk == 2
            else "pandas>=2.0,<4\n"
            if wk in (3, 4)
            else "numpy>=1.24,<3\npandas>=2.0,<4\nmatplotlib>=3.8,<4\n"
            if wk == 7
            else "pandas>=2.0,<4\n"
            if wk == 8
            else "pandas>=2.0,<4\nmatplotlib>=3.8,<4\n"
            if wk in (9, 10)
            else "numpy>=1.24,<3\npandas>=2.0,<4\nmatplotlib>=3.8,<4\n"
            if wk == 11
            else "pandas>=2.0\nnumpy>=1.24\nmatplotlib>=3.8\nPyYAML>=6.0\n"
            if wk in (1, 2, 8, 9, 10, 11)
            else "pandas>=2.0\nnumpy>=1.24\nmatplotlib>=3.8\n"
        )
        # B1：各周真实参数写入 config.json（不再共用同一模板）
        cfg = {
            "week": wk,
            "project": m["proj"],
            "params": CONFIG_SPEC[wk]["params"],
        }
        if wk == 8:
            cfg["data_dir"] = (
                "../../01-贯穿项目工程-数控机加车间预测性维护/analysis/output"
            )
        open(os.path.join(d, "config.json"), "w", encoding="utf-8").write(
            json.dumps(cfg, ensure_ascii=False, indent=2)
        )
        body = SCRIPTS[wk]
        # 工程版 main.py 位于 08-工程化项目/Wxx-*/（比 07 单文件版深一层），
        # 需把 ROOT 中的 ".." 升级为 "..", ".."，否则 docker-compose.yml / sql 等相对路径解析失败
        body = body.replace(
            'os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护"',
            'os.path.join(HERE, "..", "..", "01-贯穿项目工程-数控机加车间预测性维护"',
        )
        if wk == 8:
            old_data = (
                'DATA = os.path.join(ROOT, "analysis", "output", "cleaned_5min.csv")'
            )
            if old_data not in body:
                raise RuntimeError("W08 data_dir 配置接线源已漂移")
            body = body.replace(
                old_data,
                'DATA = os.path.join(HERE, CFG["data_dir"], "cleaned_5min.csv")',
            )
        # B1：把关键硬编码参数替换为 PARAMS[...] lookup（配置驱动）
        for old, new in CONFIG_SPEC[wk]["bindings"]:
            if old not in body:
                raise RuntimeError(
                    f"W{wk:02d} 配置绑定未命中（源已漂移）：{old[:60]!r}"
                )
            body = body.replace(old, new)
        main_py = (
            f"# -*- coding: utf-8 -*-\n"
            f"# W{wk:02d} {m['name']} —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）\n"
            f"# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）\n\n"
            + inject_config_after_imports(body)
        )
        main_path = os.path.join(d, "main.py")
        open(main_path, "w", encoding="utf-8").write(main_py)
        ruff = shutil.which("ruff")
        if not ruff:
            raise RuntimeError("生成工程入口需要ruff进行静态检查；请先安装ruff")
        for command in (
            [ruff, "format", main_path],
            [ruff, "check", "--fix", main_path],
            [ruff, "check", main_path],
        ):
            subprocess.run(command, check=True, capture_output=True, text=True)
        # B5：W13 额外落盘可部署极简工单 HTTP API（仅 stdlib）
        if wk == 13:
            open(os.path.join(d, "mock_api.py"), "w", encoding="utf-8").write(
                MOCK_API_W13
            )
    print(
        "[4] 检查 16 个工程目录，已有入口按原样保留→ 08-工程化项目/"
    )


# ---------- ⑤ B4：16 周工程真跑留档 _shots/（run.log + 图/CSV/JSON）----------
def build_shots():
    ok = 0
    for wk in range(1, 17):
        m = META[wk]
        d = os.path.join(DIR_PROJ, f"W{wk:02d}-{m['proj']}")
        shots = os.path.join(d, "_shots")
        os.makedirs(shots, exist_ok=True)
        r = subprocess.run(
            [PY, "main.py"], cwd=d, capture_output=True, text=True, timeout=300
        )
        log = r.stdout + ("\n[stderr]\n" + r.stderr if r.stderr else "")
        with open(os.path.join(shots, "run.log"), "w", encoding="utf-8") as f:
            f.write(
                f"# W{wk:02d} {m['name']} 工程真跑留档（pp03 实测，rc={r.returncode}）\n"
            )
            f.write(log)
        n_png = len([x for x in os.listdir(shots) if x.endswith(".png")])
        flag = "OK " if r.returncode == 0 else "ERR"
        print(
            f"[5] {flag} W{wk:02d} _shots/ rc={r.returncode}（run.log + {n_png} PNG）"
        )
        if r.returncode == 0:
            ok += 1
        else:
            print("    ---- stderr 前 8 行 ----")
            print("\n".join(r.stderr.splitlines()[:8]))
    print(f"[5] _shots/ 留档完成：{ok}/16 周 rc=0")
    return ok


# ---------- ⑥ B10：清理 __pycache__ / *.pyc（送审包 hygiene）----------
def cleanup_pycache():
    removed = 0
    for root in (
        DIR_PROJ,
        os.path.join(BASE, "工具"),
        DIR_CODE,
        os.path.join(BASE, "01-贯穿项目工程-数控机加车间预测性维护", "analysis"),
    ):
        for dirpath, dirnames, filenames in os.walk(root):
            if os.path.basename(dirpath) == "__pycache__":
                shutil.rmtree(dirpath, ignore_errors=True)
                removed += 1
                dirnames[:] = []
    print(f"[6] 已清理 __pycache__ 目录 ×{removed}（08/工具/07/analysis）")


if __name__ == "__main__":
    write_scripts()
    run_scripts()
    build_notebooks(None)
    build_projects()
    build_shots()
    cleanup_pycache()
    print(
        "\n全部完成：07 脚本 ×16 ｜ 运行截图 ×16 ｜ notebook ×48 ｜ 工程化项目 ×16（含 _shots/ 留档）"
    )
