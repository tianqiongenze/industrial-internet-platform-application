"""本机微基准的单位与验收边界。"""

import contextlib
import io
import runpy
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class MicrobenchmarkContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            cls.scope = runpy.run_path(str(ROOT / "main.py"))
        cls.output = output.getvalue()

    def test_invalid_sample_count_rejected(self) -> None:
        for count, repeats in ((0, 1), (1, 0), (-1, 1)):
            with self.subTest(count=count, repeats=repeats), self.assertRaises(ValueError):
                self.scope["benchmark_reads"](count, repeats)

    def test_unit_conversion_and_no_platform_capacity_claim(self) -> None:
        self.assertEqual(self.scope["READ_RATE_NEED"], 0.6)
        self.assertEqual(self.scope["READ_RATE_NEED"] * len(self.scope["read_point"](0, self.scope["random"].Random(42))), 1.2)
        self.assertIn("不计算平台容量余量", self.output)
        self.assertNotIn("平台吞吐 PASS", self.output)

    def test_six_platform_kpis_remain_unverified(self) -> None:
        self.assertEqual(len(self.scope["kpi"]), 6)
        self.assertEqual(self.output.count("｜UNVERIFIED｜"), 6)
        self.assertEqual(len(self.scope["samples"]), self.scope["REPEATS"])


if __name__ == "__main__":
    unittest.main()
