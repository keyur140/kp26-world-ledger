# KP26 World Ledger — Whole-World Exploratory Study Protocol

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent)
ORCID: https://orcid.org/0009-0008-5261-043X
Date written: 2026-12-28 · Status: EXPLORATORY, sealed before analysis
Affiliations: (1) MSc Artificial Intelligence student, Department of
Computer Science, Brunel University London, UK; (2) Independent researcher.
Conducted independently; not an official Brunel University London project.

## Honesty label

This is an exploratory study. Nothing in it is confirmatory. No hypothesis
here was registered before the data existed; the protocol is sealed before
*this analysis* runs, so the analysis cannot quietly change its questions.
Confirmatory claims belong to the future OSF registration (see `osf/`),
scored on data that does not exist yet.

## Data (fixed before analysis)

- `data/world_snapshot.json` — World Bank WDI, all economies, 12 series
  whose source organisation is Country official statistics / National
  Accounts or the World Bank itself (CC BY 4.0 gate; third-party series
  refused and listed). Years 1960–2024 as available.
- `data/countries.json` — 249-entry frame, seven continents.
- `data/records.json` — 20 labelled records, India + Pakistan deep example.
- `data/source_registry.json` — 108 source families, licence status.
- Snapshot manifest SHA-256 in `snapshots/world-2026-12-28/MANIFEST.json`.

## Questions (exploratory)

Q1 Coverage: how complete is the whole-world snapshot — entities, values,
missingness per series, per continent (frame join), per decade?
Q2 Sectors: which sectors have real whole-world data now, which are
refused/unknown (health, education, technology, environment, military)?
Q3 Association: cross-country correlations (latest common year and
2000–2024 country means) between series pairs, with n, period, and
correlation-not-causation label. Shared-trend and income-confounding
warnings attached. No causal language anywhere.
Q4 Change: 2000→2024 change distribution per series (median, quartiles,
share improving by series direction where direction is unambiguous).
Q5 Ledger state: records by universe/sector/signal/label; null sectors
and universes reported, not hidden.
Q6 System gates: known-answer refusals (unlabelled, unsourced,
demo-probability, universe-mixing, causal-correlation, third-party
series) must all refuse; validator and tests green.
Q7 Storage: snapshot size, chunk dedupe, Shrink exact pack ratio,
restore hash gate, retrieval timing on this machine.

## Analysis rules

- Aggregates (World, regions, income groups) excluded from cross-country
  correlations; economies only, n reported per pair.
- Missing values never imputed. Pairs use pairwise-complete data.
- Correlations: Pearson r, n ≥ 30 countries required to report.
- Every number in RESULTS.md must recompute from the snapshot files by
  `tools/run_study.py`; charts data exported as JSON, not hand-typed.
- Nulls and failures reported in the same table as successes.
- Deviations logged in RESULTS.md with reason; protocol never edited
  after sealing — corrections go in a dated deviation note.

## Forecast note

No forecast probability is issued in this study. Forecast format and
scoring plan are specified for the future confirmatory registration:
horizons 3, 6, 12, 24, 36, 48, 60 months; sealed before outcome;
Brier/log score against no-change and base-rate baselines; misses
published. Demo records carry no probability (validator-enforced).
