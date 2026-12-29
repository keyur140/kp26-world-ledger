# KP26 World Ledger report system - wave 1

Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent). OSF: **HELD - not submitted.** Private, unreleased.

- Countries: 249 pages in `countries/`; continents: 7 pages in `continents/`.
- Bulk: 86 files, 150,160,492 bytes; buckets {'bulk': {'files': 70, 'bytes': 132604515}, 'bulk_sa': {'files': 4, 'bytes': 17431128}, 'quarantine_nc': {'files': 12, 'bytes': 124849}}.
- Provenance graph: 152 nodes, 494 edges (file -> source -> licence).
- Contradictions detected: 0.
- Calibration: Run A drift 5/60 vs no-change 54/60 (Wilson95 [0.0361, 0.1807]); sealed forecasts 0, probabilities 0.

## Promise vs evidence (labelled)

- Indus Waters Treaty river allocation and dispute process (made 1960, status disputed): India: held in abeyance. Pakistan: illegal, rights preserved.
- Cessation of firing and phased de-escalation (made 2025-05-10, status unknown): Both sides stated commitment in May 2025; no independent compliance series loaded in v1.
- Bilateral settlement of outstanding issues (India position) (made 1972 onward, status disputed): India: bilateral only. Pakistan: UN resolutions and facilitation welcomed.

## Early warning (labelled)

- No early-warning signal is defined or validated yet; UCDP preliminary 2026 candidates and GDELT norm counts are inputs, not warnings.

## Disagreement (labelled)

- Disputed promises above are kept visible, unresolved; contradiction detector output is in the index summary.

## What-if (labelled scenarios, not forecasts)

- No what-if scenario has been run; any future scenario must state assumptions, baseline and uncertainty interval.

## Sector completeness

See `../docs/SECTOR_COMPLETENESS.md` (24 sectors, exact source/licence/coverage/denominator/gap). Sectors with no licence-clear bulk source: religion, sport, disasters, space, cyber.

## Pages

- `decision_template.md` - effect-chain template
- `example_2016.md` - 2016 example or labelled template
- `continents/` and `countries/` - 7 + 249 pages
