# KP26 World Ledger — Exploratory Run A (till 2022) Protocol

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent)
ORCID: https://orcid.org/0009-0008-5261-043X
Date written: 2026-12-28 · Status: EXPLORATORY, sealed before analysis
Affiliations: (1) MSc Artificial Intelligence student, Department of
Computer Science, Brunel University London, UK; (2) Independent researcher.
Conducted independently; not an official Brunel University London project.

## Honesty label and leakage controls

Exploratory, not confirmatory. This is a pseudo-out-of-sample exercise:
only values with year <= 2022 enter any Run A calculation, and every
forecast-style check uses only years <= its origin year to predict a
later year <= 2022. Leakage caveats that cannot be removed: the values
were retrieved in 2026 and may have been revised after 2022 (not the
vintage a forecaster saw then); the entity list and the 12-series
selection are the 2026 choices; the analyst knows post-2022 history.
Run A therefore tests pipeline and baseline behaviour, never forecast
skill as it would have been live. No probability is issued.

## Data (fixed before analysis)

`data/world_snapshot.json` (World Bank WDI, 296 entities, 12
licence-gated series, retrieved 2026-12-28), filtered to year <= 2022.
Aggregates excluded from cross-country and forecast checks; economies
only. Missing values never imputed; pairwise/complete-case only.

## Questions

A1 Coverage till 2022: values, missingness, per-series and
per-continent coverage with denominators stated.
A2 Association in 2022: cross-country Pearson correlations, n >= 30,
labelled correlation-not-causation.
A3 Change 2000 -> 2022 per series: median, quartiles, share rising.
A4 Forecast-style pseudo-out-of-sample checks: origins 2017-2021,
horizons 1-5 years, targets <= 2022, for every series where data
allows. Methods fixed now: (i) no-change baseline (origin value);
(ii) drift baseline (origin value + horizon x mean annual change over
the 5 years ending at origin, requiring >= 4 of 5 annual changes);
(iii) for strictly positive level series only, log-drift (mean annual
log change over same window). Metrics: MAE, RMSE, sMAPE (%), and
direction accuracy of change sign where actual change != 0. Reported
per series x horizon with n; pooled only within series. A method
"wins" a cell only on lower MAE; ties and nulls reported.
A5 Nulls: series/horizon cells with n < 30 reported as insufficient,
not hidden.

## Rules

Every number recomputes by `tools/run_two_exploratory.py run-a`;
runner refuses if this protocol's seal mismatches. Deviations logged
in RESULTS.md; this file never edited after sealing.
