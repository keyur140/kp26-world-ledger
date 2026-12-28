# KP26 World Ledger tests: every country by name, India special.
# Author: KEYUR SHAILESHKUMAR PATEL
# SPDX-License-Identifier: AGPL-3.0-only
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from world_ledger.countries import (  # noqa: E402
    build_country_index, find, search, validate_country_index)


class CountryIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = build_country_index(ROOT)
        cls.saved = json.loads(
            (ROOT / "data" / "country_index.json").read_text())

    def test_249_unique_names_grouped(self):
        self.assertEqual(validate_country_index(self.index), [])
        names = [c["name"] for c in self.index["countries"]]
        self.assertEqual(len(names), 249)
        self.assertEqual(len(set(names)), 249)
        self.assertEqual(sum(self.index["continents"].values()), 249)
        self.assertEqual(len(self.index["continents"]), 7)

    def test_india_special_exactly_one(self):
        special = [c for c in self.index["countries"]
                   if c["special_focus"]]
        self.assertEqual([c["name"] for c in special], ["India"])
        self.assertEqual(special[0]["coverage_tier"], 3)
        self.assertEqual(special[0]["author_checked_languages"],
                         ["Gujarati", "Hindi", "English"])
        pk = find(self.index, "Pakistan")[0]
        self.assertEqual(pk["coverage_tier"], 3)
        self.assertFalse(pk["special_focus"])

    def test_latest_join_and_unknown_honest(self):
        self.assertEqual(self.index["snapshot_joined_entries"], 215)
        self.assertEqual(self.index["entries_with_latest_values"], 215)
        self.assertEqual(self.index["entries_unknown_latest"], 34)
        antarctica = find(self.index, "Antarctica")[0]
        self.assertEqual(antarctica["latest_status"],
                         "unknown_no_snapshot_value")
        india = find(self.index, "IN")[0]
        self.assertEqual(
            india["latest_values"]["NY.GDP.PCAP.CD"]["year"], 2024)

    def test_saved_index_matches_rebuild(self):
        self.assertEqual(self.saved, self.index)

    def test_search_and_cli(self):
        self.assertEqual([c["name"] for c in search(
            self.index, "kenya")], ["Kenya"])
        out = subprocess.run(
            [sys.executable, "-m", "world_ledger", "countries",
             "--continent", "Antarctica"],
            cwd=ROOT, env={"PYTHONPATH": str(ROOT / "src"),
                           "PATH": "/usr/bin:/bin"},
            capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("4 of 249 entries", out.stdout)

    def test_ui_renders_all_names(self):
        app = (ROOT / "app" / "app.js").read_text()
        html = (ROOT / "index.html").read_text()
        data_js = (ROOT / "app" / "data.js").read_text()
        self.assertIn("everyCountry", html)
        self.assertIn("renderEveryCountry", app)
        self.assertIn("★ India — special focus", app)
        for name in [c["name"] for c in self.index["countries"]]:
            self.assertIn(json.dumps(name, ensure_ascii=False), data_js)
        doc = (ROOT / "docs" / "COUNTRIES.md").read_text()
        for name in [c["name"] for c in self.index["countries"]]:
            self.assertIn(f"| {name} |", doc)


if __name__ == "__main__":
    unittest.main()
