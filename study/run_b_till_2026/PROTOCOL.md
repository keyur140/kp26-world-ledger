# KP26 World Ledger — Exploratory Run B (real, till 2026) Protocol

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent)
ORCID: https://orcid.org/0009-0008-5261-043X
Date written: 2026-12-28 · Status: EXPLORATORY, sealed before analysis
Affiliations: (1) MSc Artificial Intelligence student, Department of
Computer Science, Brunel University London, UK; (2) Independent researcher.
Conducted independently; not an official Brunel University London project.

## Honesty label

Exploratory, not confirmatory. "Till 2026" means latest available in
each source, stated per source: whole-world indicators through 2024
(World Bank WDI retrieved 2026-12-28; no 2025/2026 indicator values
exist in the snapshot and none will be invented), ledger records and
fresh item through December 2026 (checked 2026-12-28). No forecast
probability is issued; scored outcomes remain 0.

## Data (fixed before analysis)

`data/world_snapshot.json`, `data/indicators.json`,
`data/records.json`, `data/countries.json`,
`data/source_registry.json`, snapshot manifests. Aggregates excluded
from cross-country correlations; missing never imputed.

## Questions

B1 Coverage: entities, values, missingness overall, per series, per
continent; latest year actually present per series.
B2 Association: 2024 cross-country correlations and 2000-2024 country
means (>= 10 years), n >= 30, correlation-not-causation.
B3 Change: 2000 -> 2024 and 2022 -> 2024 distributions per series.
B4 Ledger state till Dec 2026: records by universe, sector, signal,
claim label, kind; fresh items; promise tracker; null sectors and
universes reported.
B5 Forecast dry-run: format demo horizons 3, 6, 12, 24, 36, 48, 60
months checked for falsifier, reasons for/against, probability null;
fast-effect horizons identified. This validates format only.
B6 System gates: validator and test suite status recorded by the
runner's own checks where recomputable; storage/snapshot hashes
recomputed.

## Rules

Every number recomputes by `tools/run_two_exploratory.py run-b`;
runner refuses if this protocol's seal mismatches. Deviations logged
in RESULTS.md; this file never edited after sealing.
