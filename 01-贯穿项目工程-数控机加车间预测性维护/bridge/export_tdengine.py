"""Export live TDengine CNC telemetry to the W09–W11 CSV input contract."""

from __future__ import annotations

import argparse
import csv
import os
import tempfile
from pathlib import Path

import requests

from tb_to_tdengine import KEYS, Settings, TABLES, td_sql


def export(session: requests.Session, cfg: Settings, output: Path) -> int:
    rows: list[dict[str, object]] = []
    for device, table in TABLES.items():
        offset = 0
        while True:
            sql = (
                "SELECT ts, spindle_speed, vibration, bearing_temp, motor_current, "
                f"feed_rate, status FROM workshop.{table} ORDER BY ts LIMIT 1000 OFFSET {offset}"
            )
            result = td_sql(session, cfg, sql)
            batch = result.get("data", [])
            if not isinstance(batch, list):
                raise ValueError("TDengine returned invalid query rows")
            for values in batch:
                if len(values) != 7:
                    raise ValueError("TDengine telemetry column count mismatch")
                rows.append(dict(zip(("ts",) + KEYS, values), device=device))
            if len(batch) < 1000:
                break
            offset += len(batch)
    if not rows:
        raise RuntimeError("TDengine has no telemetry; export refused to overwrite CSV")
    rows.sort(key=lambda row: (str(row["ts"]), str(row["device"])))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8-sig", newline="", dir=output.parent, delete=False) as tmp:
        name = tmp.name
        writer = csv.DictWriter(tmp, fieldnames=("ts", "device") + KEYS)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(name, output)
    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Explicit CSV path; replaces only after nonempty export")
    args = parser.parse_args()
    cfg = Settings.from_env()
    with requests.Session() as session:
        count = export(session, cfg, args.output)
    print(f"TDengine rows exported={count} path={args.output}")


if __name__ == "__main__":
    main()
