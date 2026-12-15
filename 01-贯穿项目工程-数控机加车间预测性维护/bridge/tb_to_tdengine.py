"""Poll ThingsBoard telemetry and persist complete CNC samples to TDengine.

Teaching single-process bridge. Checkpoints advance only after TDengine accepts SQL.
"""

from __future__ import annotations

import argparse
import math
import os
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import requests

KEYS = ("spindle_speed", "vibration", "bearing_temp", "motor_current", "feed_rate", "status")
TABLES = {"CNC-01": "cnc_01", "CNC-02": "cnc_02", "CNC-03": "cnc_03"}


@dataclass(frozen=True)
class Settings:
    tb_url: str
    tb_user: str
    tb_password: str
    td_url: str
    td_user: str
    td_password: str
    start_ts: int
    state_file: Path
    interval: float

    @classmethod
    def from_env(cls) -> Settings:
        required = ("TB_USER", "TB_PASSWORD", "TD_USER", "TD_PASSWORD", "BRIDGE_START_TS")
        missing = [key for key in required if not os.getenv(key)]
        if missing:
            raise ValueError("Missing environment variables: " + ", ".join(missing))
        return cls(
            tb_url=os.getenv("TB_URL", "http://127.0.0.1:8080").rstrip("/"),
            tb_user=os.environ["TB_USER"],
            tb_password=os.environ["TB_PASSWORD"],
            td_url=os.getenv("TD_URL", "http://127.0.0.1:6041").rstrip("/"),
            td_user=os.environ["TD_USER"],
            td_password=os.environ["TD_PASSWORD"],
            start_ts=int(os.environ["BRIDGE_START_TS"]),
            state_file=Path(os.getenv("BRIDGE_STATE_FILE", "bridge/state.sqlite3")),
            interval=float(os.getenv("BRIDGE_INTERVAL", "5")),
        )


def td_sql(session: requests.Session, cfg: Settings, sql: str) -> dict[str, Any]:
    response = session.post(
        cfg.td_url + "/rest/sql/workshop",
        data=sql.encode("utf-8"),
        auth=(cfg.td_user, cfg.td_password),
        headers={"Content-Type": "text/plain; charset=utf-8"},
        timeout=(3, 10),
    )
    response.raise_for_status()
    result = cast(dict[str, Any], response.json())
    if result.get("code") != 0:
        raise RuntimeError(f"TDengine SQL failed: {result.get('code')} {result.get('desc', '')}")
    return result


def tb_login(session: requests.Session, cfg: Settings) -> str:
    response = session.post(
        cfg.tb_url + "/api/auth/login",
        json={"username": cfg.tb_user, "password": cfg.tb_password},
        timeout=(3, 10),
    )
    response.raise_for_status()
    token = response.json().get("token")
    if not isinstance(token, str) or not token:
        raise RuntimeError("ThingsBoard login returned no token")
    return token


def tb_devices(session: requests.Session, cfg: Settings, token: str) -> dict[str, str]:
    found: dict[str, str] = {}
    page = 0
    while True:
        response = session.get(
            cfg.tb_url + "/api/tenant/devices",
            params={"pageSize": 100, "page": page},
            headers={"X-Authorization": "Bearer " + token},
            timeout=(3, 10),
        )
        response.raise_for_status()
        data = response.json()
        for device in data.get("data", []):
            name = device.get("name")
            if name in TABLES:
                found[name] = device["id"]["id"]
        if len(found) == len(TABLES) or not data.get("hasNext", False):
            break
        page += 1
    if set(found) != set(TABLES):
        raise RuntimeError("ThingsBoard devices missing: " + ", ".join(sorted(set(TABLES) - set(found))))
    return found


def tb_samples(session: requests.Session, cfg: Settings, token: str, device_id: str, start: int, end: int) -> list[tuple[int, dict[str, Any]]]:
    response = session.get(
        cfg.tb_url + f"/api/plugins/telemetry/DEVICE/{device_id}/values/timeseries",
        params={"keys": ",".join(KEYS), "startTs": str(start), "endTs": str(end), "limit": "1000", "agg": "NONE", "orderBy": "ASC"},
        headers={"X-Authorization": "Bearer " + token},
        timeout=(3, 10),
    )
    response.raise_for_status()
    grouped: dict[int, dict[str, Any]] = {}
    for key, values in response.json().items():
        if key not in KEYS:
            continue
        for item in values:
            ts = int(item["ts"])
            grouped.setdefault(ts, {})[key] = item["value"]
    samples = []
    for ts in sorted(grouped):
        if set(KEYS) - set(grouped[ts]):
            raise RuntimeError(f"Incomplete ThingsBoard telemetry at {ts}; checkpoint not advanced")
        samples.append((ts, grouped[ts]))
    return samples


def insert_sql(device: str, ts: int, values: dict[str, Any]) -> str:
    if device not in TABLES or ts < 0:
        raise ValueError("Invalid device or timestamp")
    numbers = []
    for key in KEYS[:-1]:
        value = float(values[key])
        if not math.isfinite(value):
            raise ValueError(f"Non-finite telemetry: {key}")
        numbers.append(str(value))
    status = str(values["status"])
    if status not in {"running", "idle", "alarm"}:
        raise ValueError("Invalid machine status")
    return f"INSERT INTO workshop.{TABLES[device]} VALUES ({ts}, {', '.join(numbers)}, '{status}')"


def run_once(session: requests.Session, cfg: Settings, db: sqlite3.Connection) -> int:
    token = tb_login(session, cfg)
    devices = tb_devices(session, cfg, token)
    end = int(time.time() * 1000)
    total = 0
    for name, device_id in devices.items():
        row = db.execute("SELECT ts FROM checkpoint WHERE device=?", (name,)).fetchone()
        start = (row[0] + 1) if row else cfg.start_ts
        for ts, values in tb_samples(session, cfg, token, device_id, start, end):
            td_sql(session, cfg, insert_sql(name, ts, values))
            db.execute("INSERT INTO checkpoint(device,ts) VALUES (?,?) ON CONFLICT(device) DO UPDATE SET ts=excluded.ts", (name, ts))
            db.commit()
            total += 1
    return total


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true", help="Run one polling cycle for validation")
    args = parser.parse_args()
    cfg = Settings.from_env()
    cfg.state_file.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(cfg.state_file) as db, requests.Session() as session:
        db.execute("CREATE TABLE IF NOT EXISTS checkpoint (device TEXT PRIMARY KEY, ts INTEGER NOT NULL)")
        while True:
            try:
                count = run_once(session, cfg, db)
                print(f"bridge samples written={count}", flush=True)
            except (requests.RequestException, RuntimeError, ValueError) as exc:
                print(f"bridge cycle failed: {exc}", flush=True)
                if args.once:
                    raise
            if args.once:
                break
            time.sleep(cfg.interval)


if __name__ == "__main__":
    main()
