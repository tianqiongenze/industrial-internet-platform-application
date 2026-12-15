"""W11 孤立森林异常检测工程契约测试。"""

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
        timeout=60,
    )


def test_default_iforest_reproduces_33_anomalies() -> None:
    res = _run(PROJ / "config.json")
    assert res.returncode == 0, res.stderr
    assert "33" in res.stdout
    assert "97.0%" in res.stdout or "0.599" in res.stdout


def test_custom_seed_executes_successfully(tmp_path: Path) -> None:
    cfg = json.loads((PROJ / "config.json").read_text(encoding="utf-8"))
    cfg["params"]["n_trees"] = 20
    cfg["params"]["seed"] = 7
    custom = tmp_path / "fast_config.json"
    custom.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    res = _run(custom)
    assert res.returncode == 0, res.stderr
    assert "实际树数 20，种子 7" in res.stdout
    assert (tmp_path / "_shots" / "w11_iforest.png").is_file()
