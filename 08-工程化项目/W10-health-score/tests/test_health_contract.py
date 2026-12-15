"""W10 设备健康度评估工程契约测试。"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PROJ = Path(__file__).resolve().parents[1]


def _run(env_extra: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [sys.executable, str(PROJ / "main.py"), "--config", str(PROJ / "config.json")],
        cwd=str(PROJ),
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )


def test_default_health_scores_reproducible() -> None:
    res = _run()
    assert res.returncode == 0, res.stderr
    for score in ("CNC-01: 92.7", "CNC-02: 35.1", "CNC-03: 95.0"):
        assert score in res.stdout, f"缺少基准健康度分值 {score}"


def test_live_input_without_output_dir_rejected() -> None:
    res = _run({"TELEMETRY_INPUT": "/tmp/fake_live.csv", "TELEMETRY_OUTPUT_DIR": ""})
    assert res.returncode != 0 and "现场导出模式须设置 TELEMETRY_OUTPUT_DIR" in res.stderr
