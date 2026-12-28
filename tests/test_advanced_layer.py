# KP26 World Ledger: advanced-layer tests.
# Author: KEYUR SHAILESHKUMAR PATEL
# SPDX-License-Identifier: AGPL-3.0-only
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))
from world_ledger.readiness import batch_readiness, forecast_readiness  # noqa: E402
import build_scorecard  # noqa: E402
import country_profile  # noqa: E402

GOOD = {
    "id": "F-TEST-1", "outcome": "X happens by resolution date",
    "falsifier": "official source reports not-X",
    "resolution_source": "named official release",
    "months": 6, "role": "decision_effect_promise_check",
    "probability": 0.4, "baseline_probability": 0.5,
    "issued_date": "2027-01-01", "resolution_date": "2027-07-01",
    "evidence_record_ids": ["R1"], "inputs_licence_verified": True,
    "unknowns": ["stale input"], "seal_sha256": "a" * 64,
}


class ReadinessGate(unittest.TestCase):
    def test_good_entry_ready(self):
        self.assertTrue(forecast_readiness(GOOD)["ready"])

    def test_demo_and_null_probability_refused(self):
        bad = dict(GOOD, demo=True, probability=None)
        result = forecast_readiness(bad)
        self.assertFalse(result["ready"])
        self.assertGreaterEqual(len(result["errors"]), 2)

    def test_retrospective_refused(self):
        bad = dict(GOOD, resolution_date="2026-01-01")
        self.assertFalse(forecast_readiness(bad)["ready"])

    def test_unverified_licence_and_bad_seal_refused(self):
        bad = dict(GOOD, inputs_licence_verified=False,
                   seal_sha256="xyz")
        self.assertFalse(forecast_readiness(bad)["ready"])

    def test_batch_requires_all_ready(self):
        self.assertTrue(batch_readiness([GOOD])["ready"])
        self.assertFalse(batch_readiness(
            [GOOD, dict(GOOD, probability=1.0)])["ready"])


class ProfilesAndScorecard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = country_profile.load("country_index.json")
        cls.snap = country_profile.load("world_snapshot.json")
        cls.records = country_profile.load("records.json")

    def test_all_249_profiles_generate(self):
        for e in self.index["countries"]:
            text = country_profile.profile(
                e, self.index, self.snap, self.records)
            self.assertIn(e["name"], text)

    def test_india_profile_special_and_values(self):
        india = [e for e in self.index["countries"]
                 if e["name"] == "India"][0]
        text = country_profile.profile(
            india, self.index, self.snap, self.records)
        self.assertIn("Special focus", text)
        self.assertIn("Gujarati", text)
        self.assertIn("2,591", text)

    def test_scorecard_reconciles(self):
        text = build_scorecard.build()
        cov = self.snap["coverage_summary"]
        self.assertIn(f"{cov['values_present']:,}", text)
        self.assertIn("108", text)
        self.assertIn("215", text)

    def test_docs_exist_and_linked(self):
        for name in ("ROADMAP.md", "SECURITY_AND_ETHICS.md",
                     "ACCESSIBILITY.md", "DATA_QUALITY_SCORECARD.md",
                     "examples/INDIA_PROFILE.md"):
            self.assertTrue((ROOT / "docs" / name).exists(), name)
        index = (ROOT / "docs" / "README.md").read_text("utf-8")
        for name in ("ROADMAP.md", "SECURITY_AND_ETHICS.md",
                     "ACCESSIBILITY.md", "DATA_QUALITY_SCORECARD.md"):
            self.assertIn(name, index)


if __name__ == "__main__":
    unittest.main()
