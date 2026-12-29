# Changelog

KP26 World Ledger. Author: KEYUR SHAILESHKUMAR PATEL.
Dated entries are records of what happened; they are not rewritten.

## Unreleased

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
