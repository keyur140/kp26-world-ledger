# SPDX-License-Identifier: AGPL-3.0-only
"""Faults found on 2026-12-31 (ISSUES.md) that text can show without a
browser. tools/browser_check.cjs tries the app itself."""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import wiki_pages  # noqa: E402

APP = (ROOT / "app/app.js").read_text(encoding="utf-8")
SW = (ROOT / "sw.js").read_text(encoding="utf-8")


class AppRepair(unittest.TestCase):
    def test_first_page_is_drawn_last(self):
        self.assertEqual(APP.count("\nkp26ShowPage();"), 1)
        self.assertTrue(APP.rstrip().endswith("kp26ShowPage();"))

    def test_worker_deletes_only_its_own_copies(self):
        self.assertIn('const MINE = "kp26-world-ledger-"', SW)
        for line in SW.splitlines():
            if "caches.delete" in line:
                self.assertIn("startsWith(MINE)", line)

    def test_shell_files_exist(self):
        shell = re.search(r"const SHELL = \[(.*?)\];", SW, re.S).group(1)
        names = [n for n in re.findall(r'"\./([^"]*)"', shell) if n]
        self.assertGreater(len(names), 10)
        for name in names:
            self.assertTrue((ROOT / name).is_file(), name)

    def test_version_has_one_doi_for_all_versions(self):
        for text in (APP, (ROOT / "index.html").read_text(encoding="utf-8")):
            self.assertIn("10.5281/zenodo.25768572", text)
            self.assertNotIn("10.5281/zenodo.25774259", text)

    def test_wiki_pages_have_wiki_links(self):
        pages = wiki_pages.pages()
        self.assertIn("Home.md", pages)
        for name, text in pages.items():
            for target in re.findall(r"\]\(([^)]+)\)", text):
                self.assertTrue(target.startswith("https://") or
                                target + ".md" in pages, (name, target))


if __name__ == "__main__":
    unittest.main()
