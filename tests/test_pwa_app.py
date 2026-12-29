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
        self.assertIn("kp26-world-ledger-2026-12-v3",
                      (ROOT / "sw.js").read_text(encoding="utf-8"))

    def test_no_apk_claim(self):
        self.assertIn("No APK yet", self.app)
        self.assertIn("APK wrapper is a later step", self.app)

    def test_advanced_navigation(self):
        for anchor in ("#askSection", "#forecastReportSection",
                       "#everyCountryH", "#checkerH"):
            self.assertIn(f'href="{anchor}"', self.index)


if __name__ == "__main__":
    unittest.main()
