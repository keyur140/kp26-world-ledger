# SPDX-License-Identifier: AGPL-3.0-only
import json, pathlib, re, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
class TestI18nNlpQa(unittest.TestCase):
    def test_dictionary_coverage_16(self):
        s = (ROOT/"app/i18n-dict.js").read_text(encoding="utf-8")
        s=s[s.index("window.KP26_DICT="):]; d = json.loads(s[len("window.KP26_DICT="):-2])
        self.assertEqual(len(d), 15)  # + English = 16
        for code, pack in d.items():
            self.assertGreaterEqual(len(pack), 100, code)
            for key in ["search","language","download","countries","decisions","forecast","unknown","source"]:
                self.assertIn(key, pack, (code,key))
                self.assertNotEqual(pack[key].lower(), key, (code,key))
    def test_full_dom_translation_and_nlp(self):
        i18n = (ROOT/"app/i18n.js").read_text(encoding="utf-8")
        self.assertIn("TreeWalker", i18n); self.assertIn("MutationObserver", i18n)
        self.assertIn("placeholder", i18n)
        app = (ROOT/"app/app.js").read_text(encoding="utf-8")
        for needle in ["kp26NormalizeQuestion","kp26AskContext","Five checks","KP26Android","kp26IndicatorLabel","kp26Round","topbar-hidden"]:
            self.assertIn(needle, app)
    def test_compact_topbar_nav_contrast(self):
        css = (ROOT/"app/styles.css").read_text(encoding="utf-8")
        self.assertIn("grid-template-columns:repeat(9", css)
        self.assertIn(".topbar-hidden", css)
        self.assertIn(".tag.inference{background:#d9ccff;color:#2a165e}", css)
        self.assertIn("scroll-margin-top", css)
    def test_release_doc_private(self):
        doc = (ROOT/"docs/RELEASE_CHECKLIST_AND_QA.md").read_text(encoding="utf-8")
        self.assertIn("No public release without author", doc)
if __name__ == "__main__":
    unittest.main()

class TestEveryButtonFlow(unittest.TestCase):
    def test_no_dead_buttons(self):
        html=(ROOT/"index.html").read_text(encoding="utf-8")
        app=(ROOT/"app/app.js").read_text(encoding="utf-8")
        buttons=re.findall(r'<button[^>]*id="([^"]+)"',html)
        self.assertGreater(len(buttons),5)
        for b in buttons:
            self.assertTrue((f'$("{b}")' in app) or (f"getElementById(\"{b}\")" in app), f"dead button {b}")
        for fn in re.findall(r'onclick="([A-Za-z0-9_]+)\(',html+app):
            self.assertIn(f"function {fn}",app,fn)
        for flow in ["kp26Download","kp26Share","window.print","KP26Android.saveFile","KP26Android.shareText","askLedger","kp26NormalizeQuestion"]:
            self.assertIn(flow,app)
