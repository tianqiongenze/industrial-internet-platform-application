"""贯穿项目工程端到端契约测试（离线可复现门禁）。"""

from __future__ import annotations

import ast
import importlib.util
import json
import threading
import urllib.request
from pathlib import Path
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_docker_compose_services_volumes_and_healthchecks():
    data = yaml.safe_load((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
    services = data.get("services", {})
    assert {"tdengine", "thingsboard", "workshop-app"} <= set(services.keys())
    for svc in ("tdengine", "thingsboard", "workshop-app"):
        assert services[svc].get("volumes"), f"{svc} 缺少持久化卷挂载"
        assert services[svc].get("healthcheck"), f"{svc} 缺少健康检查"
        assert services[svc].get("mem_limit"), f"{svc} 缺少 8GB 机房内存限幅"
    tb_env = services["thingsboard"].get("environment", {})
    assert tb_env.get("JAVA_OPTS") == "-Xms512m -Xmx1024m", "ThingsBoard 缺少 8GB 机房 JAVA_OPTS 限幅"
    tdengine = services["tdengine"]
    assert tdengine["hostname"] == tdengine["environment"]["TAOS_FQDN"]
    env_lines = (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
    compose_vars = {line.split("=", 1)[0] for line in env_lines if line and not line.startswith("#")}
    assert compose_vars == {"BIND_HOST"}, "示例文件不得暗示凭据已注入 Compose"


def test_tdengine_init_sql_schema_contracts():
    sql = (ROOT / "sql/tdengine_init.sql").read_text(encoding="utf-8")
    for token in (
        "CREATE DATABASE IF NOT EXISTS workshop",
        "CREATE STABLE IF NOT EXISTS cnc_telemetry",
        "CREATE STABLE IF NOT EXISTS workshop_aux",
        "cnc_01 USING cnc_telemetry",
        "cnc_02 USING cnc_telemetry",
        "cnc_03 USING cnc_telemetry",
        "spindle_speed",
        "vibration",
        "bearing_temp",
    ):
        assert token in sql, f"TDengine SQL 缺少关键定义: {token}"


def test_simulators_syntax_and_contracts():
    for rel in ("simulator/cnc_mqtt_simulator.py", "simulator/plc_modbus_simulator.py"):
        src = (ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(src, filename=rel)
        assert tree.body, f"{rel} AST 为空"
    plc_src = (ROOT / "simulator/plc_modbus_simulator.py").read_text(encoding="utf-8")
    assert "40001" in plc_src and "Int16" in plc_src
    mqtt_src = (ROOT / "simulator/cnc_mqtt_simulator.py").read_text(encoding="utf-8")
    assert "v1/devices/me/telemetry" in mqtt_src


def test_mqtt_device_tokens_come_from_process_environment(monkeypatch):
    simulator = _load_module("cnc_mqtt_simulator_test", ROOT / "simulator/cnc_mqtt_simulator.py")
    for suffix in ("CNC01", "CNC02", "CNC03"):
        monkeypatch.delenv(f"TB_TOKEN_{suffix}", raising=False)
    with pytest.raises(ValueError, match="TB_TOKEN_CNC01"):
        simulator.load_tokens()
    for suffix in ("CNC01", "CNC02", "CNC03"):
        monkeypatch.setenv(f"TB_TOKEN_{suffix}", f"test-only-{suffix}")
    assert simulator.load_tokens() == {
        "CNC-01": "test-only-CNC01",
        "CNC-02": "test-only-CNC02",
        "CNC-03": "test-only-CNC03",
    }


def test_analysis_baseline_outputs_reproducible():
    out = ROOT / "analysis/output"
    raw = pd.read_csv(out / "telemetry_7days.csv")
    assert len(raw) == 30240
    assert set(raw["device"].unique()) == {"CNC-01", "CNC-02", "CNC-03"}

    cleaned = pd.read_csv(out / "cleaned_5min.csv")
    assert len(cleaned) == 2016

    health = pd.read_csv(out / "health_1h.csv")
    assert not health.empty

    anomalies = pd.read_csv(out / "anomalies.csv")
    assert len(anomalies) == 1099
    assert int(anomalies["is_anomaly"].sum()) == 33


def test_cnc_mqtt_payload_uses_thingsboard_nested_schema():
    simulator = _load_module("cnc_mqtt_payload_test", ROOT / "simulator/cnc_mqtt_simulator.py")
    payload = simulator.build_tb_payload("CNC-01", ts=1734163200.5)
    assert set(payload.keys()) == {"ts", "values"}, "ThingsBoard 带时间戳遥测必须为 {ts, values} 嵌套结构"
    assert payload["ts"] == 1734163200500
    assert isinstance(payload["values"], dict)
    assert "ts" not in payload["values"], "ts 不得平铺在 values 内部"
    expected_keys = {"spindle_speed", "vibration", "bearing_temp", "motor_current", "feed_rate", "status"}
    assert expected_keys <= set(payload["values"].keys())


def test_plc_modbus_air_pressure_scaling_matches_industrial_064mpa():
    plc = _load_module("plc_modbus_scaling_test", ROOT / "simulator/plc_modbus_simulator.py")
    kpa_samples = []
    for _ in range(50):
        regs = plc.sample_registers()
        assert len(regs) == 6
        assert 5500 <= regs[2] <= 7300, f"40003 气压寄存器值 {regs[2]} 偏离 6400 (kPa×10)"
        decoded = plc.decode_registers(regs)
        kpa_samples.append(decoded["air_pressure_kpa"])
    mean_kpa = sum(kpa_samples) / len(kpa_samples)
    assert 600.0 <= mean_kpa <= 680.0, f"解码气压均值 {mean_kpa} kPa 偏离标准 0.64 MPa (640 kPa)"


def test_workshop_app_http_workorders_lifecycle(monkeypatch):
    monkeypatch.setenv("WORKSHOP_QUIET", "1")
    app_mod = _load_module("workshop_app_test", ROOT / "workshop_app/app.py")
    server, store = app_mod.create_server("127.0.0.1", 0, ":memory:")
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(f"{base}/health", timeout=3) as resp:
            assert resp.status == 200
            assert json.loads(resp.read().decode("utf-8"))["status"] == "ok"

        req_body = json.dumps({
            "alarm_id": "ALM-CNC02-001",
            "device": "CNC-02",
            "type": "spindle_overheat",
            "severity": "P1",
            "desc": "主轴轴承温度超限",
            "assignee_team": "机加班组A",
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{base}/api/workorders",
            data=req_body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with opener.open(req, timeout=3) as resp:
            assert resp.status == 201
            created = json.loads(resp.read().decode("utf-8"))
            assert created["created"] is True
            order_id = created["workorder"]["id"]
            assert created["workorder"]["status"] == "CREATED"

        # 幂等去重校验：同一 alarm_id 重投不重复建单
        req_dup = urllib.request.Request(
            f"{base}/api/workorders",
            data=req_body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with opener.open(req_dup, timeout=3) as resp:
            assert resp.status == 200
            dup = json.loads(resp.read().decode("utf-8"))
            assert dup["created"] is False
            assert dup["workorder"]["id"] == order_id

        # 状态机流转 CREATED -> DISPATCHED
        trans_req = urllib.request.Request(
            f"{base}/api/workorders/{order_id}/transition",
            data=json.dumps({"status": "DISPATCHED"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with opener.open(trans_req, timeout=3) as resp:
            assert resp.status == 200
            assert json.loads(resp.read().decode("utf-8"))["workorder"]["status"] == "DISPATCHED"

        # 查询列表
        with opener.open(f"{base}/api/workorders?device=CNC-02", timeout=3) as resp:
            assert resp.status == 200
            listing = json.loads(resp.read().decode("utf-8"))
            assert listing["count"] == 1
            assert listing["items"][0]["status"] == "DISPATCHED"
    finally:
        server.shutdown()
        server.server_close()
        store.close()
