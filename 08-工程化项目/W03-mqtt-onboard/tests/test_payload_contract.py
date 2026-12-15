"""W03 离线载荷契约；不替代真实 MQTT 发布与平台验收。"""

import contextlib
import io
import json
import runpy
import shutil
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1]
KEYS = {"spindle_speed", "vibration", "bearing_temp", "motor_current", "feed_rate", "status"}


class PayloadContractTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name)
        shutil.copy2(SOURCE / "main.py", self.project / "main.py")
        self.config = json.loads((SOURCE / "config.json").read_text(encoding="utf-8"))

    def execute(self):
        (self.project / "config.json").write_text(
            json.dumps(self.config, ensure_ascii=False), encoding="utf-8"
        )
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = runpy.run_path(str(self.project / "main.py"))
        return result, output.getvalue()

    def test_seed_reproduces_ten_payloads(self):
        first, _ = self.execute()
        second, _ = self.execute()
        self.assertEqual(first["rows"], second["rows"])
        self.assertEqual(len(first["rows"]), 10)
        self.assertTrue(all(KEYS <= row.keys() for row in first["rows"]))

    def test_degradation_is_comparable_under_same_seed(self):
        self.config["params"]["degrade"] = 0
        normal, _ = self.execute()
        self.config["params"]["degrade"] = 0.2
        degraded, _ = self.execute()
        for base, changed in zip(normal["rows"], degraded["rows"]):
            if base["status"] == "running":
                self.assertGreater(changed["vibration"], base["vibration"])
                self.assertGreater(changed["bearing_temp"], base["bearing_temp"])

    def test_invalid_topic_is_rejected(self):
        self.config["params"]["topic"] = "bad/topic"
        with self.assertRaises(SystemExit) as caught:
            self.execute()
        self.assertEqual(caught.exception.code, 2)

    def test_zero_samples_is_rejected(self):
        self.config["params"]["n_samples"] = 0
        with self.assertRaisesRegex(ValueError, "正整数"):
            self.execute()

    def test_nonfinite_degradation_is_rejected(self):
        self.config["params"]["degrade"] = float("nan")
        with self.assertRaisesRegex(ValueError, "退化系数"):
            self.execute()


if __name__ == "__main__":
    unittest.main()
