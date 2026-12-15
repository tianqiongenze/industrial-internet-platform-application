"""W09 数据清洗与降采样工程契约测试。"""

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


def test_default_cleaning_reproduces_baseline_counts() -> None:
    res = _run(PROJ / "config.json")
    assert res.returncode == 0, res.stderr
    assert "2016" in res.stdout
    assert "振动缺失 103/103、量程外 46/46" in res.stdout


def test_higher_vib_max_runs_cleanly(tmp_path: Path) -> None:
    cfg = json.loads((PROJ / "config.json").read_text(encoding="utf-8"))
    cfg["params"]["vib_max"] = 15.0
    custom = tmp_path / "custom_config.json"
    custom.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    res = _run(custom)
    assert res.returncode == 0, res.stderr
    assert "2016" in res.stdout
    assert "VIB_MAX=15.0：聚合后 2016 行" in res.stdout
    assert (tmp_path / "_shots" / "cleaned_5min_w09.csv").is_file()
