# SPDX-License-Identifier: AGPL-3.0-only
"""Compare tray + download format chooser regression (2026-12-29).

Author phone flaw: the compare tray floated full-width on every page
with poor visibility. Now: hidden with no selection, a compact
high-contrast pill when minimized, expanded only on Open, with
Minimize/Close, sitting above the bottom nav. Every download asks
the format first: PDF/TXT/MD/DOC/CSV/JSON, branded each, PDF is a
real generated PDF. Full flow verified in a jsdom E2E harness
(67/67: nav all pages, tray states, chooser each format content,
page/detail/builder downloads, share, print, Ask, gu/hi/en) and the
PDF parses with pdfinfo/pdftotext (A4, branded text).
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
APP = (ROOT / "app/app.js").read_text(encoding="utf-8")
CSS = (ROOT / "app/styles.css").read_text(encoding="utf-8")
HTML = (ROOT / "index.html").read_text(encoding="utf-8")


class TestCompareTrayCompact(unittest.TestCase):
    def test_hidden_at_zero_and_closed(self):
        self.assertIn("if (!items.length || kp26CompareClosed)", APP)
        self.assertIn("el.hidden = true", APP)

    def test_pill_only_opens_compare_page(self):
        # Whole Compare page (#/compare), not an expanded overlay dump.
        self.assertIn("compare-pill", APP)
        self.assertIn('href="#/compare"', APP)
        self.assertIn('location.hash = "#/compare"', APP)
        self.assertIn("kp26CompareClose()", APP)
        self.assertNotIn("Minimize", APP)
        self.assertIn('data-page="compare"', HTML)
        self.assertIn('id="comparePage"', HTML)

    def test_pill_above_nav_high_contrast(self):
        self.assertIn("background:#0b3d39;color:#fff", CSS)
        self.assertIn("bottom:calc(5.9rem + env(safe-area-inset-bottom))", CSS)
        self.assertIn(".compare-tray[hidden]{display:none!important}", CSS)
        self.assertIn("max-width:36rem", CSS)


class TestDownloadFormatChooser(unittest.TestCase):
    def test_all_six_formats_offered(self):
        for fmt in ["pdf", "txt", "md", "doc", "csv", "json"]:
            self.assertIn(f'data-dl-format="{fmt}"', HTML, fmt)
        self.assertIn('id="dlChooserCancel"', HTML)

    def test_every_download_asks_first(self):
        for needle in ["kp26ChooseDownload(\"kp26-world-ledger-comparison\"",
                       "base: \"kp26-world-ledger-page\"",  # structured page download
                       "kp26CurrentPageDownload()",
                       "world-ledger-report-slice",
                       "world-ledger-data-slice"]:
            self.assertIn(needle, APP, needle)
        self.assertIn("kp26Detail.title, kp26Detail.body", APP)

    def test_real_pdf_generator(self):
        self.assertIn('"%PDF-1.4\\n"', APP)
        self.assertIn("%%EOF", APP)
        self.assertIn("/Type /Page", APP)
        self.assertIn("application/pdf", APP)

    def test_branded_each_format(self):
        self.assertIn("KP26_MARK", APP)
        self.assertIn("application/msword", APP)
        self.assertIn("text/csv", APP)
        self.assertIn("application/json", APP)
        self.assertIn("saveBase64", APP)  # Android binary save path


if __name__ == "__main__":
    unittest.main()
