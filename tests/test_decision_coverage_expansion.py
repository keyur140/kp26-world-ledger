# SPDX-License-Identifier: AGPL-3.0-only
"""Decision-coverage expansion: tiers separate, 248/249, 1 unknown honest."""
import hashlib, json, pathlib, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "study/decision_coverage_expansion_2026-12-29"

class TestDecisionCoverageExpansion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = json.loads((D / "results.json").read_text())

    def test_protocol_seal(self):
        seal = (D / "PROTOCOL.sha256").read_text().strip()
        self.assertEqual(hashlib.sha256((D / "PROTOCOL.md").read_bytes()).hexdigest(), seal)
        self.assertEqual(self.res["protocol_sha256"], seal)

    def test_tiers_separate_248_of_249(self):
        s = self.res["summary"]
        self.assertEqual(s["tier_a"], 195)  # original never rewritten
        self.assertEqual(s["b_only_of_54"], 49)
        self.assertEqual(s["c_only_of_54"], 4)
        self.assertEqual(s["still_unknown"], ["US minor outlying islands"])
        self.assertEqual(s["any_record_inside"], 248)
        self.assertEqual(len(self.res["countries"]), 249)

    def test_licence_clear_sources(self):
        src = self.res["sources"]
        self.assertIn("CC0", src["factbook_government"]["licence"])
        self.assertIn("CC0", src["wikidata_elections"]["licence"])
        self.assertIn("CC BY", src["reliefweb"]["licence"])
        self.assertIn("Public domain", src["natural_earth"]["licence"])

    def test_docs_and_pdf_present(self):
        self.assertTrue((ROOT / "docs/DECISION_COVERAGE_EXPANSION_2026-12-29.pdf").exists())
        idx = (ROOT / "docs/README.md").read_text()
        self.assertIn("DECISION_COVERAGE_EXPANSION_2026-12-29.md", idx)
        self.assertIn("248/249", (ROOT / "README.md").read_text())

if __name__ == "__main__":
    unittest.main()
