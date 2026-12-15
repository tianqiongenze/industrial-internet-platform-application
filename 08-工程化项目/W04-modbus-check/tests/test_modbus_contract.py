"""W04 Modbus 寄存器解码与物理量程核对契约测试。"""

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


def test_default_six_registers_pass():
    res = _run_in(PROJ)
    assert res.returncode == 0, res.stderr
    assert "PASS" in res.stdout


def test_non_positive_scale_divisor_rejected(tmp_path: Path):
    shutil.copy2(PROJ / "main.py", tmp_path / "main.py")
    cfg = json.loads((PROJ / "config.json").read_text(encoding="utf-8"))
    cfg["params"]["scale_divisor"] = 0
    (tmp_path / "config.json").write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    res = _run_in(tmp_path)
    assert res.returncode != 0
