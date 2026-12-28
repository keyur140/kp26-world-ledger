# KP26 World Ledger tests: exploratory Run A (till 2022) + Run B (till 2026).
# Author: KEYUR SHAILESHKUMAR PATEL
# SPDX-License-Identifier: AGPL-3.0-only
import hashlib, json, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

class TestTwoExploratory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = json.loads((ROOT / "study/run_a_till_2022/results.json").read_text())
        cls.b = json.loads((ROOT / "study/run_b_till_2026/results.json").read_text())

    def test_protocol_seals(self):
        for run, res in (("run_a_till_2022", self.a), ("run_b_till_2026", self.b)):
            folder = ROOT / "study" / run
            seal = (folder / "PROTOCOL.sha256").read_text().split()[0]
            self.assertEqual(
                hashlib.sha256((folder / "PROTOCOL.md").read_bytes()).hexdigest(), seal)
            self.assertEqual(res["protocol_sha256"], seal)
            self.assertEqual(res["label"], "exploratory_not_confirmatory")
            self.assertEqual(res["probabilities_issued"], 0)

    def test_run_a_cutoff_and_cells(self):
        self.assertEqual(self.a["cutoff_year"], 2022)
        for s in self.a["coverage"]["per_series"].values():
            self.assertLessEqual(s["latest_year_present"], 2022)
        fc = self.a["forecast_style_checks"]
        self.assertEqual(fc["target_max_year"], 2022)
        self.assertEqual(fc["cells_reported"] + fc["cells_insufficient"], 60)
        for cell in fc["cells"]:
            self.assertIn(cell["best_by_mae"], cell["methods"])
            self.assertIsNone(cell["methods"]["no_change"]["direction_accuracy"])

    def test_run_b_latest_and_dry_run(self):
        self.assertEqual(self.b["latest_by_source"]["indicators_max_year"], 2024)
        self.assertEqual(self.b["latest_by_source"]["fresh_month"], "2026-12")
        dry = self.b["forecast_dry_run"]
        self.assertEqual(dry["horizons_months"], [3, 6, 12, 24, 36, 48, 60])
        self.assertEqual(dry["probabilities_issued"], 0)
        self.assertEqual(dry["scored_outcomes"], 0)
        self.assertTrue(dry["all_falsifiers_present"])

    def test_osf_draft_mentions_both_runs_and_schedule(self):
        text = (ROOT / "osf/REGISTRATION_DRAFT.md").read_text()
        for needle in ("Run A", "Run B", "Monthly schedule", "Nothing submitted"):
            self.assertIn(needle, text)
        self.assertNotIn("10.17605", text)

if __name__ == "__main__":
    unittest.main()
