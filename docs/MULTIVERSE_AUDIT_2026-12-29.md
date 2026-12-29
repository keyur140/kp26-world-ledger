# Multiverse audit — 2026-12-29 (V16 screenshots to V17)

Author: KEYUR SHAILESHKUMAR PATEL. Assistant: KP26 (Muse assistant),
the only AI assistant used; not an author. Private; OSF HELD.

## Evidence audited

Author phone screenshots `Screenshot_20261229_183*.jpg` (11 files)
showed, per screenshot, roughly 10-15 errors: bottom navigation and
search placeholder stuck in Gujarati after switching language,
unchecked languages showing English mirrored right-to-left (English
punctuation at line start, reversed number order and navigation),
Tamil tofu boxes, country code `IN` translated as the word "in",
text-size `A+` losing its `A`, and mixed English words inside
otherwise translated pages.

## Root causes and fixes

1. **Stuck chrome.** The DOM translation walker cached the first-seen
   text of each node as its "original". After Gujarati was applied,
   Gujarati was cached, so switching to English restored Gujarati in
   the bottom navigation, home heading, language note and search
   placeholder. Managed chrome (`[data-nav]`, `#homeH`, `#langNote`,
   `#localeDate`, search placeholder) is now excluded from the walker
   and retranslated authoritatively last on every switch
   (`kp26SetLang`: translate first, chrome last).
2. **Mirrored English.** `dir=rtl` was applied for unchecked RTL
   languages that display English. RTL now applies only when a
   translated pack exists (Urdu); unchecked Hebrew/Arabic/Pashto show
   English left-to-right, unmirrored, with the honest unchecked
   label. Bidi CSS (`unicode-bidi: plaintext`/`isolate`) keeps
   numbers, codes and punctuation in correct order inside translated
   text. Key hero/Ask sentences use full-sentence translations with
   each language's own word order (SOV), never mirrored word order.
3. **Tofu boxes.** Embedded subset Noto fonts (OFL-1.1,
   `tools/build_ui_fonts.py` -> `app/ui-fonts.css`, ~950 KB) cover
   every non-ASCII character used by the app: Devanagari, Bengali,
   Gurmukhi, Gujarati, Oriya, Tamil, Telugu, Kannada, Malayalam,
   Sinhala, Arabic, Hebrew, Thai, Ethiopic, Latin/Cyrillic/Greek,
   symbols, math and selector-name CJK. A test asserts every used
   character falls inside an embedded font's unicode-range.
4. **Codes translated as words.** All-caps tokens (`IN`, `DZ`, `GDP`,
   single `A`) are never translated; hyphen/underscore tokens
   (`licence-checked`, `source_organisation`) translate part by part.
5. **Incomplete packs.** Every pack expanded to the full page
   vocabulary: 895 entries in 14 packs, 811 in Urdu (English is the
   16th language). Remaining Latin tokens in a translated page are
   only proper names and technical terms (India, Pakistan, Brunel,
   London, Vidya, ShareAlike, ORCID, PDF/TXT/DOC/CSV/JSON/PWA,
   SHA-256) plus "month's". Validation labels stay honest:
   Gujarati/Hindi author-native verification pending, other 13
   machine/unchecked.

## Multiverse views checked

All five universes (Past/Origins, Reality Now, Fresh This Month,
Forecast Futures, Counterfactual What-If) and the empirical
sub-views (Disagreement, Unknowns, Promises vs Evidence, Scored
Outcomes) render from the same checked snapshot; no view invents
data. Forecast view still issues zero probabilities (readiness gate
not passed); unknowns stay unknown in every view and language.

## Environment verification (before any APK)

jsdom audit: saved-Gujarati first load, language switching
gu -> en -> hi -> gu -> ur -> ta -> en with correct bottom-nav
labels every time, unchecked Hebrew stays LTR English, Urdu is RTL,
all 10 pages route, Ask answers India precisely, zero JS errors.
Unit tests cover chrome exclusion, translate-first/chrome-last,
dynamic retranslation, RTL-only-when-translated, code preservation,
sentence word order, embedded-font coverage and pack vocabulary.

## Not tested / honest limits

Real-phone V17 render, tablet/laptop visual check, and
native-speaker quality of the 13 machine/unchecked packs are not
tested. Company-level data is not inside (labelled unknown).
UNGA Oct-Dec 2026 votes, UCDP December, Ember December and WDI 2026
observations remain source-absent/prohibited, as recorded in
`docs/GAP_CLOSING_2026-12-29.md`. Freeze remains the author's
decision after his V17 phone check.

## Adversarial break tests (2026-12-29, environment)

jsdom adversarial run: **191 pass / 0 fail / 0 JS errors** —
language switch sequences from Gujarati/Urdu/Tamil/English into all
16 languages (nav label, direction, search placeholder checked each
time), unchecked Hebrew/Arabic/Pashto/Amharic/Thai/Chinese stay LTR
English, 32 rapid switches end correct, Ask precise/fuzzy/missing
(Atlantis)/empty/gibberish/script-injection/forecast-zero-probability,
all 10 pages plus country/continent/sector detail routes including
unknown country code, Decisions filters include a 249+ country
selector, service worker v7 caches ui-fonts/i18n/pdf-fonts/data/app
for offline. Downloads were break-tested in the previous iteration
(16 languages x 6 formats, proper-script PDF); mutation/corruption
laboratory, evidence-independence, comparability, replay and
negative controls are in `docs/WAVE3_AND_FREEZE_GATE.md` with tests.
