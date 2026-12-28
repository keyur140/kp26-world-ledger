# KP26 World Ledger tests: whole-world snapshot + exploratory study.
# Author: KEYUR SHAILESHKUMAR PATEL
# SPDX-License-Identifier: AGPL-3.0-only
import hashlib, json, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

class TestWorldSnapshotStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snap = json.loads((ROOT/"data/world_snapshot.json").read_text())
        cls.results = json.loads((ROOT/"study/results.json").read_text())
        cls.summary = json.loads((ROOT/"data/world_summary.json").read_text())

    def test_snapshot_counts_reconcile(self):
        c = self.snap["coverage_summary"]
        total = sum(len(y) for s in self.snap["values"].values() for y in s.values())
        self.assertEqual(total, c["values_present"])
        self.assertEqual(c["entities"], len(self.snap["entities"]))
        self.assertEqual(c["series"], 12)

    def test_snapshot_hash_matches_manifest(self):
        man = json.loads((ROOT/"snapshots/world-2026-12-28/MANIFEST.json").read_text())
        digest = hashlib.sha256((ROOT/"data/world_snapshot.json").read_bytes()).hexdigest()
        self.assertIn(digest, json.dumps(man))

    def test_study_protocol_seal(self):
        seal = (ROOT/"study/PROTOCOL.sha256").read_text().split()[0]
        self.assertEqual(hashlib.sha256((ROOT/"study/PROTOCOL.md").read_bytes()).hexdigest(), seal)
        self.assertEqual(self.results["protocol_sha256"], seal)
        self.assertEqual(self.results["label"], "exploratory_not_confirmatory")

    def test_correlations_labelled_and_n(self):
        for c in self.results["correlations_2024"]:
            self.assertEqual(c["label"], "correlation_not_causation")
            self.assertGreaterEqual(c["n_countries"], 30)

    def test_summary_matches_snapshot(self):
        self.assertEqual(self.summary["coverage"], self.snap["coverage_summary"])
        self.assertEqual(self.summary["latest"]["NY.GDP.PCAP.CD"]["IND"]["year"], 2024)

    def test_osf_pack_no_doi_claim(self):
        text = (ROOT/"osf/REGISTRATION_DRAFT.md").read_text()
        self.assertIn("Nothing submitted", text)
        self.assertNotIn("10.17605", text)

if __name__ == "__main__":
    unittest.main()
