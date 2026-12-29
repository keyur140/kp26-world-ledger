# SPDX-License-Identifier: AGPL-3.0-only
"""Language quality: real per-language vocabulary, no Hindi leakage.

Author evidence PDF (Gujarati selected) rendered Gujarati script but
Hindi words (kaise/hai/mein/ka/aur/saath...): the packs were Hindi
transliterated into each script. Function words and common terms are
now real vocabulary in each of the 15 non-English languages, English
articles are dropped instead of left in English, and download
vocabulary (content/file/validation/private...) is translated.
"""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
_raw = (ROOT / "app/i18n-dict.js").read_text(encoding="utf-8")
DICT = json.loads(_raw[_raw.index("{"):_raw.rstrip().rstrip(";").rindex("}") + 1])
I18N = (ROOT / "app/i18n.js").read_text(encoding="utf-8")

# Hindi function words transliterated into Gujarati script (evidence PDF).
GU_LEAK = {"કૈસે", "હૈ", "હૈં", "મેં", "કા", "ઔર", "સાથ", "યહ", "કો",
           "સે", "આપકા", "ચુનેં", "બડ઼ે", "ફ઼ોન", "કુછ", "કેવલ",
           "સભી", "કભી", "બાહર", "કિસને", "કબ", "જૈસે", "બનાયા",
           "તક", "થા", "થેં", "હોગા", "સકતા", "હમારા", "ઉનકા",
           "પહલે", "નયા", "પુરાના", "અધિક", "સબસે", "બીચ", "દૌરાન",
           "બિના", "ચુના", "જોડ઼ેં", "હટાએઁ", "બંદ", "વાપસ", "અગલા",
           "પિછલા", "ફિર", "મિલા", "ક્યા", "બદલા", "અપને", "દેખેં",
           "અભી", "ખોલેં", "ગહરા", "દૂસરે", "દોનોં", "રોકેં", "બનાએઁ",
           "ભાષાએઁ", "જાઁચ", "દિખા", "બાદ", "ઐપ", "મૂલ", "મહીને",
           "દાવે", "ઊપર", "અહીંથી", "ચુનાવ", "ઢાઁચા", "ખેલ", "પ્રવાસ",
           "તિથિ", "ઉત્તર", "ફ઼ીડ"}


class TestLanguageQuality(unittest.TestCase):
    def test_no_hindi_leakage_in_gujarati(self):
        self.assertFalse(GU_LEAK & set(DICT["gu"].values()))

    def test_gujarati_function_words_are_gujarati(self):
        gu = DICT["gu"]
        self.assertEqual(gu["and"], "અને")
        self.assertEqual(gu["is"], "છે")
        self.assertEqual(gu["in"], "માં")
        self.assertEqual(gu["with"], "સાથે")
        self.assertEqual(gu["from"], "થી")
        self.assertEqual(gu["this"], "આ")
        self.assertEqual(gu["all"], "બધું")
        self.assertEqual(gu["not"], "નહીં")

    def test_every_language_real_function_words(self):
        # 'and'/'is'/'with' must differ from Hindi transliteration and
        # be present in every pack; articles map to empty (dropped).
        for lang, pack in DICT.items():
            for key in ("and", "is", "with", "from", "this", "all",
                        "content", "file", "validation", "private"):
                self.assertTrue(pack.get(key), f"{lang}:{key}")
            for art in ("the", "a", "an"):
                self.assertEqual(pack.get(art), "", f"{lang}:{art}")
        self.assertEqual(DICT["bn"]["and"], "এবং")
        self.assertEqual(DICT["ta"]["and"], "மற்றும்")
        self.assertEqual(DICT["ur"]["and"], "اور")
        self.assertEqual(DICT["mr"]["and"], "आणि")
        self.assertEqual(DICT["pa"]["and"], "ਅਤੇ")

    def test_empty_translation_is_used_not_english(self):
        self.assertIn("if(v===undefined)return w;", I18N)


if __name__ == "__main__":
    unittest.main()
