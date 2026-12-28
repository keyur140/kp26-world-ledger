# Changelog

KP26 World Ledger. Author: KEYUR SHAILESHKUMAR PATEL.
Dated entries are records of what happened; they are not rewritten.

## Unreleased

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
