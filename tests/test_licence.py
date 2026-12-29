# KP26 World Ledger: licence consistency tests.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
"""Dual licence (same as AI AUDIT ACT KP26) must stay consistent:
code AGPL-3.0-only or commercial, documents CC BY 4.0, SPDX header on
every code file, metadata fields matching, docs index complete."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPDX = "SPDX-License-Identifier: AGPL-3.0-only"


def tracked(*patterns):
    try:
        out = subprocess.check_output(
            ["git", "ls-files", *patterns], cwd=ROOT, text=True,
            stderr=subprocess.DEVNULL)
        return [line for line in out.splitlines() if line]
    except (subprocess.CalledProcessError, FileNotFoundError):
        # Fresh zip/archive copy with no .git: same checks from the
        # filesystem, never skipped.
        found = set()
        for pattern in patterns:
            for path in ROOT.rglob(pattern):
                rel = path.relative_to(ROOT)
                if any(part in {".git", "__pycache__", "dist"}
                       for part in rel.parts):
                    continue
                found.add(rel.as_posix())
        return sorted(found)


class TestLicenceConsistency(unittest.TestCase):
    def test_license_full_agpl_and_dual_header(self):
        text = (ROOT / "LICENSE").read_text()
        self.assertIn("KEYUR SHAILESHKUMAR PATEL", text)
        self.assertIn("AGPL-3.0-only", text)
        self.assertIn("commercial licence", text)
        self.assertIn("GNU AFFERO GENERAL PUBLIC LICENSE", text)
        self.assertIn("Version 3, 19 November 2007", text)
        self.assertIn("13. Remote Network Interaction", text)
        self.assertIn("END OF TERMS AND CONDITIONS", text)
        self.assertGreater(len(text), 30000)

    def test_docs_and_commercial_licence_files(self):
        docs = (ROOT / "LICENSE-DOCS.md").read_text()
        self.assertIn("CC BY 4.0", docs)
        self.assertIn("creativecommons.org/licenses/by/4.0", docs)
        commercial = (ROOT / "COMMERCIAL.md").read_text()
        self.assertIn("dual-licensed", commercial)
        self.assertIn("kp26.research.lab@gmail.com", commercial)
        self.assertFalse((ROOT / "LICENSE_DECISION.md").exists())

    def test_spdx_header_every_code_file(self):
        code = tracked("*.py", "*.js", "*.css")
        self.assertGreater(len(code), 20)
        for rel in code:
            head = (ROOT / rel).read_text(errors="ignore")[:2000]
            self.assertIn(SPDX, head, rel)
            self.assertNotIn("Licence: undecided", head, rel)

    def test_metadata_licence_fields(self):
        self.assertIn('license = { text = "AGPL-3.0-only" }',
                      (ROOT / "pyproject.toml").read_text())
        self.assertIn("license: AGPL-3.0-only",
                      (ROOT / "CITATION.cff").read_text())
        notice = (ROOT / "NOTICE.md").read_text()
        for needle in ("AGPL-3.0-only", "CC BY 4.0", "COMMERCIAL.md",
                       "KEYUR SHAILESHKUMAR PATEL"):
            self.assertIn(needle, notice)
        self.assertNotIn("not yet decided", notice)

    def test_docs_index_links_every_doc(self):
        index = (ROOT / "docs" / "README.md").read_text()
        for rel in tracked("docs/*.md"):
            if rel == "docs/README.md":
                continue
            self.assertIn(Path(rel).name, index, rel)
        # Sources-and-licences doc is generated and cannot drift.
        subprocess.check_call(
            ["python3", "tools/build_sources_doc.py", "--check"],
            cwd=ROOT)
        doc = (ROOT / "docs" / "SOURCES_AND_LICENCES.md").read_text()
        for needle in ("108", "37", "71", "3,984", "46,454", "401.6",
                       "AGPL-3.0-only", "CC BY 4.0",
                       "SP.DYN.LE00.IN", "MS.MIL.XPND.GD.ZS",
                       "link-and-summarise"):
            self.assertIn(needle, doc)
        rows = [line for line in doc.splitlines()
                if line.startswith("| ") and "licence_" in line]
        self.assertEqual(len(rows), 108)
        for rel in ("README.md", "docs/README.md",
                    "docs/wiki/Home.md",
                    "docs/wiki/Data-and-Snapshot.md",
                    "docs/wiki/Licence-and-Author.md"):
            self.assertIn("SOURCES_AND_LICENCES.md",
                          (ROOT / rel).read_text(), rel)

    def test_contributing_main_protection(self):
        text = (ROOT / "CONTRIBUTING.md").read_text()
        self.assertIn("Never push to `main`", text)
        self.assertIn("only Keyur merges", text)
        self.assertIn("AGPL-3.0-only", text)
        self.assertIn("CC BY 4.0", text)


if __name__ == "__main__":
    unittest.main()
