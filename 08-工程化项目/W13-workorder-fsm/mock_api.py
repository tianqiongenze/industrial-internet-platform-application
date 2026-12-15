# -*- coding: utf-8 -*-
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
