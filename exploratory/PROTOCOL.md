# Exploratory run protocol — KP26 Global Uncertainty

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).
Written and SHA-256 sealed BEFORE the run, 2026-12-28. Private local only.

## Labelling (binding)

This is an **exploratory** run. It is **not confirmatory**, not
preregistered evidence for any forecast claim, and no result here may be
headlined as confirmatory. Its job is to audit the prototype against its
own rules, find failures/nulls, and decide what to build next. Any
confirmatory claim needs a separate preregistered protocol, sealed before
its data are seen.

## Questions

- Q1 Coverage/completeness: what is actually loaded vs the stated frame,
  tiers, eras, sectors, universes? Where are the gaps/nulls?
- Q2 Signals/sectors/universes: counts by signal type, sector, universe,
  claim type, ledger kind, era, country. Any empty cells?
- Q3 Open checker: does every claim line resolve to records + sources +
  label + date + checked date? Any orphan or universe-mixing line?
- Q4 Storage/retrieval: re-measure file sizes, compression, per-record
  bytes, chunk dedupe, lookup timing on this machine.
- Q5 Forecast format dry run: horizons exactly {3,6,12,24,36,48,60}
  months, probability null everywhere, falsifier present, fast-effect
  flags on 3/6-month horizons. No probability issued.
- Q6 Known-answer gates: validator accepts the real data and refuses
  deliberately broken copies (unlabelled, unsourced, universe-mixed,
  probability-in-demo, unreconciled counts).
- Q7 First ingestion batch: licence-verified source only (World Bank WDI,
  registry id `world_bank_wdi`, CC BY 4.0 default, third-party series keep
  own terms — so only series whose metadata source is World Bank /
  national accounts are ingested). India, Pakistan, World aggregate.
  Definitions, source organisation, retrieval date, API last-updated and
  missingness recorded. Correlations computed only with n, period,
  missingness, labelled correlation-not-causation.

## Data

Existing prototype data (`data/records.json`, `data/countries.json`,
`data/source_registry.json`, `data/storage.json`) as sealed in snapshot
2026-12, plus the Q7 ingestion batch fetched after this protocol is
sealed. No other data. No scraping. Official API only, identified agent.

## Gates

- G1 Protocol sealed (SHA-256 in `exploratory/PROTOCOL.sha256`) before run.
- G2 Validator must return VALID before and after ingestion/UI updates.
- G3 Full unit tests must pass; new ingestion/correlations get new tests.
- G4 Known-answer refusals must actually refuse (Q6); a gate that passes
  broken data is a failed result, reported as such.
- G5 No probability, no causal claim from correlation, no completeness %
  without a known denominator.
- G6 Failures, nulls and deviations are reported in RESULTS, not hidden.

## Outputs

`exploratory/RESULTS.md`, `exploratory/results.json`,
`data/indicators.json` (ingestion batch), updated UI/README/brief,
resealed snapshot. Deviations from this protocol logged in RESULTS.

## Not in scope

Public release of any kind; live/global fresh feed; real sealed forecast;
phone rendering; kp26kit/Vidya/FS-AI engine runs (designed/candidate
status unchanged unless actually run and measured).
