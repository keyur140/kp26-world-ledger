# SPDX-License-Identifier: AGPL-3.0-only
"""All-data PWA shards (2026-12-30): every country/continent, every
record inside named sources, searchable/paginated, unknown labelled."""
import hashlib, json, pathlib, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
IDX = json.loads((ROOT/"app/shards/index.json").read_text())
APP = (ROOT/"app/app.js").read_text(encoding="utf-8")
def shard(code): return json.loads((ROOT/f"app/shards/{code}.json").read_text())
class TestCountryShards(unittest.TestCase):
    def test_249_shards_and_continents(self):
        self.assertEqual(len(IDX["countries"]), 249)
        self.assertEqual(sum(IDX["continents"].values()), 249)
        for c in IDX["countries"]:
            p = ROOT/f"app/shards/{c['code_alpha2']}.json"
            self.assertTrue(p.exists(), c["code_alpha2"])
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), c["shard_sha256"])
        for slug in ["africa","asia","europe","north-america","south-america","oceania","antarctica"]:
            self.assertTrue((ROOT/f"app/shards/continent-{slug}.json").exists(), slug)
    def test_brazil_full_rows(self):
        b = shard("BR")
        self.assertEqual(len(b["wb_projects"]), 563)
        self.assertEqual(b["bulk_counts"]["unga_votes"], 5730)
        self.assertEqual(b["indicator_values_known"], 16135)
        self.assertGreater(len(b["reliefweb_rows_detail"]), 0)
        self.assertEqual(b["deep_records"], [])
        self.assertIn("unknown", b["deep_note"])
    def test_india_deep_and_indicators(self):
        i = shard("IN")
        self.assertEqual(len(i["deep_records"]), 18)
        self.assertEqual(len(i["wb_projects"]), 876)
        self.assertEqual(i["indicator_values_known"], 16182)
        self.assertTrue(all("title" in r and "summary" in r for r in i["deep_records"]))
    def test_unknown_country_honest(self):
        u = shard("UM")
        self.assertEqual(u["decision_tier"], "UNKNOWN")
        self.assertEqual(u["wb_projects"], []); self.assertEqual(u["indicators_wdi"], {})
    def test_gb_us_q4_corrected(self):
        self.assertEqual(len(shard("GB")["unsc_q4_2026_votes"]), 21)
        self.assertEqual(len(shard("US")["unsc_q4_2026_votes"]), 21)
    def test_explorer_ui_paginated_searchable(self):
        for needle in ["kp26MountExplorer","kp26MountContinent","shardDataset",
                       "shardSearch","shardYear","shardPrev","shardNext",
                       "25 rows per page","Unknown — no row inside",
                       "Inside facts","Open every record inside"]:
            self.assertIn(needle, APP, needle)
if __name__ == "__main__": unittest.main()
