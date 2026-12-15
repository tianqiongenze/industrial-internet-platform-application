"""W06 云端反控安全校验工程契约测试。"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROJ = Path(__file__).resolve().parents[1]


def _run(cfg_path: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(PROJ / "main.py"), "--config", str(cfg_path)],
        cwd=str(PROJ),
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_default_rpc_safety_rules_pass() -> None:
    res = _run(PROJ / "config.json")
    assert res.returncode == 0, res.stderr
    assert "拒绝" in res.stdout or "DENY" in res.stdout or "PASS" in res.stdout


def test_custom_rate_bounds_loaded(tmp_path: Path) -> None:
    cfg = json.loads((PROJ / "config.json").read_text(encoding="utf-8"))
    cfg["params"]["rate_min"] = 10
    cfg["params"]["rate_max"] = 100
    custom = tmp_path / "custom_config.json"
    custom.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    res = _run(custom)
    assert res.returncode == 0, res.stderr
    assert "   120) -> ack=False" in res.stdout and "   100) -> ack=True" in res.stdout
