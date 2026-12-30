# SPDX-License-Identifier: AGPL-3.0-only
"""Per-country bulk decisions in app (2026-12-30 author flaw: Brazil
Ask said no decisions while 7,107 bulk records were inside)."""
import json, pathlib, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
DC = json.loads((ROOT / "data/decision_coverage.json").read_text())
APP = (ROOT / "app/app.js").read_text(encoding="utf-8")

class TestDecisionCoverageApp(unittest.TestCase):
    def test_all_249_tiers(self):
        self.assertEqual(len(DC["countries"]), 249)
        tiers = {}
        for c in DC["countries"]:
            tiers[c["decision_tier"]] = tiers.get(c["decision_tier"], 0) + 1
        self.assertEqual(tiers, {"A": 195, "B": 49, "C": 4, "UNKNOWN": 1})
        unknown = [c["name"] for c in DC["countries"]
                   if c["decision_tier"] == "UNKNOWN"]
        self.assertEqual(unknown, ["US minor outlying islands"])

    def test_brazil_counts_and_years(self):
        b = next(c for c in DC["countries"] if c["name"] == "Brazil")
        self.assertEqual(b["counts"], {"unga_votes": 5730, "unsc_votes": 812,
            "unsc_q4_2026_votes": 0, "wb_projects": 563, "ipu_elections": 2})
        for kind, total in b["counts"].items():
            self.assertEqual(sum(b["by_year"][kind].values()), total, kind)
        self.assertEqual(b["deep_records"], 0)

    def test_by_year_sums_match_counts_all(self):
        for c in DC["countries"]:
            for kind, total in c["counts"].items():
                self.assertEqual(sum(c["by_year"][kind].values()), total,
                                 f"{c['name']} {kind}")
            self.assertEqual(sum(c["by_year"]["reliefweb_rows"].values()),
                             c["reliefweb_rows"], c["name"])

    def test_deep_india_pakistan_only(self):
        deep = {c["name"] for c in DC["countries"] if c["deep_records"]}
        self.assertEqual(deep, {"India", "Pakistan", "United States"})

    def test_app_shows_bulk_everywhere(self):
        for needle in ["dcBulkHtml(dcByCode[country])",
                       "dcBulkHtml(dcByCode[c.code_alpha2])",
                       "dcBulkHtml(dcByCode[code])",
                       "Bulk counts in", "Counts by year",
                       "deep layer is India + Pakistan only"]:
            self.assertIn(needle, APP, needle)
        self.assertNotIn("its decisions are unknown here", APP)
        self.assertIn('"decision_coverage"', (ROOT / "app/data.js").read_text()[:2000000])

if __name__ == "__main__":
    unittest.main()
