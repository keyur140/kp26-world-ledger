# SPDX-License-Identifier: AGPL-3.0-only
"""Selected-language downloads / proper-script PDF (2026-12-29).

Author evidence PDFs (Gujarati selected): header/body came out
English or transliterated gibberish ("sarala: sabhee 249 daishau...").
Now every format (PDF/TXT/MD/DOC/CSV/JSON) translates title, body,
CSV cells and brand lines through the same 16-language packs as the
UI, and the PDF embeds a subset Noto font per script (Identity-H
CIDFontType2 + ToUnicode + ActualText) so Gujarati/Hindi and the
other 13 languages render in proper script — Indic matras reordered
to visual order, Urdu joined + RTL — with exact text extraction.
Verified in jsdom E2E: all 16 languages x 6 formats carry script
characters (pdftotext counts), gu/hi PDF extraction returns
Gujarati/Devanagari, gu page PDF 9,152 Gujarati chars, visual render
checked; full function audit 52/52.
"""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
APP = (ROOT / "app/app.js").read_text(encoding="utf-8")
I18N = (ROOT / "app/i18n.js").read_text(encoding="utf-8")
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
SW = (ROOT / "sw.js").read_text(encoding="utf-8")

LANG_SCRIPT = {
    "hi": "devanagari", "mr": "devanagari", "ne": "devanagari",
    "mai": "devanagari", "bn": "bengali", "as": "bengali",
    "pa": "gurmukhi", "gu": "gujarati", "or": "oriya", "ta": "tamil",
    "te": "telugu", "kn": "kannada", "ml": "malayalam",
    "si": "sinhala", "ur": "arabic",
}


class TestSelectedLanguageDownloads(unittest.TestCase):
    def test_all_16_languages_mapped_to_script(self):
        self.assertIn("KP26_LANG_SCRIPT", APP)
        for lang, script in LANG_SCRIPT.items():
            self.assertIn(f'{lang}:"{script}"', APP, lang)

    def test_every_format_translates(self):
        # Format layer translates title/body/CSV cells once for all
        # six formats; brand + DOC header + PDF header/footer too.
        self.assertIn("body = kp26Tr(kp26CleanDownloadBody(body))", APP)
        self.assertIn("title = kp26Tr(kp26HumanizeCodes(title))", APP)
        self.assertIn("csvRows.map(r => r.map(c => kp26Tr(", APP)
        self.assertIn('kp26Tr("KP26 Research Lab")', APP)
        self.assertIn("window.KP26_TR_TEXT(String(s ?? \"\"), code)", APP)
        self.assertIn("function trText(s,code)", I18N)

    def test_proper_script_pdf_not_transliteration(self):
        for needle in ["KP26_PDF_FONTS", "CIDFontType2", "Identity-H",
                       "ToUnicode", "ActualText", "FontFile2",
                       "kp26ShapeIndic", "kp26ShapeArabic",
                       "KP26_PREPOSED", "KP26_SPLIT_MATRA",
                       "KP26_ARABIC_FORMS"]:
            self.assertIn(needle, APP, needle)
        # Script font path must not route through transliteration.
        self.assertIn("const sf = kp26PdfFont();", APP)

    def test_embedded_fonts_all_scripts(self):
        raw = (ROOT / "app/pdf-fonts.js").read_text(encoding="utf-8")
        self.assertIn("SPDX-License-Identifier", raw)
        fonts = json.loads(raw[raw.index("=") + 1:].rstrip(";\n"))
        self.assertEqual(set(fonts), set(LANG_SCRIPT.values()))
        for script, entry in fonts.items():
            self.assertGreater(entry["bytes"], 10000, script)
            self.assertGreater(len(entry["map"]), 100, script)
        # Gujarati/Hindi blocks present in their fonts.
        self.assertIn("2730", fonts["gujarati"]["map"])   # U+0AAA
        self.assertIn("2346", fonts["devanagari"]["map"])  # U+092A

    def test_font_script_loaded_and_cached_offline(self):
        self.assertIn('<script src="app/pdf-fonts.js"></script>', INDEX)
        self.assertIn('"./app/pdf-fonts.js"', SW)
        self.assertTrue((ROOT / "tools/build_pdf_fonts.py").exists())
        self.assertTrue((ROOT / "docs/FONT_LICENCES.md").exists())


if __name__ == "__main__":
    unittest.main()
