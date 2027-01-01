# Changelog

KP26 World Ledger. Author: KEYUR SHAILESHKUMAR PATEL.
Dated entries are records of what happened; they are not rewritten.

## Unreleased

- **Home and Forecast pages made clear (2027-01-01, asked for by the author).** Home opens with one note (date of the last data read, what changed, that no forecast is issued yet) and four number tiles; the hero has one plain sentence; the page cards stand two in a row on a phone. Forecast opens with the same plain note; the 249 countries are a list to tap open (the page was about 130 phone screens long, now about 30); the format demo and the reading note are folded. The leftover numbers are gone from all headings. No data or record change.
- **First monthly read repaired (2027-01-01).** The scheduled read of 1 January had not started four hours after its time (GitHub starts this account's schedules about eight hours late). Started by hand, it read the World Bank and then stopped at one test, so nothing was written: the read changes files that the newest seal names and wrote no seal of its own. It now writes `snapshots/YYYY-MM-fetch`, and the seal of day 10 follows it. The workflow follows the schedule that fired, so a late read is never taken for the seal. `world-ledger snapshot` checks the seal that `snapshots/LATEST` names. ISSUES D7, D8, P8.
- Zenodo v0.1.3 DOI [10.5281/zenodo.25843718](https://doi.org/10.5281/zenodo.25843718) archived 2026-12-31. Living pages now give the DOI for all versions, [10.5281/zenodo.25768572](https://doi.org/10.5281/zenodo.25768572), which stays right after each release, and the release tool renews the status lines of the README and moves the "Unreleased" entries under the new version. No new release for this sync.

## 0.1.3 - 2026-12-31

- Six-month auto snapshot release v0.1.3 (2026-12-31): patch bump by the auto-release workflow (author-approved 2026-12-29), tests gate green before release; GitHub release, PyPI publish and Zenodo archive follow from the tag. Previous Zenodo DOI stays labelled v0.1.2 until the new archive DOI is connected.
- **Monthly update that runs by itself (2026-12-31).** `tools/monthly_run.py` and `.github/workflows/monthly-update.yml` read the World Bank on days 1 to 3 (492 measures and all projects with a board date since 2025), compare every value with the month before, and on day 10 write the completeness numbers, test the exact restore and seal the month. The result reaches the app when the author merges it. The app shows the newest value of each measure and what changed. First read on 2026-12-31 to close two gaps: the newest values of the 12 country-page measures (2025), and the World Bank projects of 2025 and 2026 (1,014 for the countries here). The first registered month is January 2027. No forecast is issued: no method has passed the readiness gate.
- **Check and repair of the whole app (2026-12-31, by Claude, asked for by the author).** A country page opened by a link now shows its data; it used to say "shard could not load", online too. The data table opens on a dataset that has rows (77 countries opened empty before, 44 of them with indicator values inside) and shows the number of rows of each. A country opened once opens offline. The app no longer deletes the offline copies of the author's other apps on the same address. Ask and Search find "UK", "US", "South Korea" and "Ivory Coast", and no longer take Somalia for Mali. Phone: whole names in the bottom bar, shorter header, no sideways scroll, table rows as blocks. An update is no longer announced on the first visit. Data, records, studies and sealed protocols are unchanged. Every fault: [ISSUES.md](ISSUES.md).
- **Checks and upkeep (2026-12-31).** `tools/browser_check.cjs` tries the app in a real browser on every change, all 249 countries included. `tools/sums.py` writes and checks `SHA256SUMS`, now also on every change; before, the list did not fit. New workflows copy `docs/wiki/` to the wiki and run the OpenSSF Scorecard. The half-yearly release installs brotli, without which it would have stopped. Actions are pinned to exact versions. Texts that still said "private" or "OSF HELD" are corrected; dated records are not rewritten.

- All-data PWA shards (2026-12-30): every country (249) and continent (7) lazy-loads a shard with every record inside the named sources — deep records full (India + Pakistan), World Bank projects full rows, UNSC Q4 2026 vote rows, ReliefWeb rows, bulk counts by year (UNGA/UNSC/IPU NC counts only), WDI 492 series all years, snapshot 12 series, sectors — searchable/filterable/paginated (25/page) on country pages, continent totals, Ask full-data link, multiverse views show inside facts or unknown. Correction: GB/US UNSC Q4 2026 votes were undercounted as 0 in the sealed expansion (name-map bug); recomputed 21 each, sealed file untouched. Headless QA 53/53 across all pages/datasets.

- Per-country bulk decisions in app (2026-12-30): Ask, Decisions and country pages now show bulk decision-like records inside for all 249 (counts by type, source and year, origins-2026; Tier A 195, B 49, C 4, 1 UNKNOWN), from `data/decision_coverage.json` cross-checked against the sealed decision-coverage runs. Deep checked records remain India + Pakistan only; bulk is not deep checking.

- PyPI long description prepared for the next release (2026-12-30): `docs/PYPI.md` added and wired as `readme` in `pyproject.toml`, with `[project.urls]` (Homepage, App, Documentation, Changelog, Issues, OSF, Zenodo). The published v0.1.2 PyPI page has no project description and PyPI metadata cannot be edited after upload, so the description appears only from the next version Keyur approves; no release was made for this fix.

## 0.1.2 - 2026-12-30

- Zenodo v0.1.2 DOI [10.5281/zenodo.25774259](https://doi.org/10.5281/zenodo.25774259) published and connected everywhere current (2026-12-30); v0.1.1 DOI [10.5281/zenodo.25772509](https://doi.org/10.5281/zenodo.25772509) and v0.1.0 DOI [10.5281/zenodo.25768573](https://doi.org/10.5281/zenodo.25768573) kept in dated/historical records. No new release for this DOI sync.

- Consistency sync: novelty/SOTA edition 2026-12-30 (public, OSF 10.17605/OSF.IO/EJZV4, Zenodo v0.1.1 10.5281/zenodo.25772509, tests 210/210, bulk 152 files); roadmap/support synced; historical wave-3/refusals docs labelled historical, numbers untouched; banner chart regenerated 210/210.
- Harvard Data Science Review article proposal submitted 2026-12-30, manuscript HDSR-2026-333 (proposal only, not an accepted paper).
- Released 2026-12-30 on Keyur's exact-version yes: GitHub release v0.1.2 + PyPI publish follow from the tag; Zenodo DOI stays labelled v0.1.1 (10.5281/zenodo.25772509) until the v0.1.2 archive DOI is connected.

## 0.1.1 - 2026-12-29

- Second snapshot release v0.1.1 (2026-12-29): decision coverage complete 248/249, PWA audit fixes, all green; synced GitHub/PyPI/Zenodo on release.
- Zenodo v0.1.1 DOI [10.5281/zenodo.25772509](https://doi.org/10.5281/zenodo.25772509) published and connected everywhere current (2026-12-29); v0.1.0 DOI [10.5281/zenodo.25768573](https://doi.org/10.5281/zenodo.25768573) kept in dated/historical records. No new release for this DOI sync.

- Decision-coverage expansion (2026-12-29): licence-clear sources for the 54 unknown, protocol sealed `52d52895…`; Factbook Government profiles (CC0, 240/249 matched, 3,904 fields) + Wikidata elections (CC0, 90,790 items, 226 codes) + ReliefWeb (CC BY) + Natural Earth (public domain); tiers separate 195 A + 49 B + 4 C = 248/249 any record inside, 1 UNKNOWN (US minor outlying islands); full PDF 12pp verified 249/249 names.

- All-green fix (2026-12-29): docs index links DECISION_COVERAGE_2026-12-29.md; PWA/README stale unreleased wording removed, Zenodo DOI 10.5281/zenodo.25768573 added to remaining About/Ask lines; service-worker cache v10.

- Decision-coverage run origins–Dec 2026 (2026-12-29): protocol sealed `82dee828…`; UNGA 954,382 / UNSC 41,559 vote rows (NC), WB 22,525 projects, IPU 278 elections (NC-SA), CR-UNSC 2,815 resolutions; 195/249 ≥1 bulk decision-like inside, 54 UNKNOWN, deep India+Pakistan separate; full PDF 12pp verified 249/249 names. History baseline before live monthly from 1 Jan 2027.

- v0.1.0 released (2026-12-29): repo public, GitHub release v0.1.0,
  PyPI `kp26-world-ledger` 0.1.0, Zenodo DOI [10.5281/zenodo.25768573](https://doi.org/10.5281/zenodo.25768573);
  OSF preregistration DOI 10.17605/OSF.IO/EJZV4. Wiki (9 pages) and
  PWA live. DOI connected in README/CITATION/NOTICE/docs/wiki.

- OSF preregistration submitted and DOI approved (2026-12-29):
  [10.17605/OSF.IO/EJZV4](https://doi.org/10.17605/OSF.IO/EJZV4)
  ([OSF page](https://osf.io/ejzv4/overview)), CC BY 4.0 for
  registration/documents. README/CITATION/NOTICE/docs connected.
  Repo still private, unreleased; no Zenodo/PyPI/public step yet.

- Full final exploratory PDF rebuilt (2026-12-29, private): 20 pages, code-generated (`tools/build_final_pdf.py`) with all 249 countries by continent, 24 sectors, 38 sources, 20 records, fresh/promises, forecast horizons, gaps, charts; extracted text verified 249/249 names. Rule added to docs/MONTHLY_UPDATE.md: every live-run PDF code-generated full detail. OSF HELD, not submitted.

- Nav/language/fonts multiverse audit, V17 (2026-12-29, private):
  author V16 screenshots showed bottom nav/search placeholder stuck
  in Gujarati after switching, unchecked RTL languages mirroring
  English, Tamil tofu boxes, code `IN` translated as "in", `A+`
  losing its `A`, mixed English. Root cause: translation walker
  cached Gujarati chrome as "original". Managed chrome now excluded
  and retranslated last every switch; RTL only for translated Urdu,
  unchecked languages stay LTR English with honest label; bidi CSS;
  full-sentence word-order phrases; all-caps codes preserved;
  hyphen/underscore tokens split. Packs expanded to full page
  vocabulary (895 entries x14, Urdu 811; remaining Latin only proper
  names/technical terms). Embedded subset Noto UI fonts
  (`app/ui-fonts.css`, `tools/build_ui_fonts.py`, OFL-1.1) cover
  every used character. Language-coverage chart added; audit in
  `docs/MULTIVERSE_AUDIT_2026-12-29.md`. Tests 205/205. New seal
  `snapshots/2026-12-nav-lang-fonts/` (old seals untouched).

- Language quality, final app edit (2026-12-29, private): author
  evidence PDF was Gujarati script but Hindi words — packs were
  Hindi transliterated into each script. Function words/common
  terms are now real vocabulary in all 15 non-English languages
  (Urdu pack expanded), English articles dropped instead of left
  in English, download vocabulary translated, slash tokens split.
  Tests 195/195. Zero-dependency toolkit verified locally: wheel
  builds and installs in a clean venv, `world-ledger` CLI runs,
  dependencies = [] (brotli optional only); not published.
  New seal `snapshots/2026-12-lang-quality/` (old seals untouched).

- Selected-language downloads, proper-script PDF (2026-12-29,
  private): author evidence PDFs with Gujarati selected came out
  English/transliterated. Now every format (PDF/TXT/MD/DOC/CSV/JSON)
  translates title, body, CSV cells and brand lines through the
  same 16-language packs as the UI, and the PDF embeds a subset
  Noto font per script (Identity-H + ToUnicode + ActualText;
  `app/pdf-fonts.js`, `tools/build_pdf_fonts.py`, OFL-1.1 in
  `docs/FONT_LICENCES.md`) so all 15 non-English languages render
  in proper script — Indic matras reordered, Urdu joined + RTL,
  Latin runs in Helvetica — with exact extraction (pdftotext
  returns Gujarati/Devanagari). Verified jsdom E2E 16 languages x
  6 formats + full function audit 52/52. New seal
  `snapshots/2026-12-lang-downloads/` (old seals untouched).
- Fuzzy Ask (2026-12-29, private): author screenshot "Hi hows ind
  doing" gave a Pakistan fresh item. Greetings/typos now understood
  (ind = India, pak = Pakistan, hows = how is, one-typo country
  names, unique prefixes) and the precise country summary answers
  first. Full small-stuff audit of every page/flow in the
  environment before the APK: 117/117.
- Precise Ask answers (2026-12-29, private): "How is India doing?"
  now answers like a careful assistant — simple summary, key-numbers
  table (value, year, World Bank WDI source), decisions/fresh,
  unknowns named, forecast not issued with reason, tappable next
  questions; no record dump for a general country question.
- Clean downloads, perfect PDF (2026-12-29, private): author PDF
  flaw — "Download this page" on Compare dumped all 249 country
  selector options, filters/buttons, "?" for Côte d’Ivoire/Réunion/
  Åland/Curaçao, and raw indicator codes. Now every format
  (PDF/TXT/MD/DOC/CSV/JSON) and every entry point carries
  selected/content only: page download uses the structured
  comparison/detail/cleaned page content, controls/filters/selector
  lists/filtered-out cards removed, human indicator labels only.
  PDF is a colourful branded A4 table (teal header band/table, gold
  rule, zebra rows, footer), WinAnsi so accented names and × render
  properly, other scripts transliterated to readable Latin in PDF
  (full Unicode kept in other formats) — never "?". DOC renders a
  styled table, not a text dump. OSF HELD.

- Decisions filters all-values + Compare whole page + About/Trust +
  readable pages (2026-12-29, private): author flaws — Decisions
  country filter only India/Pakistan/US, signal types only those
  present, year 2010/2020 nothing honest; compare expanded as overlay
  dump over Decisions. Now all 249 countries, 7 continents, every
  sector, all 15 signal types + none, all 6 labels, all 4 kinds, any
  year origins-2026 selectable with loaded counts (0 = unknown, never
  "nothing happened") and honest unknown panels. Compare is its own
  page #/compare (pill only in tray): compact controls, readable
  sticky scroll table, download format chooser. About/Trust first:
  who Keyur/lab, contact ORCID/GitHub/lab email, KP26 (Muse
  assistant) only-assistant credit, licences, simple+standard,
  download/share; Ask answers curiosity questions about project/author
  grounded, personal unknowns stay unknown. Every page simple-first
  intro card; long lists collapse. Verified jsdom E2E Decisions 46/46,
  Compare 51/51, About/readable 60/60. New seal
  snapshots/2026-12-decisions-compare-about/. OSF HELD.

- Compact compare tray + download format chooser (2026-12-29, private):
  author phone flaw — compare tray floated full-width on every page,
  poor visibility. Now hidden with no selection, a compact
  high-contrast pill (count + names, Open/Clear/close) above the
  bottom nav when minimized, expanded table/controls only on Open,
  Minimize/Close, reopen from Countries. Every download (page,
  detail, comparison, builder slices) asks the format first:
  PDF/TXT/MD/DOC/CSV/JSON, KP26 Research Lab branded each; PDF is a
  real generated A4 PDF (pdfinfo/pdftotext verified), Android saves
  binary via base64 bridge with correct MIME. Verified in jsdom E2E
  67/67 (all nav, tray states, each format content, share/print/Ask/
  language). New seal snapshots/2026-12-compare-tray-download/. OSF HELD.

- Phone navigation crash fix (2026-12-29, private): author screenshot
  showed blank language dropdown, stuck "Checking connection…", dead
  cards/bottom nav. Root cause: compare code used CI/kp26Store before
  their declarations, crashing app.js before router/language/Ask ran.
  Both declared at top now; store has in-memory fallback; topbar no
  longer clips the language selector; link click fallback; filters
  never hide page cards; connection status set first. Verified by
  DOM click-through of all 9 bottom-nav pages, all home cards,
  Gujarati/Hindi/English, Ask, forecast, compare, filters.

- Unlimited compare + every-page quick filters + QA sweep (2026-12-29,
  private): compare tray cap removed — any countries (all 249) and any
  continents (all 7) mixed, add/remove/clear/select-all, scrollable
  side-by-side table, continent medians with known counts, branded
  comparison download/share. Same filter bar on all 9 pages + detail:
  search, continent, sector, year, known/unknown, tier, source,
  licence, fresh, sort A-Z/date/value, clear all, result count, chips.
  QA sweep docs/QA_SWEEP_2026-12-29.md; service worker now caches the
  language packs (cache v5); storage numbers regenerated; new seal
  snapshots/2026-12-compare-filters/. Tests 153/153. OSF HELD.

- Multi-page app redesign (2026-12-29, private): author phone check —
  installed APK worked and answered, but one single page was too
  complicated. Now 9 pages (Home, Earth, Countries, Sectors, Decisions,
  Forecast, Ask, Download, About / Trust), one page at a time, bottom
  nav on phone, top nav on tablet, sidebar on laptop, cards not walls,
  simple + standard kept, Ask five checks / download builder / forecast
  249 preserved, legacy anchors still work. New seal
  snapshots/2026-12-multipage/ (old seals untouched). Detail pages per country/continent/sector/entity-source (company
  data not inside yet, labelled unknown), branded shareable download
  per page (KP26 Research Lab marking, author, source/licence/hash/
  date/language+validation), global search, compare tray, dark/light,
  text size, print/PDF view, offline status, favourites/recently
  viewed (device only), keyboard shortcuts, focus/contrast, language
  architecture (English full; Gujarati/Hindi starter packs pending
  author verification; 37 more listed machine/unchecked with English
  fallback; RTL; locale numbers/dates). Tests 140/140, 16-language UI packs.
  Test-signed APK rebuilt for author check; not a public release.
  OSF HELD, no push by worker.

- Gap closing (2026-12-29, private): UNSC Q4 votes closed, WHO female layer added, per-series licence clearance lists; UNGA/UCDP/Ember/WDI Dec-2026 honestly impossible today with evidence. Totals 152 files / 224,872,684 bytes, 38 sources. See docs/GAP_CLOSING_2026-12-29.md. OSF HELD, no push, no exploratory.

- FINAL integration + wave 3 (2026-12-29, private): wave2A
  (religion CC0, sport CC BY, disasters CC BY, space CC-BY, cyber
  CISA CC0 clear + EuRepoC CC BY-NC quarantine), wave2C (WHO
  both-sex 32 replaces wave-1, UNESCO UIS both-sex 20 replaces
  wave-1 in SA layer, ILO missing-4 added 15/15), wave2D
  (licence clearance CONDITIONAL verdicts + Dec-2026 aggregates)
  integrated licence-segregated. Totals **144 files /
  224,473,051 bytes** (bulk 121/205,597,910, SA 5/18,685,897, NC
  quarantine 18/189,244), 34 sources, **24/24 sectors non-empty**.
  Wave 3 integrity + final five implemented/tested
  (`src/world_ledger/wave3.py`, `docs/WAVE3_AND_FREEZE_GATE.md`):
  adversarial mutations, evidence independence, comparability
  refusals, replay as-of, claim robustness, no-grand-score
  integrity report, tournament, uncertainty decomposition,
  canaries, denominator registry, heartbeat, licence recheck,
  anomaly queue, country audit; protocol lock+amendments,
  statistical known-answers, negative controls/BH, clean-env
  verifier, PROV/FAIR/RO-Crate. **Freeze gate verdict NOT READY**
  (Dec-2026 gaps + conditional licences, failures not hidden).
  Expansion stops - no wave 4. Assistant used: KP26 (Muse
  assistant), the only AI assistant; author KEYUR SHAILESHKUMAR
  PATEL. Tests 136/136. **OSF HELD - not submitted. No push by
  agent; local commit only. No final exploratory run.**

- All-data integration wave 2 (2026-12-29, private): wave2B staging
  integrated licence-segregated - FAO FAOSTAT CC BY 67/69 domains
  (10 core retained + summary, GT/EM refused NC-SA), WFP CC BY-IGO
  aggregate complete 1990-2026, GDELT 48-day sample aggregate, EIA
  INTL public domain, CHIRPS CC0 sampled. Totals 109 files /
  224,112,603 bytes (bulk 93/206,556,626, SA 4/17,431,128, NC
  quarantine 12/124,849), 26 sources, 19/24 sectors non-empty.
  Wave2A/C/D staging was NOT present at integration time:
  religion/sport/disasters/space/cyber remain empty/unknown,
  WHO/UNESCO/ILO remain wave-1 files, fetching not finished.
  Blueprint fixes + improvements implemented/tested (seal hash-binds
  bulk_index + bulk manifests, forecast-seal recompute, snapshot
  immutability, diff, source health, completeness, revision impact,
  anomaly, aliases, temporal/uncertainty labels, independent
  verifier CLI, repro export, restore drill, hash-chained manifest
  unsigned by default) - `docs/WAVE2_BLUEPRINT.md`. Assistant used:
  KP26 (Muse assistant), the only AI assistant; author remains
  KEYUR SHAILESHKUMAR PATEL. Tests 129/129. **OSF HELD - not
  submitted. No push by agent; local commit only. No final
  exploratory run.**

- All-data integration wave 1 (2026-12-29, Keyur approved, private):
  staging waves A-F integrated licence-sorted - 86 files,
  150,160,492 bytes (bulk 70/
  132,604,515 B, SA 4/
  17,431,128 B, NC quarantine
  12/124,849 B);
  bulk_index provenance graph; 24-sector completeness matrix; refusals
  link-only doc; report system (249+7 pages, decision template, 2016
  labelled template); PWA Earth view/select/compare/download builder;
  grounded Ask five checks; revision history (never overwrite),
  contradiction detector, promise-vs-evidence, early-warning labelled,
  correction workflow, offline packs, columnar/query API, calibration
  vs baselines + Wilson intervals, entity aliases, adversarial audit,
  Dockerfile. WB gate bug fixed (28 joint/NC series refused). Tests
  120/120. **OSF HELD - not submitted. No push by agent; local commit.**

- State of the Art (SOTA) comparison report (2026-12-29, Keyur's
  direction): `docs/NOVELTY_AND_STATE.md`, latest dated edition,
  linked prominently in README + docs index + OSF attach list.
  Today's exact state, referenced comparison vs World Bank WDI,
  Our World in Data, GDELT, ACLED, Metaculus and Google News from
  official pages accessed 2026-12-29, novel combination, what is
  not novel, no unverified world-first claim, rating/path.
  Private, unreleased.

- OSF draft bulletproof revision (2026-12-29, pre-OSF audit 6 must-fix):
  H2 falsifiable (N>=30 resolved, first 12 monthly cohorts, else NOT
  TESTED; readiness gate defined), H1 reporting commitment, H3 audit
  denominator, H4 implemented seal/restore wording, tiered
  gate-conditional description, forecast report/107 tests/PWA/security
  updated, OSF form licence CC BY 4.0, checklist current, DOI
  insertion map. Draft text changed — exact approval needed again.
  Nothing submitted. Private, unreleased.

- Advanced PWA app (2026-12-29, Keyur's direction): Ask the Ledger
  panel (search any country/decision/forecast; answers only from
  inside data with label/source/unknown, simple + standard),
  forecast-report section with all 249 countries grouped by
  continent, install-prompt handling, offline/online status,
  sticky advanced navigation, manifest shortcuts, service-worker
  cache v3. Compact forecast report embedded in `app/data.js`
  (latest values joined from country index). No APK claim — APK
  wrapper later; Pages/Wiki unlock when public. Tests 107/107.
  Private, unreleased.

- Every-country forecast report (2026-12-29, Keyur's direction):
  `tools/build_forecast_report.py` generates
  `docs/FORECAST_REPORT.md` + `data/forecast_report.json` covering
  all 249 countries by name grouped by continent — tier, latest
  joined values or unknown (215/34), decision records inside
  (India + Pakistan deep, others honestly no checked decision
  record yet), fresh, promises, forecast status at
  3/6/12/24/36/48/60 months (sealed only if readiness gate
  passes; today all not issued with reasons, probabilities 0),
  no-change baseline, unknowns, simple + standard reading.
  Tests 102/102. Private, unreleased.

- KP26 Method credit (2026-12-29): README "Built with the KP26
  Method" section, `docs/KP26_METHOD_CREDIT.md` (kp26-method repo,
  kp26kit 1.2.6, principle-by-principle mapping, World Ledger as
  application/proof-of-use, honest not-imported-yet status),
  `CITATION.cff` reference entry, OSF draft Method-credit paragraph
  (draft text changed; exact-text approval needed again before
  submission). Private, unreleased.

- Visual perfection + usual repo files (2026-12-29): colourful
  exact-data charts in `assets/` (data-art banner, continent counts,
  snapshot coverage, Run A 54/5/1, registry 37/71 by category,
  benchmark storage ratios) generated by `tools/build_assets.py`
  with numbers asserted from the data files, embedded in README
  with captions and alt text. Added `SECURITY.md`,
  `CODE_OF_CONDUCT.md`, `SUPPORT.md`, `.github/ISSUE_TEMPLATE/`
  (bug, data correction, reproduction, config) and
  `.github/PULL_REQUEST_TEMPLATE.md`. Private, unreleased.

- Advanced layer (2026-12-28): roadmap, security/ethics and
  accessibility checklist docs; generated data-quality scorecard
  (`tools/build_scorecard.py`); country profile generator for any
  of 249 (`tools/country_profile.py`, India example committed);
  forecast readiness gate in code (`src/world_ledger/readiness.py`)
  refusing demo/null-probability/retrospective/unverified-licence
  forecasts. Tests 98/98. Private, unreleased.

- Sources and licences maxed (2026-12-28): `docs/SOURCES_AND_LICENCES.md`
  generated from `data/source_registry.json` by
  `tools/build_sources_doc.py` — all 108 source families with category,
  scope, access, licence status, recorded terms, cadence and ingestion
  gate; 37 licence-verified / 71 to-verify; category counts; counting
  model 3,984 / 46,454 / 401.6; project dual licence; 6 refused
  third-party World Bank series; attribution rules. Linked from README,
  docs index and wiki. Private, unreleased.

- Benchmarks (2026-12-28): `tools/run_benchmarks.py` measures validator
  time, test count, country search, snapshot load, chunk dedupe/restore
  hash, storage ratios, UI data size, coverage and Run A forecast
  baselines; `docs/BENCHMARKS.md` + `benchmarks/results.json`, method/
  machine/repeats/limits recorded, no comparative claim. Tests 89/89.

- Repo lab-perfection (2026-12-28): colourful README (badges, at-a-glance
  and results tables, Mermaid flow, quickstart; no logo banner), in-repo
  wiki pages `docs/wiki/` interlinked, final GitHub topics in
  `osf/REPO_METADATA.md`, stale README lines corrected. Private,
  unreleased; push by Keyur-approved route only.

- Every country by name (2026-12-28, Keyur's note): 249 entries grouped
  by continent in code/data/UI/docs, searchable; India special focus
  (Tier 3, Gujarati/Hindi/English author check), Pakistan Tier 3 deep
  pair; 215 latest-value joins, 34 unknown. CLI countries/country,
  validator + tests. Private, unreleased.

- Licence decided 2026-12-28, same dual licence as AI AUDIT ACT KP26:
  code AGPL-3.0-only (`LICENSE` full text) or commercial
  (`COMMERCIAL.md`), documents CC BY 4.0 (`LICENSE-DOCS.md`),
  SPDX headers on every code file incl. `src/`, licence fields in
  `pyproject.toml`/`CITATION.cff`, docs index `docs/README.md`,
  `LICENSE_DECISION.md` removed. Data licences per-source unchanged.

- Exploratory Run A (till 2022) and Run B (real, till 2026) under
  `study/run_a_till_2022/` and `study/run_b_till_2026/`, each protocol
  SHA-256 sealed before analysis, runner
  `tools/run_two_exploratory.py`; OSF draft updated with both runs,
  monthly schedule plan and confirmatory H1-H4. Nothing submitted.

### 0.1.0 - 2026-12-28 (not released)

Local, private build. Nothing published: no release, no tag, no PyPI
upload, no DOI.

- Added the `world_ledger` Python package under `src/` with a
  `world-ledger` console script (`pyproject.toml`, version 0.1.0).
- CLI subcommands: `validate`, `ingest-world-bank`, `snapshot`,
  `seal`, `chunk`, `shrink-pack`, `restore`, `query` (alias
  `index`), `forecast-score`, `study-check`.
- `validate` and `seal` delegate to `tools/monthly_update.py`;
  `ingest-world-bank` checks the licence gate in
  `data/source_registry.json` first, then delegates to
  `tools/ingest_world_bank.py`.
- New modules: content-addressed chunk store with dedupe and Merkle
  root, exact brotli/gzip pack and hash-gated restore, in-memory
  index/query over countries, records and indicators, forecast
  horizon validation with Brier/log scoring against a baseline
  (demo/null-probability forecasts refused), and read-only study
  protocol seal verification.
- Added `CITATION.cff` (no DOI, licence field omitted while
  undecided), `CONTRIBUTING.md`, `LICENSE_DECISION.md` flagging the
  undecided licence, and a read-only CI workflow
  (`.github/workflows/tests.yml`).
- Added `tests/test_package.py` covering chunk dedupe/Merkle,
  shrink-pack restore gate, forecast scoring and CLI help for every
  subcommand.
