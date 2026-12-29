# SPDX-License-Identifier: AGPL-3.0-only
"""Phone router/language regression (2026-12-29 screenshot flaws).

Root cause of the dead bottom nav / blank language dropdown / stuck
"Checking connection…" / dead cards: the compare commit used CI and
kp26Store at section 8 while both were declared hundreds of lines
later, so app.js crashed (TDZ) before the router, language selector,
Ask handlers and connection status ever ran. These tests pin the
declaration order and the navigation/language wiring so it cannot
regress silently. Full click-through was verified in a DOM harness:
every bottom-nav page, every home card, gu/hi/en language, Ask,
forecast, compare and filters.
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
APP = (ROOT / "app/app.js").read_text(encoding="utf-8")
CSS = (ROOT / "app/styles.css").read_text(encoding="utf-8")
HTML = (ROOT / "index.html").read_text(encoding="utf-8")


class TestNoTdzCrash(unittest.TestCase):
    def test_ci_declared_before_first_use(self):
        decl = APP.index("const CI =")
        first_use = APP.index("CI.continents")
        self.assertLess(decl, first_use)
        self.assertEqual(APP.count("const CI ="), 1)

    def test_store_declared_before_first_use(self):
        decl = APP.index("const kp26Store =")
        # renderSelection() runs at section 8 and reads the store via
        # kp26CompareItems; declaration must precede that call site.
        call = APP.index("renderSelection();")
        self.assertLess(decl, call)
        self.assertEqual(APP.count("const kp26Store ="), 1)

    def test_store_memory_fallback(self):
        self.assertIn("in-memory fallback", APP)


class TestRouterLanguageWiring(unittest.TestCase):
    def test_all_nine_pages_nav_and_cards(self):
        for page in ["home", "earth", "countries", "sectors", "decisions",
                     "forecast", "ask", "download", "about"]:
            self.assertIn(f'data-nav="{page}" href="#/{page}"', HTML, page)
        for page in ["earth", "countries", "sectors", "decisions",
                     "forecast", "ask", "download", "about"]:
            self.assertIn(f'class="card page-card" href="#/{page}"', HTML, page)

    def test_router_click_fallback(self):
        self.assertIn('a[href^="#/"]', APP)
        self.assertIn("kp26ShowPage", APP)
        self.assertIn('window.addEventListener("hashchange", kp26ShowPage)', APP)

    def test_language_selector_not_clipped(self):
        self.assertIn(".topbar{max-height:none;overflow:visible", CSS)
        self.assertIn("#langSel{min-width:9rem", CSS)
        self.assertIn('$("langSel").addEventListener("change"', APP)
        self.assertIn("KP26_TRANSLATE(kp26Lang)", APP)

    def test_connection_status_early(self):
        early = APP.index("kp26EarlyNet")
        hero = APP.index("heroBadges")
        self.assertLess(early, hero)
        self.assertIn("not a live feed", APP)

    def test_filters_do_not_hide_page_cards(self):
        self.assertIn('!el.classList.contains("page-card")', APP)
        self.assertIn('main [data-page="${page}"]', APP)

    def test_ask_and_forecast_handlers(self):
        self.assertIn('$("askBtn").addEventListener("click"', APP)
        self.assertIn("renderForecastReport();", APP)


if __name__ == "__main__":
    unittest.main()
