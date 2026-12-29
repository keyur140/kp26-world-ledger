# KP26 World Ledger: every-country forecast report tests.
# Author: KEYUR SHAILESHKUMAR PATEL
# SPDX-License-Identifier: AGPL-3.0-only
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_forecast_report as fr  # noqa: E402


class ForecastReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = fr.build_report()
        cls.md = fr.build_markdown(cls.report)
        cls.by_name = {c["name"]: c
                       for c in cls.report["countries"]}

    def test_all_249_by_name_grouped(self):
        self.assertEqual(self.report["frame_entries"], 249)
        self.assertEqual(len(self.by_name), 249)
        for name in self.by_name:
            self.assertIn(name, self.md)
        for cont, n in self.report["continents"].items():
            self.assertIn(f"## {cont} ({n} countries)", self.md)

    def test_no_guessing_no_sealed_no_probability(self):
        self.assertEqual(self.report["sealed_forecasts"], 0)
        self.assertEqual(self.report["probabilities_issued"], 0)
        for c in self.report["countries"]:
            self.assertEqual(
                [h["months"] for h in c["forecast_horizons"]],
                [3, 6, 12, 24, 36, 48, 60])
            for h in c["forecast_horizons"]:
                self.assertEqual(h["status"], "not_issued")
                self.assertIsNone(h["probability"])
                self.assertTrue(h["not_issued_reasons"])
                self.assertIn("no-change", h["baseline"])

    def test_deep_pair_and_honest_others(self):
        india, pak = self.by_name["India"], self.by_name["Pakistan"]
        self.assertTrue(india["special_focus"])
        self.assertTrue(india["deep_decision_coverage"])
        self.assertTrue(pak["deep_decision_coverage"])
        self.assertGreaterEqual(
            len(india["decision_records_inside"]), 15)
        self.assertEqual(len(pak["fresh_this_month"]), 1)
        self.assertEqual(len(india["promises"]), 3)
        france = self.by_name["France"]
        self.assertFalse(france["deep_decision_coverage"])
        self.assertEqual(france["decision_records_inside"], [])
        self.assertIn("No checked decision record yet",
                      france["decision_records_note"])
        unknown = [c for c in self.report["countries"]
                   if c["latest_status"] !=
                   "joined_snapshot_values"]
        self.assertEqual(len(unknown), 34)
        for c in unknown:
            self.assertEqual(c["latest_values"], {})

    def test_generated_files_current(self):
        saved = json.loads(
            (ROOT / "data" / "forecast_report.json")
            .read_text("utf-8"))
        self.assertEqual(saved["frame_entries"], 249)
        self.assertEqual(
            (ROOT / "docs" / "FORECAST_REPORT.md")
            .read_text("utf-8"), self.md)
        self.assertIn("Simple reading", self.md)
        self.assertIn("Standard reading", self.md)


if __name__ == "__main__":
    unittest.main()
