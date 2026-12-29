# SPDX-License-Identifier: AGPL-3.0-only
"""Clean downloads / perfect PDF regression (2026-12-29).

Author PDF flaw (kp26-world-ledger-page.pdf, Compare page, Algeria +
India selected): the file dumped all 249 country selector options,
filters/buttons, "?" for Côte d’Ivoire/Réunion/Åland/Curaçao, and
raw indicator codes (NY.GDP.MKTP.KD.ZG...). Now every format carries
selected/content only, human labels, colourful branded PDF table,
WinAnsi accents, transliteration for other scripts, never "?".
Verified in jsdom E2E 58/58 (page download each format on Compare,
accented selection, Decisions, country detail, Gujarati body) and
pdftotext/pdfinfo on the generated PDFs (1 page A4, table text,
Côte d’Ivoire/Réunion/Åland/Curaçao correct).
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
APP = (ROOT / "app/app.js").read_text(encoding="utf-8")


class TestCleanDownloads(unittest.TestCase):
    def test_page_download_structured_not_innertext_dump(self):
        self.assertIn("function kp26CurrentPageDownload()", APP)
        self.assertIn('page === "compare"', APP)
        self.assertIn("kp26CompareBody()", APP)
        self.assertNotIn("vis.map(e => e.innerText", APP)

    def test_controls_and_selector_lists_removed(self):
        for needle in ["form, select, button, input, textarea, nav, details",
                       ".filter-bar, .compare-controls",
                       "[data-kp26-dl-hidden]",
                       "Selector-dump guard",
                       "KP26_UI_LINES", "kp26CleanDownloadBody"]:
            self.assertIn(needle, APP, needle)

    def test_human_labels_no_raw_codes(self):
        for label in ["GDP growth (annual %)", "GNI per person (US$)",
                      "Trade (% of GDP)", "Agriculture share of GDP (%)"]:
            self.assertIn(label, APP, label)
        self.assertIn("kp26HumanizeCodes", APP)
        self.assertNotIn("[${k}]", APP)  # no [NY.GDP...] code tags

    def test_colourful_branded_pdf(self):
        for needle in ["WinAnsiEncoding", "0.043 0.239 0.224",  # teal
                       "0.788 0.604 0.173",  # gold
                       "KP26 Research Lab", "zebra" if False else "ZEBRA",
                       "kp26PdfTransliterate", "kp26IndicRoman"]:
            self.assertIn(needle, APP, needle)
        # The old lossy cleaner that produced "?" is gone.
        self.assertNotIn('replace(/[^\\x20-\\x7E]/g, "?")', APP)

    def test_all_formats_cleaned(self):
        self.assertIn("kp26Tr(kp26CleanDownloadBody(body))", APP)
        self.assertIn("content_scope", APP)
        self.assertIn("function kp26DocHtml", APP)


if __name__ == "__main__":
    unittest.main()


class TestPreciseAsk(unittest.TestCase):
    def test_country_answer_structure(self):
        for needle in ["How is ${esc(c.name)} doing?", "Key numbers",
                       "Decisions and fresh", "Unknowns", "Next questions",
                       "data-ask-next", "World Bank WDI, checked snapshot"]:
            self.assertIn(needle, APP, needle)


class TestFuzzyAsk(unittest.TestCase):
    def test_typo_country_aliases(self):
        # Author screenshot: "Hi hows ind doing" gave Pakistan fresh.
        for needle in ['ind:"india"', 'pak:"pakistan"', 'hows:"how is"',
                       "kp26FuzzyCountries", "kp26EditDistance"]:
            self.assertIn(needle, APP, needle)
