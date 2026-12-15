"""W14 本地清单校验；不将静态契约当作真实平台联调。"""

import contextlib
import io
import runpy
import unittest
from copy import deepcopy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ValidationContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            cls.scope = runpy.run_path(str(ROOT / "main.py"))

    def test_fixture_conflict_and_repair(self) -> None:
        scope = self.scope
        validate = scope["validate"]
        devices, points, sources = (scope[name] for name in ("device_table", "point_table", "datasource"))
        problems = validate(devices, points, sources)
        self.assertEqual(len(problems), 1)
        self.assertIn("CNC-04", problems[0])
        repaired = deepcopy(sources)
        repaired[1].update(device="CNC-02", key="vibration")
        self.assertEqual(validate(devices, points, repaired), [])

    def test_bad_telemetry_and_duplicate_device(self) -> None:
        scope = self.scope
        sources = deepcopy(scope["datasource"])
        sources[0]["key"] = "missing_key"
        problems = scope["validate"](scope["device_table"] + [scope["device_table"][0]], scope["point_table"], sources)
        self.assertTrue(any("重复设备 ID" in item for item in problems))
        self.assertTrue(any("missing_key" in item for item in problems))

    def test_api_contract_is_distinct_from_telemetry(self) -> None:
        scope = self.scope
        sources = deepcopy(scope["datasource"])
        sources[2]["path"] = "/workorders"
        problems = scope["validate"](scope["device_table"], scope["point_table"], sources)
        self.assertTrue(any("工单 API 契约不匹配" in item for item in problems))


if __name__ == "__main__":
    unittest.main()
