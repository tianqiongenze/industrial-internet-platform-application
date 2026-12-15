# -*- coding: utf-8 -*-
"""启明智造·数控机加车间轻量级工单闭环服务（workshop-app）。

对应课程：第 7 周（规则链工单联动）与第 13 周（工单状态机应用层）。
设计目标：
  1. 零第三方依赖（仅使用 Python 标准库），既可在 Docker `python:3.11-slim` 容器内直接运行，
     也可在高职机房无 Docker 环境下以 `python workshop_app/app.py` 一键启动；
  2. 默认监听 `0.0.0.0:18080`，使 ThingsBoard 容器内规则链 REST API Call 节点
     `POST http://workshop-app:18080/api/workorders` 100% 容器内可达；
  3. 内置 SQLite 持久化（支持 `:memory:` 单测模式）、幂等键去重（`alarm_id`）及状态机流转。
"""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

VALID_TRANSITIONS: dict[str, set[str]] = {
    "CREATED": {"DISPATCHED", "CANCELLED"},
    "DISPATCHED": {"IN_PROGRESS", "CANCELLED"},
    "IN_PROGRESS": {"RESOLVED"},
    "RESOLVED": {"CLOSED", "IN_PROGRESS"},
    "CLOSED": set(),
    "CANCELLED": set(),
}


