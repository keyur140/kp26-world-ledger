# KP26 World Ledger: benchmark honesty tests.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BenchmarksTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads((ROOT / "benchmarks/results.json")
                           .read_text(encoding="utf-8"))
        cls.md = (ROOT / "docs/BENCHMARKS.md").read_text(encoding="utf-8")

    def test_method_and_limits_recorded(self):
        self.assertIn("No competitor", self.r["method"])
        self.assertTrue(self.r["limits"])
        self.assertIn("machine", self.r)

    def test_restore_hashes_all_match(self):
        self.assertTrue(self.r["chunk_store"]["restore_sha256_match"])
        self.assertEqual(
            self.r["chunk_store"]["new_chunks_on_identical_reput"], 0)
        for row in self.r["storage"]:
            for codec in ("gzip", "brotli"):
                if row[codec]:
                    self.assertTrue(row[codec]["restore_sha256_match"])

    def test_forecast_honest_null_kept(self):
        fa = self.r["forecast_run_a"]
        self.assertEqual(fa["probabilities_issued"], 0)
        self.assertEqual(fa["methods"]["no_change"]["cells_best_by_mae"], 54)
        self.assertIn("not directly comparable", fa["honest_read"])

    def test_coverage_reconciles(self):
        cov = self.r["coverage"]
        self.assertEqual(cov["values_present"] + cov["values_missing"],
                         cov["possible_cells"])
        self.assertEqual(cov["entries_with_latest_values"]
                         + cov["entries_unknown_latest"], 249)

    def test_md_matches_json_headlines(self):
        self.assertIn(str(self.r["tests"]["discovered_test_cases"]), self.md)
        self.assertIn("54", self.md)
        self.assertIn("run_benchmarks.py", self.md)


if __name__ == "__main__":
    unittest.main()
