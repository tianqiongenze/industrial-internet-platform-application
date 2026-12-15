"""W13 教学 Mock 服务的本机 HTTP 契约测试。"""

import json
import socket
import subprocess
import sys
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class WorkorderHttpContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            cls.port = sock.getsockname()[1]
        cls.server = subprocess.Popen(
            [sys.executable, str(ROOT / "mock_api.py"), "--port", str(cls.port)],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        cls.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _ in range(50):
            if cls.server.poll() is not None:
                raise RuntimeError(f"Mock API exited: {cls.server.returncode}")
            try:
                status, _ = cls.request("GET", "/health")
                if status == 200:
                    return
            except (OSError, TimeoutError):
                time.sleep(0.1)
        raise RuntimeError("Mock API did not become ready")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.terminate()
        try:
            cls.server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cls.server.kill()
            cls.server.wait(timeout=5)
        if cls.server.stderr is not None:
            cls.server.stderr.close()

    @classmethod
    def request(cls, method: str, path: str, payload: dict | None = None) -> tuple[int, dict]:
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{cls.port}{path}",
            data=data,
            method=method,
            headers={"Content-Type": "application/json"},
        )
        try:
            with cls.opener.open(req, timeout=2) as response:
                return response.status, json.loads(response.read())
        except urllib.error.HTTPError as error:
            with error:
                return error.code, json.loads(error.read())

    def test_order_lifecycle_and_idempotency(self) -> None:
        self.assertEqual(self.request("POST", "/workorders", {})[0], 400)
        code, created = self.request(
            "POST",
            "/workorders",
            {"alarm_id": "W13-TEST-1", "device": "CNC-02", "severity": "CRITICAL"},
        )
        self.assertEqual(code, 201)
        order_id = created["orderId"]
        code, duplicate = self.request("POST", "/workorders", {"alarm_id": "W13-TEST-1"})
        self.assertEqual((code, duplicate["orderId"]), (200, order_id))
        self.assertEqual(self.request("POST", f"/workorders/{order_id}/close", {})[0], 409)
        code, taken = self.request("POST", f"/workorders/{order_id}/take", {"team": "维修一组"})
        self.assertEqual((code, taken["status"]), (200, "处理中"))
        code, closed = self.request("POST", f"/workorders/{order_id}/close", {})
        self.assertEqual((code, closed["status"]), (200, "已闭环"))
        self.assertIsInstance(closed["kpi_min"], float)
        self.assertEqual(self.request("POST", f"/workorders/{order_id}/close", {})[0], 409)
        code, listing = self.request("GET", "/workorders")
        self.assertEqual(code, 200)
        self.assertIn(order_id, {order["orderId"] for order in listing["orders"]})

    def test_w12_open_list_contract(self) -> None:
        self.assertEqual(self.request("GET", "/api/workorders?status=unsupported")[0], 400)
        code, created = self.request(
            "POST", "/workorders", {"alarm_id": "W13-TEST-W12", "device": "CNC-02"}
        )
        self.assertEqual(code, 201)
        order_id = created["orderId"]
        code, listing = self.request("GET", "/api/workorders?status=open")
        self.assertEqual(code, 200)
        self.assertIn(order_id, {order["orderId"] for order in listing["orders"]})
        self.assertEqual(self.request("POST", f"/workorders/{order_id}/take", {"team": "A组"})[0], 200)
        self.assertEqual(self.request("POST", f"/workorders/{order_id}/close", {})[0], 200)
        code, listing = self.request("GET", "/api/workorders?status=open")
        self.assertEqual(code, 200)
        self.assertNotIn(order_id, {order["orderId"] for order in listing["orders"]})

    def test_responsive_app_served_as_utf8(self) -> None:
        with self.opener.open(f"http://127.0.0.1:{self.port}/app", timeout=2) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers.get_content_charset(), "utf-8")
            page = response.read().decode("utf-8")
        self.assertIn('name="viewport"', page)
        self.assertIn("工单闭环", page)
        self.assertIn("/workorders", page)


if __name__ == "__main__":
    unittest.main()
