"""W07 告警状态机防抖与迟滞仿真契约测试。"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

PROJ = Path(__file__).resolve().parents[1]


def _run_in(workdir: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(workdir / "main.py")],
        cwd=str(workdir),
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_default_alarm_state_machine_passes() -> None:
    res = _run_in(PROJ)
    assert res.returncode == 0, res.stderr
    assert "10:11:00  TRIGGER" in res.stdout
    assert "10:21:40  CLEAR" in res.stdout


def test_unattainable_threshold_fails_assertions(tmp_path: Path) -> None:
    shutil.copy2(PROJ / "main.py", tmp_path / "main.py")
    cfg = json.loads((PROJ / "config.json").read_text(encoding="utf-8"))
    cfg["params"]["trig"] = 999.0
    (tmp_path / "config.json").write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    res = _run_in(tmp_path)
    assert res.returncode == 2
