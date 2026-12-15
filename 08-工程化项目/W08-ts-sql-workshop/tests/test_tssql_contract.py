"""W08 时序SQL工坊工程契约测试。"""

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


def test_default_ts_sql_workshop_runs():
    res = _run_in(PROJ)
    assert res.returncode == 0, res.stderr
    assert "2016" in res.stdout or "CNC-02" in res.stdout


def test_missing_data_dir_fails_explicitly(tmp_path: Path):
    shutil.copy2(PROJ / "main.py", tmp_path / "main.py")
    cfg = json.loads((PROJ / "config.json").read_text(encoding="utf-8"))
    cfg["data_dir"] = str(tmp_path / "non_existent_dir")
    (tmp_path / "config.json").write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    res = _run_in(tmp_path)
    assert res.returncode != 0
