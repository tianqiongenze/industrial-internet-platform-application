"""W12 可视化大屏布局生成与规范校验工程契约测试。"""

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


def test_default_dashboard_config_passes() -> None:
    res = _run(PROJ / "config.json")
    assert res.returncode == 0, res.stderr
    assert "PASS" in res.stdout or "通过" in res.stdout or "widget" in res.stdout.lower()


def test_strict_widget_limit_detected(tmp_path: Path) -> None:
    cfg = json.loads((PROJ / "config.json").read_text(encoding="utf-8"))
    cfg["params"]["max_widgets"] = 1
    strict = tmp_path / "strict_config.json"
    strict.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    res = _run(strict)
    assert res.returncode == 2 and "组件数 ≤1：6 -> FAIL" in res.stdout
    assert not (tmp_path / "_shots" / "dashboard.json").exists()
