# KP26 World Ledger wave-3 + final-five tests.
# Author: KEYUR SHAILESHKUMAR PATEL. SPDX-License-Identifier: AGPL-3.0-only
import copy
import hashlib
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from world_ledger import wave3  # noqa: E402


def entry(path="data/bulk/x/a.csv.gz", data=b"hello", **kw):
    e = {"path": path, "source": "x", "bucket": "bulk",
         "licence": "CC BY 4.0", "sha256": hashlib.sha256(data).hexdigest(),
         "bytes": len(data), "commercial_redistribution": True,
         "retrieved": "2026-12-29"}
    e.update(kw)
    return e


class Wave3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = json.loads((ROOT / "data/bulk_index.json").read_text())

    def test_mutations_all_detected(self):
        good = entry()
        read = lambda p: b"hello"  # noqa: E731
        self.assertEqual(wave3.verify_entries([good], read), [])
        self.assertTrue(wave3.verify_entries([good], lambda p: b"hellp"))
        self.assertTrue(wave3.verify_entries([good], lambda p: None))
        self.assertTrue(wave3.verify_entries(
            [entry(licence="CC BY-NC 4.0")], read))
        self.assertTrue(wave3.verify_entries([good, dict(good)], read))
        self.assertTrue(wave3.verify_entries(
            [entry(unit="lb")], read,
            expected_units={good["path"]: "kg"}))
        self.assertTrue(wave3.verify_entries(
            [entry(known_at="2027-01-01")], read, as_of="2026-12-29"))
        sealed = wave3._hash(self.index)
        self.assertEqual(
            wave3.verify_manifest_not_swapped(self.index, sealed), [])
        swapped = copy.deepcopy(self.index)
        swapped["total_files"] += 1
        self.assertTrue(wave3.verify_manifest_not_swapped(swapped, sealed))

    def test_real_index_licence_segregation(self):
        errs = wave3.verify_entries(
            self.index["entries"],
            lambda p: (ROOT / p).read_bytes()
            if (ROOT / p).is_file() else None)
        # Bulk binaries are declared not on GitHub (README): in a CI
        # checkout every bulk file is absent, locally none is. Only
        # that all-or-none absence is acceptable; every other error
        # (hash flip, licence segregation, duplicates) always fails.
        missing = [e for e in errs if e.startswith("missing bulk file ")]
        self.assertIn(len(missing), (0, len(self.index["entries"])),
                      "bulk partially present")
        self.assertEqual([e for e in errs if e not in missing], [])
        self.assertEqual(self.index["total_files"], 152)
        self.assertEqual(self.index["total_bytes"], 224872684)
        self.assertEqual(self.index["totals_by_bucket"]["bulk"]["files"], 128)
        self.assertEqual(
            self.index["totals_by_bucket"]["bulk_sa"]["files"], 5)
        self.assertEqual(
            self.index["totals_by_bucket"]["quarantine_nc"]["files"], 19)
        sectors = {s for e in self.index["entries"] for s in e["sectors"]}
        for s in ("religion", "sport", "disasters", "space", "cyber"):
            self.assertIn(s, sectors)
        eurepoc = [e for e in self.index["entries"]
                   if e["source"] == "cyber_eurepoc"]
        self.assertTrue(eurepoc and all(
            e["bucket"] == "quarantine_nc" and
            not e["commercial_redistribution"] for e in eurepoc))
        who = [e for e in self.index["entries"]
               if e["path"].endswith("who_gho/who_gho.csv.gz")][0]
        self.assertEqual(who["rows"], 162587)
        uis = [e for e in self.index["entries"]
               if e["path"].endswith("unesco_uis/unesco_uis.csv.gz")][0]
        self.assertEqual((uis["rows"], uis["bucket"]), (186607, "bulk_sa"))
        self.assertTrue(any(e["path"].endswith("ilo_missing4.csv.gz")
                            and e["rows"] == 19564
                            for e in self.index["entries"]))

    def test_evidence_independence(self):
        g = wave3.evidence_graph([
            entry(source="a", custodian="UN"),
            entry(path="data/bulk/b/f", source="b", custodian="UN"),
            entry(path="data/bulk/c/f", source="c", custodian="CISA")])
        self.assertEqual(g["effective_independent_families"], 2)
        self.assertEqual(len(g["dependence_edges"]), 1)

    def test_comparability_replay_robustness(self):
        base = {"definition": "d", "unit": "kg", "boundary": "2020",
                "population": "all"}
        self.assertTrue(wave3.comparability(base, dict(base))["comparable"])
        for k in base:
            other = dict(base, **{k: "different"})
            self.assertFalse(wave3.comparability(base, other)["comparable"])
        r = wave3.replay_as_of(
            [{"known_at": "2020-01-01"}, {"known_at": "2027-01-01"}],
            "2026-12-29")
        self.assertEqual((len(r["records"]), r["excluded_future"]), (1, 1))
        self.assertTrue(wave3.claim_robustness(["a", "b", "c"], "a")["survives"])
        self.assertFalse(wave3.claim_robustness(["a", "b"], "a")["survives"])

    def test_integrity_no_grand_score_tournament_uncertainty(self):
        rep = wave3.integrity_report(
            {"a": (True, "ev"), "b": (False, "bad")})
        self.assertIsNone(rep["grand_score"])
        self.assertEqual(rep["failures"], ["b"])
        self.assertIn("FAIL: b", wave3.render_integrity(rep, plain=True))
        t = wave3.forecast_tournament(
            {"good": [(0.9, 1), (0.1, 0)], "bad": [(0.1, 1), (0.9, 0)]})
        self.assertEqual(t["ranking_by_brier"], ["good", "bad"])
        u = wave3.uncertainty_decomposition({"sampling": 3.0, "model": 1.0})
        self.assertAlmostEqual(sum(u["shares"].values()), 1.0)
        self.assertEqual(wave3.uncertainty_decomposition({})["status"],
                         "unknown_zero_variance")

    def test_canary_denominator_heartbeat_licence_queue_country(self):
        self.assertTrue(wave3.run_canaries()["gate_passed"])
        reg = wave3.DenominatorRegistry()
        with self.assertRaises(ValueError):
            reg.register("s", 0, "d")
        reg.register("s", 249, "countries")
        self.assertAlmostEqual(reg.coverage("s", 249)["fraction"], 1.0)
        self.assertEqual(reg.coverage("nope", 1)["status"],
                         "unknown_no_denominator")
        self.assertEqual(wave3.heartbeat("2026-01-01", "2026-12-29")["status"],
                         "silent_failure")
        self.assertEqual(wave3.licence_recheck_due(
            [entry(retrieved="2020-01-01")], "2026-12-29"),
            ["data/bulk/x/a.csv.gz"])
        q = wave3.anomaly_review_queue(
            [(str(y), 10.0) for y in range(2000, 2010)] +
            [("2010", 1000.0), ("2011", None)])
        self.assertTrue(any(x["status"] == "anomaly" for x in q))
        self.assertTrue(all("auto_disposition" in x for x in q))
        ci = json.loads((ROOT / "data/country_index.json").read_text())
        self.assertTrue(wave3.country_audit(ci, code="IN")["found"])
        self.assertEqual(wave3.country_audit(ci, seed=26),
                         wave3.country_audit(ci, seed=26))

    def test_final_five(self):
        locked = wave3.lock_protocol({"hypotheses": ["H1"], "alpha": 0.05})
        locked = wave3.amend_protocol(locked, {"note": "clarify H1"})
        self.assertTrue(wave3.verify_protocol(locked))
        tampered = copy.deepcopy(locked)
        tampered["protocol"]["alpha"] = 0.5
        self.assertFalse(wave3.verify_protocol(tampered))
        ka = wave3.statistical_known_answers()
        self.assertEqual(ka["mean_1_2_3_4"], 2.5)
        self.assertEqual(ka["brier_half"], 0.25)
        self.assertEqual(ka["bh_example"], [True, True, True, True])
        self.assertTrue(wave3.negative_control_check(0.01)["passed"])
        self.assertFalse(wave3.negative_control_check(0.5)["passed"])
        cmd = wave3.independent_verifier_command(ROOT)
        self.assertIn("-I", cmd)  # clean-env isolated interpreter
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "crate.zip"
            info = wave3.write_ro_crate_package(self.index, out)
            self.assertEqual(info["entities"], 152 + 2)
            with zipfile.ZipFile(out) as z:
                meta = json.loads(z.read("ro-crate-metadata.json"))
                self.assertTrue(any(
                    e.get("prov:wasDerivedFrom") == "cyber_eurepoc"
                    for e in meta["@graph"]))
                self.assertFalse(any("quarantine_nc" in n and
                                     n.endswith(".gz")
                                     for n in z.namelist()))


if __name__ == "__main__":
    unittest.main()
