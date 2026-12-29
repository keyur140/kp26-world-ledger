# KP26 World Ledger advanced PWA tests.
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab.
# SPDX-License-Identifier: AGPL-3.0-only
"""Ask panel, forecast section, install/offline: inside data only."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def app_payload():
    text = (ROOT / "app" / "data.js").read_text(encoding="utf-8")
    return json.loads(text.split("window.KP26_DATA = ", 1)[1].rstrip(";\n"))


class TestAdvancedPwa(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.app = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
        cls.data = app_payload()

    def test_ask_panel_present_inside_only(self):
        for marker in ('id="askSection"', 'id="askInput"', 'id="askBtn"',
                       'id="askOut"', "Ask the Ledger"):
            self.assertIn(marker, self.index)
        self.assertIn("never guessed", self.index)
        self.assertIn("Unknown — not inside the checked data", self.app)

    def test_forecast_report_all_249_in_app_data(self):
        fr = self.data["forecast_report"]
        self.assertEqual(len(fr["countries"]), 249)
        self.assertEqual(fr["sealed_forecasts"], 0)
        self.assertEqual(fr["probabilities_issued"], 0)
        self.assertIn('id="forecastReportSection"', self.index)
        self.assertIn("renderForecastReport", self.app)

    def test_install_and_offline_handling(self):
        for marker in ("beforeinstallprompt", "appinstalled",
                       "deferredInstall.prompt", '"online"', '"offline"',
                       "netStatus", "installBtn"):
            self.assertIn(marker, self.app)
        manifest = json.loads((ROOT / "manifest.webmanifest").read_text())
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(len(manifest["shortcuts"]), 2)
        self.assertRegex((ROOT / "sw.js").read_text(encoding="utf-8"),
                         r"kp26-world-ledger-\d{4}-\d{2}-v\d+")

    def test_test_apk_not_public_release(self):
        self.assertIn("test-signed APK", self.app)
        self.assertIn("not a public release", self.app)

    def test_multipage_navigation(self):
        pages = ("home", "earth", "countries", "sectors", "decisions",
                 "forecast", "ask", "download", "about")
        for page in pages:
            self.assertIn(f'href="#/{page}"', self.index)
            self.assertIn(f'data-page="{page}"', self.index)
            self.assertIn(f'data-nav="{page}"', self.index)
        self.assertIn("kp26ShowPage", self.app)
        self.assertIn("KP26_LEGACY", self.app)  # old anchors still work
        self.assertIn('class="bottom-nav"', self.index)
        self.assertIn('class="side-nav"', self.index)

    def test_responsive_breakpoints(self):
        css = (ROOT / "app" / "styles.css").read_text(encoding="utf-8")
        self.assertIn("@media (max-width:640px)", css)       # phone
        self.assertIn("min-width:641px", css)                # tablet
        self.assertIn("max-width:1023px", css)
        self.assertIn("@media (min-width:1024px)", css)      # laptop
        self.assertIn("position:fixed", css)                 # bottom nav
        self.assertIn("env(safe-area-inset-bottom)", css)
        self.assertIn("minmax(min(100%,16rem),1fr)", css)   # cards wrap
        self.assertIn("[data-page][hidden]", css)            # one page

    def test_detail_pages_and_branded_downloads(self):
        for marker in ("kp26CountryDetail", "kp26ContinentDetail",
                       "kp26SectorDetail", "kp26EntityDetail",
                       "KP26 Research Lab", "KEYUR SHAILESHKUMAR PATEL",
                       "snapshot_manifest_sha256", "detailDownload",
                       "pageDownload", "NC quarantine excluded"):
            self.assertIn(marker, self.app + self.index)
        self.assertIn('id="detailSection"', self.index)
        self.assertIn("#/country/", self.app)

    def test_extras_search_compare_theme_shortcuts(self):
        for marker in ("globalSearch", "compareTray", "kp26CompareAdd",
                       "themeBtn", "textBtn", "printBtn", "topNet",
                       "kp26-recent", "kp26-favs", "keydown"):
            self.assertIn(marker, self.app + self.index)
        css = (ROOT / "app" / "styles.css").read_text(encoding="utf-8")
        self.assertIn("@media print", css)
        self.assertIn('data-theme="dark"', css)
        self.assertIn(":focus-visible", css)

    def test_language_architecture_honest_coverage(self):
        for marker in ("KP26_I18N", "KP26_RTL", "langSel", "kp26ApplyLang",
                       "machine/unchecked", "author verification pending",
                       "Intl.DateTimeFormat", "Intl.NumberFormat",
                       "validation:", "16-language UI packs"):
            self.assertIn(marker, self.app + self.index)


if __name__ == "__main__":
    unittest.main()
