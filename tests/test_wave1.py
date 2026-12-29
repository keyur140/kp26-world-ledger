# KP26 World Ledger wave-1 tests. Author: KEYUR SHAILESHKUMAR PATEL
# SPDX-License-Identifier: AGPL-3.0-only
import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))
from world_ledger import (aliases, ask, calibration, contradictions,  # noqa: E402
                          provenance, revisions)


def load_tool(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"tools/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Wave1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = json.loads((ROOT / "data/bulk_index.json").read_text())
        cls.records = json.loads((ROOT / "data/records.json").read_text())

    def test_bulk_index_hashes_and_size_cap(self):
        # Bulk binaries are declared not on GitHub (README), so a CI
        # checkout has none of them; a local checkout has all. Partial
        # presence is a failure either way. Index consistency is
        # always checked; file hashes whenever the files are present.
        self.assertGreater(self.index["total_files"], 50)
        self.assertEqual(self.index["total_files"],
                         len(self.index["entries"]))
        self.assertEqual(self.index["total_bytes"],
                         sum(e["bytes"] for e in self.index["entries"]))
        present = [e for e in self.index["entries"]
                   if (ROOT / e["path"]).is_file()]
        self.assertIn(len(present), (0, len(self.index["entries"])),
                      "bulk partially present: neither the declared "
                      "GitHub absence nor the full local set")
        for e in self.index["entries"]:
            self.assertLess(e["bytes"], 50_000_000, e["path"])
            self.assertEqual(len(e["sha256"]), 64, e["path"])
            int(e["sha256"], 16)
            self.assertTrue(e["licence"] and e["retrieved"] and e["gap"])
        for e in present:
            p = ROOT / e["path"]
            self.assertEqual(p.stat().st_size, e["bytes"], e["path"])
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),
                             e["sha256"], e["path"])

    def test_buckets_nc_sa(self):
        by = {}
        for e in self.index["entries"]:
            by.setdefault(e["source"], set()).add(e["bucket"])
            if e["bucket"] == "quarantine_nc":
                self.assertFalse(e["commercial_redistribution"])
        for src in ("unga", "unsc", "ipu_parline", "opensanctions"):
            self.assertEqual(by[src], {"quarantine_nc"}, src)
        for src in ("vdem", "unesco_uis"):
            self.assertEqual(by[src], {"bulk_sa"}, src)
        self.assertIn("NOT FOR COMMERCIAL",
                      (ROOT / "data/quarantine_nc/NC_NOTICE.md").read_text())
        self.assertIn("CC BY-SA",
                      (ROOT / "data/bulk_sa/SA_NOTICE.md").read_text())

    def test_wb_gate_bug_28_joint_refused(self):
        gate = load_tool("ingest_world_snapshot").gate_passes
        self.assertTrue(gate("Country official statistics, National Banks"))
        self.assertFalse(gate("UNICEF/WHO JME, World Bank"))
        self.assertFalse(gate("WHO/UNICEF JMP, World Bank"))
        self.assertFalse(gate("UN WUP, World Bank"))
        self.assertFalse(gate("Tracking SDG7 CC BY-NC, World Bank"))
        self.assertFalse(gate("Food and Agriculture Organization"))

    def test_sector_matrix_24(self):
        mod = load_tool("build_report_system")
        self.assertEqual(len(mod.SECTORS), 24)
        text = (ROOT / "docs/SECTOR_COMPLETENESS.md").read_text()
        for s in mod.SECTORS:
            self.assertIn(f"| {s} |", text)
        for s in mod.SECTORS:  # 24/24 non-empty after final integration
            row = [r for r in mod.sector_rows(self.index)
                   if r["sector"] == s][0]
            self.assertTrue(row["sources"], s)
            self.assertTrue(row["gap"], s)

    def test_report_system(self):
        self.assertEqual(len(list((ROOT / "report/countries").glob("*.md"))), 249)
        self.assertEqual(len(list((ROOT / "report/continents").glob("*.md"))), 7)
        idx = (ROOT / "report/index.md").read_text()
        for label in ("Promise vs evidence", "Early warning",
                      "Disagreement", "What-if", "OSF"):
            self.assertIn(label, idx)
        tmpl = (ROOT / "report/decision_template.md").read_text()
        for field in ("Who", "When", "Stated why", "Evidence for",
                      "Evidence against", "Effects",
                      "Correlation vs causation", "Unknowns"):
            self.assertIn(field, tmpl)
        ex = (ROOT / "report/example_2016.md").read_text()
        self.assertTrue("LABELLED TEMPLATE" in ex or "from records" in ex)
        india = (ROOT / "report/countries/india.md").read_text()
        self.assertIn("Unknowns", india)

    def test_ask_five_checks(self):
        hit = ask.ask(ROOT, "ucdp")
        self.assertEqual(hit["status"], "answered")
        self.assertTrue(all(hit["checks"].values()))
        self.assertTrue(any(c.get("sha256") for c in hit["citations"]))
        miss = ask.ask(ROOT, "zzzzqqqq nonexistentthing")
        self.assertEqual(miss["status"], "unknown")
        self.assertTrue(miss["checks"]["unknown_if_absent"])
        self.assertTrue(miss["checks"]["no_invent"])

    def test_provenance_graph(self):
        g = provenance.build_graph(self.index)
        self.assertEqual(g["counts"]["files"], self.index["total_files"])
        self.assertGreater(g["counts"]["edges"], g["counts"]["files"])

    def test_contradiction_detector(self):
        self.assertEqual(contradictions.detect(self.index, self.records), [])
        bad = {"entries": [{"source": "x", "bucket": "quarantine_nc",
                            "path": "p", "commercial_redistribution": True}]}
        self.assertEqual(len(contradictions.detect(bad, {"records": []})), 1)

    def test_calibration_baselines_intervals(self):
        rep = calibration.calibration_report()
        self.assertEqual(rep["run_a"]["no_change_wins"], 54)
        lo, hi = rep["run_a"]["drift_win_rate_wilson95"]
        self.assertLess(lo, 5 / 60)
        self.assertGreater(hi, 5 / 60)
        self.assertEqual(calibration.wilson(0, 0), (0.0, 1.0))
        self.assertAlmostEqual(calibration.brier([1.0, 0.0], [1, 0]), 0.0)

    def test_revision_history_never_overwrite(self):
        self.assertTrue(revisions.verify(ROOT / "data/revision_history.json"))
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "rev.json"
            revisions.append(p, "2026-12-29", "first")
            revisions.append(p, "2026-12-29", "correction", supersedes=1)
            self.assertTrue(revisions.verify(p))
            data = json.loads(p.read_text())
            data["entries"][0]["change"] = "tampered"
            p.write_text(json.dumps(data))
            self.assertFalse(revisions.verify(p))

    def test_aliases_multilingual_unknown(self):
        a = json.loads((ROOT / "data/entity_aliases.json").read_text())
        self.assertEqual(a["count"], 249)
        self.assertIsNotNone(aliases.resolve(a, "India"))
        self.assertIsNone(aliases.resolve(a, "Atlantis"))
        self.assertIn("unknown", a["entities"][0]["names_other_languages"])

    def test_offline_pack_and_query_and_columnar(self):
        packs = load_tool("build_offline_packs")
        with tempfile.TemporaryDirectory() as td:
            out = packs.pack("sector", "climate", Path(td) / "p.zip")
            with zipfile.ZipFile(out) as z:
                names = z.namelist()
                self.assertIn("bulk_index_slice.json", names)
                self.assertFalse(any("quarantine_nc" in n for n in names))
        q = load_tool("query_api").query(sector="climate")
        self.assertGreater(q["count"], 0)
        self.assertTrue(load_tool("query_api").query(sector="nope")["unknown"])
        plan = load_tool("export_columnar").plan(self.index)
        self.assertTrue(all(e["bucket"] != "quarantine_nc" for e in plan))

    def test_pwa_wave1_and_docs(self):
        html = (ROOT / "index.html").read_text()
        js = (ROOT / "app/app.js").read_text()
        for token in ("bulkSection", "earthYear", "dlReport", "dlData",
                      "bulkCompare", "five checks"):
            self.assertIn(token, html)
        for token in ("BULK", "renderEarth", "direction unknown",
                      "quarantine_nc", "SHA-256"):
            self.assertIn(token, js)
        self.assertIn("bulk_summary", (ROOT / "app/data.js").read_text()[:200000])
        for doc in ("REFUSALS.md", "SECTOR_COMPLETENESS.md",
                    "COLUMNAR_AND_QUERY_API.md", "CORRECTION_WORKFLOW.md",
                    "ADVERSARIAL_AUDIT.md"):
            self.assertTrue((ROOT / "docs" / doc).is_file(), doc)
        refusals = (ROOT / "docs/REFUSALS.md").read_text()
        for src in ("IMF", "ACLED", "SIPRI", "Treaty", "ICJ", "ICC",
                    "WTO", "IDEA"):
            self.assertIn(src, refusals)
        self.assertTrue((ROOT / "Dockerfile").is_file())


if __name__ == "__main__":
    unittest.main()
