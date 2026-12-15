"""Contract checks for the teaching bridge's failure and replay behavior."""

import sqlite3
import csv
import tempfile
import unittest
from pathlib import Path
from typing import Any, cast

import requests

from tb_to_tdengine import Settings, insert_sql, run_once, tb_samples
from export_tdengine import export


class Response:
    def __init__(self, body: dict[str, Any], fail: bool = False) -> None:
        self.body = body
        self.fail = fail

    def raise_for_status(self) -> None:
        if self.fail:
            raise RuntimeError("simulated HTTP failure")

    def json(self) -> dict[str, Any]:
        return self.body


class Session:
    def __init__(self, fail_td: bool = False) -> None:
        self.fail_td = fail_td
        self.sql: list[str] = []

    def post(self, url: str, **kwargs: Any) -> Response:
        if url.endswith("/api/auth/login"):
            return Response({"token": "test-jwt"})
        self.sql.append(kwargs["data"].decode())
        return Response({"code": 1 if self.fail_td else 0, "desc": "simulated"})

    def get(self, url: str, **kwargs: Any) -> Response:
        if url.endswith("/api/tenant/devices"):
            return Response({"data": [{"name": name, "id": {"id": name}} for name in ("CNC-01", "CNC-02", "CNC-03")], "hasNext": False})
        if "/values/timeseries" in url:
            if int(kwargs["params"]["startTs"]) > 1000:
                return Response({})
            return Response({key: [{"ts": 1000, "value": value}] for key, value in {
                "spindle_speed": 3000, "vibration": 1.5, "bearing_temp": 45,
                "motor_current": 12, "feed_rate": 80, "status": "running",
            }.items()})
        raise AssertionError(url)


class BridgeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE checkpoint (device TEXT PRIMARY KEY, ts INTEGER NOT NULL)")
        self.cfg = Settings("http://tb", "u", "p", "http://td", "u", "p", 0, Path(":memory:"), 1)

    def tearDown(self) -> None:
        self.db.close()

    def test_replay_after_td_failure(self) -> None:
        with self.assertRaises(RuntimeError):
            run_once(cast(requests.Session, Session(fail_td=True)), self.cfg, self.db)
        self.assertEqual(self.db.execute("SELECT count(*) FROM checkpoint").fetchone()[0], 0)
        session = Session()
        self.assertEqual(run_once(cast(requests.Session, session), self.cfg, self.db), 3)
        self.assertEqual(len(session.sql), 3)
        self.assertEqual(self.db.execute("SELECT count(*) FROM checkpoint").fetchone()[0], 3)
        self.assertEqual(run_once(cast(requests.Session, session), self.cfg, self.db), 0)
        self.assertEqual(len(session.sql), 3)

    def test_sql_rejects_unsafe_values(self) -> None:
        values = dict(spindle_speed=3000, vibration=float("nan"), bearing_temp=45,
                      motor_current=12, feed_rate=80, status="running")
        with self.assertRaises(ValueError):
            insert_sql("CNC-01", 1000, values)
        values["vibration"] = 1.5
        values["status"] = "running'; DROP TABLE workshop.cnc_01;--"
        with self.assertRaises(ValueError):
            insert_sql("CNC-01", 1000, values)

    def test_export_contract_and_empty_guard(self) -> None:
        class QuerySession(Session):
            def post(self, url: str, **kwargs: Any) -> Response:
                sql = kwargs["data"].decode()
                if "workshop.cnc_01" in sql:
                    return Response({"code": 0, "data": [["2026-12-09 08:00:00.000", 3000, 1.5, 45, 12, 80, "running"]]})
                return Response({"code": 0, "data": []})

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "live.csv"
            self.assertEqual(export(cast(requests.Session, QuerySession()), self.cfg, path), 1)
            with path.open(encoding="utf-8-sig", newline="") as file:
                row = next(csv.DictReader(file))
            self.assertEqual(row["device"], "CNC-01")
            self.assertEqual(row["vibration"], "1.5")
            before = path.read_bytes()
            with self.assertRaises(RuntimeError):
                export(cast(requests.Session, Session()), self.cfg, path)
            self.assertEqual(path.read_bytes(), before)

    def test_partial_telemetry_stops_checkpoint(self) -> None:
        class PartialSession(Session):
            def get(self, url: str, **kwargs: Any) -> Response:
                if "/values/timeseries" in url:
                    return Response({"vibration": [{"ts": 1000, "value": 1.5}]})
                return super().get(url, **kwargs)

        with self.assertRaisesRegex(RuntimeError, "Incomplete ThingsBoard telemetry"):
            tb_samples(cast(requests.Session, PartialSession()), self.cfg, "token", "CNC-01", 0, 2000)


if __name__ == "__main__":
    unittest.main()
