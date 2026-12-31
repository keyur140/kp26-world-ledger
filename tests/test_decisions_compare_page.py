# SPDX-License-Identifier: AGPL-3.0-only
"""Decisions filters + Compare whole page (2026-12-29).

Author flaws: Decisions country filter only listed India/Pakistan/US,
signal types only those present, year 2010/2020 showed nothing honest;
compare expanded as an overlay dump over Decisions with a stale
"Download comparison (.md)" label. Now: all 249 countries, 7
continents, every sector, all 15 signal types + none, all 6 labels,
all 4 kinds and any year origins-2026 selectable with loaded counts
(0 = unknown, never "nothing happened"); Compare is its own page
#/compare with compact controls, readable sticky scroll table and
format-chooser download. Verified in jsdom E2E (Decisions 46/46:
2010/2020 unknown panels, 2019 pair, Kenya unknown, every type;
Compare 51/51: pill-only on Decisions, page table, each download
format branded, cancel, share, select-all 250, clear, all routes).
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
APP = (ROOT / "app/app.js").read_text(encoding="utf-8")
CSS = (ROOT / "app/styles.css").read_text(encoding="utf-8")
HTML = (ROOT / "index.html").read_text(encoding="utf-8")


class TestDecisionsFiltersAllValues(unittest.TestCase):
    def test_all_countries_continents(self):
        self.assertIn('fillLedger("ledgerCountry", [...countries]', APP)
        self.assertIn("All 249 countries", HTML)
        self.assertIn("Object.keys(CI.continents", APP)

    def test_all_types(self):
        self.assertIn("R.signal_taxonomy", APP)
        self.assertIn('"__none__"', APP)
        for label in ["fact", "official_claim", "report", "inference",
                      "forecast", "unknown"]:
            self.assertIn(f'"{label}"', APP, label)
        for kind in ["decision", "event", "context", "gap"]:
            self.assertIn(f'"{kind}"', APP, kind)
        self.assertIn("ledgerSectors", APP)

    def test_any_year_origins_2026(self):
        self.assertIn('id="ledgerYear"', HTML)
        self.assertIn("2026 - 1800 + 1", APP)
        self.assertIn("year_start === year", APP)
        self.assertIn('data-year="${esc(r.year_start)}"', APP)

    def test_honest_unknown_counts(self):
        self.assertIn("0 loaded records (unknown)", APP)
        self.assertIn('unknown, not "nothing happened"', APP)
        self.assertIn("deep coverage is India + Pakistan only, never guessed", APP)
        self.assertIn('id="ledgerFilterNote"', HTML)


class TestCompareWholePage(unittest.TestCase):
    def test_page_route_and_entry_points(self):
        self.assertIn('data-page="compare"', HTML)
        self.assertIn('id="comparePage"', HTML)
        self.assertIn('const KP26_ROUTES = [...KP26_PAGES, "compare"]', APP)
        self.assertIn('href="#/compare"', HTML)  # home card + Countries
        self.assertIn('href="#/compare"', APP)   # pill Open

    def test_no_overlay_dump(self):
        self.assertNotIn("Minimize", APP)
        self.assertNotIn("Download comparison (.md)", APP + HTML)
        self.assertIn("Download comparison — choose format", APP)
        self.assertIn("kp26ChooseDownload(\"kp26-world-ledger-comparison\"",
                      APP)

    def test_readable_sticky_table(self):
        self.assertIn("#compareSection .compare-scroll", CSS)
        self.assertIn("max-height:68dvh", CSS)
        self.assertIn("#compareSection .compare-table thead th", CSS)
        self.assertIn("position:sticky;top:0", CSS)
        self.assertIn("#compareSection .compare-table tbody th", CSS)
        self.assertIn("<caption>Comparing", APP)


if __name__ == "__main__":
    unittest.main()


class TestAboutTrustAndReadablePages(unittest.TestCase):
    def test_about_facts(self):
        for needle in ["KEYUR SHAILESHKUMAR PATEL",
                       "kp26.research.lab@gmail.com",
                       "0009-0008-5261-043X", "github.com/",
                       "KP26 (Muse assistant)", "Claude (Anthropic)",
                       "Neither is an author", "AGPL-3.0-only or commercial",
                       "CC BY 4.0", "not an official Brunel",
                       'id="aboutPanel"', 'id="aboutDownload"',
                       'id="aboutShare"', 'id="aboutChips"']:
            self.assertIn(needle, APP + HTML, needle)

    def test_ask_curiosity_grounded(self):
        self.assertIn("function kp26AboutAnswer", APP)
        self.assertIn("Who made this?", APP)
        self.assertIn("Which assistant helped build this?", APP)

    def test_every_page_simple_first(self):
        self.assertIn("kp26PageIntros", APP)
        self.assertIn("page-intro", CSS)
        self.assertIn("collapse-list", CSS)
        for page in ["home", "earth", "countries", "sectors", "decisions",
                     "forecast", "ask", "download", "compare", "about"]:
            self.assertIn(f"{page}: [", APP, page)
