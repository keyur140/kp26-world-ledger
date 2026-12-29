# SPDX-License-Identifier: AGPL-3.0-only
"""Author screenshot QA 2026-12-29 (V16): bottom nav + search
placeholder stayed Gujarati after switching language, unchecked RTL
languages mirrored English punctuation/numbers, Tamil words showed
tofu boxes, country codes (IN) were translated as the word "in",
and non-Gujarati pages still carried English words.

Fixes pinned here: chrome managed by kp26ApplyLang is excluded from
the generic DOM walker (its translated text was cached as the
"original" and restored on every switch), translation runs before
kp26ApplyLang so nav/chrome are set authoritatively last, dir=rtl
only for a translated RTL pack (Urdu), codes/acronyms preserved,
hyphen/underscore tokens translated part by part, embedded UI
fonts for every script + symbols, and dictionary coverage of the
page vocabulary in all 15 non-English packs.
"""
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
APP = (ROOT / "app/app.js").read_text(encoding="utf-8")
I18N = (ROOT / "app/i18n.js").read_text(encoding="utf-8")
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
CSS = (ROOT / "app/styles.css").read_text(encoding="utf-8")
FONTS = (ROOT / "app/ui-fonts.css").read_text(encoding="utf-8")
SW = (ROOT / "sw.js").read_text(encoding="utf-8")
_raw = (ROOT / "app/i18n-dict.js").read_text(encoding="utf-8")
DICT = json.loads(_raw[_raw.index("{"):_raw.rstrip().rstrip(";")
                       .rindex("}") + 1])
LANGS15 = ["gu", "hi", "bn", "ta", "te", "mr", "pa", "kn", "ml",
           "or", "as", "ur", "ne", "si", "mai"]


class TestNavRetranslate(unittest.TestCase):
    def test_chrome_excluded_from_generic_walker(self):
        self.assertIn('const MANAGED="[data-nav],#homeH,#langNote,'
                      '#localeDate";', I18N)
        self.assertIn("if(managed(p))return NodeFilter.FILTER_REJECT;",
                      I18N)
        self.assertIn('if(el.id==="globalSearch")return;', I18N)

    def test_translate_first_chrome_last(self):
        self.assertIn("function kp26SetLang(code)", APP)
        body = APP[APP.index("function kp26SetLang"):]
        self.assertLess(body.index("KP26_TRANSLATE(code)"),
                        body.index("kp26ApplyLang(code)"))
        self.assertIn('addEventListener("change", '
                      '() => kp26SetLang($("langSel").value))', APP)

    def test_dynamic_text_retranslated(self):
        self.assertIn("characterData:true", I18N)
        self.assertIn('m.type==="characterData"', I18N)
        self.assertIn('m.type==="attributes"', I18N)

    def test_rtl_only_for_translated_pack(self):
        self.assertIn("(KP26_RTL.has(code) && KP26_I18N[code])", APP)
        self.assertIn("unicode-bidi:plaintext", CSS)

    def test_codes_preserved_hyphens_split(self):
        self.assertIn("if(/^[A-Z][A-Z'-]*$/.test(m[2]))return w;",
                      I18N)
        self.assertIn(r"split(/(\s+|\/|[-_])/)", I18N)


class TestSentenceOrder(unittest.TestCase):
    def test_full_sentence_phrases_own_word_order(self):
        for frag in ("દુનિયા કેવી રીતે આગળ વધી રહી છે",
                     "दुनिया कैसे आगे बढ़ रही है",
                     "دنیا کیسے آگے بڑھ رہی ہے",
                     "અજ્ઞાત એટલે અજ્ઞાત",
                     "स्वतंत्र शोध है; यह Brunel"):
            self.assertIn(frag, I18N)


class TestEmbeddedFonts(unittest.TestCase):
    def test_font_faces_all_scripts(self):
        for fam in ("Devanagari", "Bengali", "Gurmukhi", "Gujarati",
                    "Oriya", "Tamil", "Telugu", "Kannada", "Malayalam",
                    "Sinhala", "Arabic", "Hebrew", "Thai", "Ethiopic",
                    "Latin", "Symbols", "Symbols2", "Math", "CJK"):
            self.assertIn(f'font-family:"KP26 {fam}"', FONTS, fam)
            self.assertIn(f'"KP26 {fam}"', CSS, fam)
        self.assertIn("data:font/woff2;base64,", FONTS)
        self.assertIn("unicode-range:", FONTS)

    def test_wired_offline(self):
        self.assertIn('href="app/ui-fonts.css"', INDEX)
        self.assertIn('"./app/ui-fonts.css"', SW)

    def test_every_used_char_in_a_font_range(self):
        ranges = []
        for spec in re.findall(r"unicode-range:([^;}]+)", FONTS):
            for part in spec.split(","):
                part = part.strip().removeprefix("U+")
                if "-U+" in part:
                    lo, hi = part.split("-U+")
                    ranges.append((int(lo, 16), int(hi, 16)))
                elif part:
                    ranges.append((int(part, 16), int(part, 16)))
        used = set()
        for rel in ("app/i18n-dict.js", "app/i18n.js", "app/app.js",
                    "index.html"):
            used.update((ROOT / rel).read_text(encoding="utf-8"))
        missing = [hex(ord(c)) for c in used if ord(c) > 127 and not
                   any(lo <= ord(c) <= hi for lo, hi in ranges)]
        self.assertEqual(missing, [])


class TestCoverageAll16(unittest.TestCase):
    def test_page_vocabulary_in_every_pack(self):
        for word in ("advanced", "architecture", "builder", "cancel",
                     "citation", "comparison", "context", "curious",
                     "denominators", "detail", "device", "empirical",
                     "everything", "exact", "facts", "format", "honest",
                     "indicators", "information", "integrated", "kind",
                     "lists", "living", "local", "measured", "missing",
                     "mixed", "must", "narrow", "newest", "normal",
                     "numeric", "original", "planned", "precise",
                     "projections", "promised", "prototype", "public",
                     "quarantine", "readable", "region", "registry",
                     "report", "retrieval", "role", "scope", "screen",
                     "scroll", "seed", "separately", "seven", "shows",
                     "shrink", "single", "slice", "status", "storage",
                     "summits", "table", "taken", "talks", "technical",
                     "tested", "text", "title", "together", "universe",
                     "visible", "watch", "waves", "whole", "wording",
                     "yet", "zero", "access", "analysis", "assistant",
                     "catalog", "company", "dataset", "download",
                     "filter", "keyboard", "manifest", "pipeline",
                     "probability", "protocol", "snapshot", "tracker",
                     "translation", "unknowns", "user", "validation"):
            for lang in LANGS15:
                self.assertTrue(DICT[lang].get(word),
                                f"{lang}:{word}")


if __name__ == "__main__":
    unittest.main()
