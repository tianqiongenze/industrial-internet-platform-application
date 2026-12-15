"""正式A/B卷的60/25/15映射、时间边界和红线。"""

import contextlib
import io
import runpy
import unittest
from copy import deepcopy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class GradingContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            cls.scope = runpy.run_path(str(ROOT / "main.py"))

    def full_submission(self) -> dict:
        data = deepcopy(self.scope["submission"])
        data["checks"] = {key: "PASS" for key in data["checks"]}
        data["engineering_score"] = 25
        data["minutes"] = 25
        return data

    def test_full_score_and_half_deduction(self) -> None:
        full = self.full_submission()
        result = self.scope["grade"](full)
        self.assertEqual((result["function"], result["engineering"], result["time"], result["total"]), (60, 25, 15, 100))
        full["checks"]["attrs_6_with_range"] = "FAIL"
        self.assertEqual(self.scope["grade"](full)["function"], 57)

    def test_time_examples_match_exam_document(self) -> None:
        for minutes, expected in ((25, 15), (30, 13), (35, 10), (40, 10), (41, 8), (42, 8), (50, 0), (52, 0)):
            with self.subTest(minutes=minutes):
                self.assertEqual(self.scope["time_score"](minutes), expected)

    def test_core_failure_and_redline(self) -> None:
        data = self.full_submission()
        data["core_link_confirmed"] = False
        result = self.scope["grade"](data)
        self.assertEqual((result["raw_total"], result["total"], result["label"]), (100, 59, "不及格"))
        data["core_link_confirmed"] = True
        data["checks"]["alarm_active_evidence"] = "FAIL"
        self.assertEqual(self.scope["grade"](data)["total"], 59)
        data["redline"] = True
        data["redline_evidence"] = "DEMO-监考记录"
        self.assertEqual(self.scope["grade"](data)["total"], 0)

    def test_missing_evidence_or_invalid_input_rejected(self) -> None:
        data = self.full_submission()
        data["evidence"].pop("device_created")
        with self.assertRaises(ValueError):
            self.scope["grade"](data)
        data = self.full_submission()
        data["mode"] = "MANUAL_VERIFIED"
        with self.assertRaises(ValueError):
            self.scope["grade"](data)
        data = self.full_submission()
        data["redline"] = True
        with self.assertRaises(ValueError):
            self.scope["grade"](data)
        with self.assertRaises(ValueError):
            self.scope["time_score"](float("nan"))


if __name__ == "__main__":
    unittest.main()