class WorkOrderStore:
    """线程安全的轻量级 SQLite 工单存储。"""

    def __init__(self, db_path: str = ":memory:") -> None:
        self.db_path = db_path
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS workorders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_no TEXT UNIQUE NOT NULL,
                    alarm_id TEXT UNIQUE,
                    device TEXT NOT NULL,
                    alarm_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    description TEXT NOT NULL,
                    assignee_team TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'CREATED',
                    created_at INTEGER NOT NULL,
                    updated_at INTEGER NOT NULL
                )
                """
            )
            self._conn.commit()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def create(self, payload: dict[str, Any]) -> tuple[dict[str, Any], bool]:
        device = str(payload.get("device") or "").strip()
        alarm_type = str(payload.get("type") or payload.get("alarm_type") or "").strip()
        if not device or not alarm_type:
            raise ValueError("缺少必填字段: device 与 type")

        severity = str(payload.get("severity") or "P2").strip()
        desc = str(payload.get("desc") or payload.get("description") or "").strip()
        assignee = str(payload.get("assignee_team") or "机加班组A").strip()
        alarm_id = payload.get("alarm_id")
        alarm_id_str = str(alarm_id).strip() if alarm_id is not None and str(alarm_id).strip() else None
        now_ms = int(time.time() * 1000)

        with self._lock:
            if alarm_id_str:
                existing = self._conn.execute(
                    "SELECT * FROM workorders WHERE alarm_id = ?", (alarm_id_str,)
                ).fetchone()
                if existing:
                    return dict(existing), False

            count = self._conn.execute("SELECT COUNT(*) FROM workorders").fetchone()[0] + 1
            order_no = f"WO-{time.strftime('%Y%m%d')}-{count:04d}"
            cur = self._conn.execute(
                """
                INSERT INTO workorders
                    (order_no, alarm_id, device, alarm_type, severity, description, assignee_team, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'CREATED', ?, ?)
                """,
                (order_no, alarm_id_str, device, alarm_type, severity, desc, assignee, now_ms, now_ms),
            )
            self._conn.commit()
            row = self._conn.execute("SELECT * FROM workorders WHERE id = ?", (cur.lastrowid,)).fetchone()
            return dict(row), True

    def list_orders(self, device: str | None = None, status: str | None = None) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if device:
            clauses.append("device = ?")
            params.append(device)
        if status:
            clauses.append("status = ?")
            params.append(status)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._lock:
            rows = self._conn.execute(
                f"SELECT * FROM workorders {where} ORDER BY id DESC LIMIT 200", params
            ).fetchall()
            return [dict(r) for r in rows]

    def transition(self, order_id: int, target_status: str) -> dict[str, Any]:
        target = target_status.strip().upper()
        with self._lock:
            row = self._conn.execute("SELECT * FROM workorders WHERE id = ?", (order_id,)).fetchone()
            if not row:
                raise KeyError(f"工单不存在: {order_id}")
            current = row["status"]
            if target not in VALID_TRANSITIONS.get(current, set()):
                raise ValueError(f"非法状态流转: {current} -> {target}")
            now_ms = int(time.time() * 1000)
            self._conn.execute(
                "UPDATE workorders SET status = ?, updated_at = ? WHERE id = ?",
                (target, now_ms, order_id),
            )
            self._conn.commit()
            updated = self._conn.execute("SELECT * FROM workorders WHERE id = ?", (order_id,)).fetchone()
            return dict(updated)


def make_handler(store: WorkOrderStore) -> type[BaseHTTPRequestHandler]:
    class WorkshopHandler(BaseHTTPRequestHandler):
        server_version = "WorkshopApp/1.0"

        def log_message(self, format: str, *args: Any) -> None:
            if os.getenv("WORKSHOP_QUIET") != "1":
                super().log_message(format, *args)

        def _send_json(self, code: int, body: dict[str, Any]) -> None:
            raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                return {}
            data = self.rfile.read(length).decode("utf-8")
            parsed = json.loads(data)
            if not isinstance(parsed, dict):
                raise ValueError("JSON 请求体必须为对象")
            return parsed

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/health":
                self._send_json(HTTPStatus.OK, {"status": "ok", "service": "workshop-app"})
                return
            if parsed.path == "/api/workorders":
                qs = parse_qs(parsed.query)
                device = qs.get("device", [None])[0]
                status = qs.get("status", [None])[0]
                items = store.list_orders(device=device, status=status)
                self._send_json(HTTPStatus.OK, {"count": len(items), "items": items})
                return
            self._send_json(HTTPStatus.NOT_FOUND, {"error": f"未找到路径: {parsed.path}"})

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/api/workorders":
                try:
                    payload = self._read_json()
                    order, created = store.create(payload)
                except (ValueError, json.JSONDecodeError) as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                code = HTTPStatus.CREATED if created else HTTPStatus.OK
                self._send_json(code, {"created": created, "workorder": order})
                return

            parts = [p for p in parsed.path.split("/") if p]
            if len(parts) == 4 and parts[0] == "api" and parts[1] == "workorders" and parts[3] == "transition":
                try:
                    order_id = int(parts[2])
                    payload = self._read_json()
                    updated = store.transition(order_id, str(payload.get("status") or ""))
                except KeyError as exc:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
                    return
                except (ValueError, json.JSONDecodeError) as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                self._send_json(HTTPStatus.OK, {"workorder": updated})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": f"未找到路径: {parsed.path}"})

    return WorkshopHandler


def create_server(host: str = "0.0.0.0", port: int = 18080, db_path: str = ":memory:") -> tuple[ThreadingHTTPServer, WorkOrderStore]:
    store = WorkOrderStore(db_path=db_path)
    server = ThreadingHTTPServer((host, port), make_handler(store))
    return server, store


def main() -> None:
    parser = argparse.ArgumentParser(description="启明智造车间工单闭环服务（workshop-app）")
    parser.add_argument("--host", default=os.getenv("WORKSHOP_HOST", "0.0.0.0"))
    parser.add_argument("--port", type=int, default=int(os.getenv("WORKSHOP_PORT", "18080")))
    parser.add_argument("--db", default=os.getenv("WORKSHOP_DB", "/tmp/workshop_workorders.sqlite3"))
    args = parser.parse_args()
    server, store = create_server(args.host, args.port, args.db)
    print(f"[OK] workshop-app 已启动: http://{args.host}:{args.port} (DB={args.db})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nworkshop-app 已停止")
    finally:
        server.server_close()
        store.close()


if __name__ == "__main__":
    main()
