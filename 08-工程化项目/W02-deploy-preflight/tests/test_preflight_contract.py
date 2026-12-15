"""W02 静态预检契约：失败与待核不得误判为可部署。"""

import json
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml


SOURCE = Path(__file__).resolve().parents[1]
COURSE = SOURCE.parents[1]
COMPOSE = COURSE / "01-贯穿项目工程-数控机加车间预测性维护/docker-compose.yml"


class PreflightContractTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.project = root / "08-工程化项目/W02-deploy-preflight"
        self.project.mkdir(parents=True)
        shutil.copy2(SOURCE / "main.py", self.project / "main.py")
        self.compose = root / "01-贯穿项目工程-数控机加车间预测性维护/docker-compose.yml"
        self.compose.parent.mkdir(parents=True)
        shutil.copy2(COMPOSE, self.compose)
        self.config = json.loads((SOURCE / "config.json").read_text(encoding="utf-8"))
        self.config["params"]["ports"] = []
        self.config["params"]["min_free_gb"] = 0

    def run_check(self):
        (self.project / "config.json").write_text(
            json.dumps(self.config, ensure_ascii=False), encoding="utf-8"
        )
        return subprocess.run(
            [sys.executable, str(self.project / "main.py")],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

    def test_current_compose_passes_static_checks(self):
        result = self.run_check()
        out = result.stdout
        self.assertIn("双服务数据卷声明与挂载：PASS", out)
        if shutil.which("docker-compose"):
            self.assertEqual(result.returncode, 0)
            self.assertIn("静态预检PASS", out)
        else:
            self.assertEqual(result.returncode, 3)
            self.assertIn("REVIEW", out)
        self.assertIn("Docker数据卷磁盘", out)

    def test_missing_tdengine_volume_is_fail(self):
        data = yaml.safe_load(self.compose.read_text(encoding="utf-8"))
        data["services"]["tdengine"]["volumes"] = []
        self.compose.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
        result = self.run_check()
        out = result.stdout
        self.assertIn("双服务数据卷声明与挂载：FAIL", out)
        self.assertIn("结论： FAIL", out)
        self.assertEqual(result.returncode, 2)

    def test_occupied_port_requires_review(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
            self.config["params"]["ports"] = [port]
            result = self.run_check()
            out = result.stdout
        self.assertIn(f"端口 {port}", out)
        self.assertIn("结论： REVIEW", out)
        self.assertEqual(result.returncode, 3)

    def test_disk_threshold_failure(self):
        self.config["params"]["min_free_gb"] = 999999999
        result = self.run_check()
        out = result.stdout
        self.assertIn("磁盘容量", out)
        self.assertIn("结论： FAIL", out)
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
