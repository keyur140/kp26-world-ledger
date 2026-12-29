# KP26 World Ledger wave-2 tests. Author: KEYUR SHAILESHKUMAR PATEL
# SPDX-License-Identifier: AGPL-3.0-only
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))
from world_ledger import ledger_ops  # noqa: E402


def load_tool(name):
    spec = importlib.util.spec_from_file_location(
        name, ROOT / f"tools/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Wave2Ops(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = json.loads((ROOT / "data/bulk_index.json").read_text())
        cls.records = json.loads((ROOT / "data/records.json").read_text())

    def test_anomaly_vs_history_no_lookahead(self):
        series = [(str(y), 10.0) for y in range(2000, 2010)]
        series += [("2010", 100.0), ("2011", None)]
        out = ledger_ops.detect_anomalies(series)
        self.assertEqual(out[0]["status"], "insufficient_history")
        self.assertEqual(out[-2]["status"], "anomaly")
        self.assertEqual(out[-1]["status"], "unknown_missing")

    def test_alias_resolution_ambiguous_unknown(self):
        a = json.loads((ROOT / "data/entity_aliases.json").read_text())
        hit = ledger_ops.resolve_alias(a, "  INDIA ")
        self.assertIsNotNone(hit)
        self.assertEqual(hit[0]["code_alpha2"], "IN")
        self.assertIsNone(ledger_ops.resolve_alias(a, "Atlantis"))
        dup = {"entities": [
            {"code_alpha2": "AA", "iso3": None, "names_en": ["Same"]},
            {"code_alpha2": "BB", "iso3": None, "names_en": ["Same"]}]}
        self.assertIsNone(ledger_ops.resolve_alias(dup, "same"))

    def test_temporal_and_uncertainty_labels(self):
        errs, labels = ledger_ops.validate_temporal(
            {"happened_at": "2026-01-01", "known_at": "2026-02-01",
             "claim_type": "fact"})
        self.assertEqual(errs, [])
        self.assertIn("reporting_lag_days:31", labels)
        errs, _ = ledger_ops.validate_temporal(
            {"happened_at": "2026-02-01", "known_at": "2026-01-01",
             "claim_type": "fact"})
        self.assertTrue(errs)
        errs, labels = ledger_ops.validate_temporal({})
        self.assertEqual(errs, [])
        self.assertIn("known_at:unknown", labels)
        self.assertEqual(ledger_ops.validate_uncertainty(
            {"uncertainty": "sampled"}), [])
        self.assertTrue(ledger_ops.validate_uncertainty({}))
        self.assertTrue(ledger_ops.validate_uncertainty(
            {"uncertainty": "certain"}))

    def test_source_health_and_completeness(self):
        health = ledger_ops.source_health(self.index)
        self.assertEqual(len(health), len(self.index["sources"]))
        self.assertTrue(all(s["status"] in ("fresh", "stale", "unknown")
                            for s in health))
        ci = json.loads((ROOT / "data/country_index.json").read_text())
        mod = load_tool("build_report_system")
        comp = ledger_ops.completeness(self.index, ci, mod.SECTORS)
        self.assertEqual(comp["sectors_total"], 24)
        self.assertEqual(len(comp["per_country"]), 249)

    def test_diff_and_revision_impact(self):
        d = ledger_ops.world_change_diff(
            {"files": {"a": "1", "b": "2"}},
            {"files": {"b": "3", "c": "4"}})
        self.assertEqual(d["added"], ["c"])
        self.assertEqual(d["removed"], ["a"])
        self.assertEqual(d["changed"], ["b"])
        imp = ledger_ops.revision_impact(
            {"total_files": 1, "total_bytes": 10, "entries": [
                {"source": "x", "bytes": 10}]},
            {"total_files": 2, "total_bytes": 30, "entries": [
                {"source": "x", "bytes": 10},
                {"source": "y", "bytes": 20}]})
        self.assertEqual(imp["sources_added"], ["y"])
        self.assertEqual(imp["bytes_delta"], 20)

    def test_forecast_seal_recompute_and_chain_and_immutability(self):
        seal = ledger_ops.forecast_seal(self.records)
        self.assertTrue(ledger_ops.verify_forecast_seal(
            self.records, seal))
        self.assertFalse(ledger_ops.verify_forecast_seal(
            self.records, "0" * 64))
        prev = ledger_ops.chain_manifest({"files": {"a": "1"}})
        cur = ledger_ops.chain_manifest({"files": {"a": "2"}}, prev,
                                        signing_key="test-key")
        self.assertEqual(cur["signature_status"], "hmac_sha256_signed")
        self.assertEqual(ledger_ops.verify_chain(cur, prev, "test-key"),
                         [])
        self.assertTrue(ledger_ops.verify_chain(cur, prev, "wrong"))
        unsigned = ledger_ops.chain_manifest({"files": {}}, prev)
        self.assertEqual(unsigned["signature_status"],
                         "unsigned_hash_chained_only")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "MANIFEST.json"
            ledger_ops.write_manifest_immutable(p, cur)
            ledger_ops.write_manifest_immutable(p, cur)  # identical ok
            with self.assertRaises(FileExistsError):
                ledger_ops.write_manifest_immutable(p, prev)

    def test_seal_files_expanded_bulk_bound(self):
        mod = load_tool("monthly_update")
        for rel in ("data/bulk_index.json", "docs/SECTOR_COMPLETENESS.md",
                    "docs/REFUSALS.md", "data/revision_history.json"):
            self.assertIn(rel, mod.SEAL_FILES)

    def test_repro_export_and_restore_drill(self):
        with tempfile.TemporaryDirectory() as td:
            z = Path(td) / "repro.zip"
            man = ledger_ops.export_repro_package(ROOT, z)
            self.assertFalse(any("quarantine_nc" in f
                                 for f in man["files"]))
            self.assertFalse(any(f.startswith("data/bulk/")
                                 for f in man["files"]))
            ok, errors, n = ledger_ops.restore_drill(z, Path(td) / "out")
            self.assertTrue(ok, errors)
            self.assertEqual(n, len(man["files"]))

    def test_wave2_b_sources_present(self):
        src = set(self.index["sources"])
        for s in ("fao_faostat", "eia_intl", "chirps"):
            self.assertIn(s, src)
        wfp = [e for e in self.index["entries"]
               if e["source"] == "wfp_food_prices"]
        self.assertTrue(any("aggregate" in e["path"] for e in wfp))
        self.assertTrue(all(e["bytes"] < 40_000_000 for e in
                            self.index["entries"]
                            if "wave2" in e["note"]))


if __name__ == "__main__":
    unittest.main()
