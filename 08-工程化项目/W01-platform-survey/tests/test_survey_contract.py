"""W01 平台调研加权评分工程契约测试。"""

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


def test_default_config_runs_and_recommends():
    res = _run_in(PROJ)
    assert res.returncode == 0, res.stderr
    assert "ThingsBoard" in res.stdout
    assert "4.80" in res.stdout


def test_invalid_weight_sum_is_rejected(tmp_path: Path):
    shutil.copy2(PROJ / "main.py", tmp_path / "main.py")
    cfg = json.loads((PROJ / "config.json").read_text(encoding="utf-8"))
    cfg["params"]["weights"]["功能评分"] = 0.9
    (tmp_path / "config.json").write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    res = _run_in(tmp_path)
    assert res.returncode != 0
