# OSF Registration Draft — KP26 World Ledger

**Status: DRAFT for Keyur's exact approval. Nothing submitted.**
Author: KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
Affiliations: (1) MSc Artificial Intelligence student, Department of
Computer Science, Brunel University London, UK; (2) Independent researcher.
Conducted independently; not an official Brunel University London project.
KP26 Research Lab is the author's personal research name.

## Title

KP26 World Ledger: a checkable decision-and-forecast ledger for global
uncertainty — preregistered monthly snapshots, sealed forecasts and
open scoring

## Description (OSF form text)

KP26 World Ledger is a public-record research system that records
government decisions, stated reasons, connections and sector indicators
for the whole world in labelled layers (origins to present), surfaces
fresh decisions monthly, and issues sealed, scored forecasts at 3, 6,
12, 24, 36, 48 and 60 months. Every claim line is labelled fact,
official claim, independent report, inference, forecast or unknown,
carries source and date, and can be expanded in an open checker to its
evidence and snapshot hash. Five information universes (Past/Origins,
Reality Now, Fresh This Month, Forecast Futures, Counterfactual
What-If) are never mixed. Data come only from licence-verified public
sources; third-party series are refused until their own terms are
verified. Unknown means unknown: missing, stale, disputed and secret
material is labelled, never filled in.

Method credit: KP26 World Ledger was built with, and is a working
application and proof-of-use of, the KP26 Method by KEYUR
SHAILESHKUMAR PATEL, KP26 Research Lab (repository
https://github.com/keyur140/kp26-method; package kp26kit 1.2.6,
https://pypi.org/project/kp26kit/). The Method's principles —
seal before analysis, known-answer/readiness gates, scoring against
a no-change baseline, null results published, labelled claims,
licence-gated ingestion, hash-verified exact restore — are
implemented and tested in this project. Honest status: the kp26kit
package itself is not imported yet; sealing is a local SHA-256
manifest, and kp26kit integration is a named next test. Full credit:
docs/KP26_METHOD_CREDIT.md in the project repository.

## What is exploratory (already done, not confirmatory)

- Private prototype: 249-entry frame, every country by name grouped by
  continent (India special focus, Tier 3, author-checked
  Gujarati/Hindi/English; Pakistan Tier 3 deep pair; 215 entries join
  the sealed snapshot with latest values, 34 unknown), India + Pakistan deep example
  (20 labelled records), source registry (108 families), storage and
  chunk-store measurements, first World Bank ingestion, whole-world
  snapshot and exploratory study (protocol sealed before analysis).
- Exploratory Run A (till 2022): protocol sealed before analysis
  (SHA-256 503a3af13b27f584c80b52f7084475b886078ad90fcf04bb5afd2c283e54df4f);
  only year <= 2022 values (92,951 values, 43.34% missing, economies);
  pseudo-out-of-sample baseline checks, origins 2017-2021, horizons
  1-5 years, targets 2018-2022, 60/60 series-horizon cells reported;
  no-change baseline had lowest MAE in 54 cells, drift in 5, log-drift
  in 1. Revised-data leakage caveat applies (2026 retrieval); this is
  pipeline/baseline behaviour, not live forecast skill.
- Exploratory Run B (real, till 2026): protocol sealed before
  analysis (SHA-256
  87fcafe9a732877bdef05eca7e4dcbf0279ec0d0f565c44ebc9b18fa638ec7be);
  indicators through 2024 (96,946 values, 42.72% missing, economies),
  ledger records and fresh item through December 2026; 45 correlation
  pairs (2024) and 66 pairs (2000-2024 means), correlation not
  causation; forecast format dry-run at 3/6/12/24/36/48/60 months,
  probabilities issued 0, scored outcomes 0.
- These are development/exploratory. They earn no confirmatory claim.
  In particular Run A baseline results set the bar H2 must beat on
  future sealed forecasts; they are not themselves skill evidence.

## Confirmatory hypotheses (future data only)

H1 (coverage): each monthly snapshot will report completeness against
its stated denominator; the share of frame countries with at least one
checked decision record in the trailing 12 months will be reported
with its denominator, whatever the value. No target is promised.
H2 (forecast skill): sealed 6- and 12-month directional sector
forecasts, issued only when the method gate passes, will be scored by
Brier score against no-change and base-rate baselines. Skill is
claimed only if the preregistered score beats both baselines over the
preregistered window; otherwise the null result is published.
H3 (checker integrity): 100% of published answer lines carry a claim
ID resolving to source, label, date and snapshot hash; any orphan line
is a protocol deviation, logged publicly.
H4 (storage): monthly delta snapshots restore byte-identically under
SHA-256 gate; restore failure halts publication of that snapshot.

## Methods

- Sources: licence-verified registry only; official API/bulk/RSS
  first; scraping only where robots/terms allow, rate-limited and
  identified; licence gate with archived terms before ingestion.
- Monthly pipeline: watchlist → fetch → licence gate → hash
  change-detection/dedupe (content-addressed chunks, Merkle root) →
  claim labelling → Fresh panel → forecast sealing/scoring →
  SHA-256 snapshot seal → precomputed view.
- Indicators: World Bank WDI series whose source organisation is
  Country official statistics or the World Bank (CC BY 4.0); other
  sources added one by one after terms verification.
- Correlations labelled correlation-not-causation, n and period
  always shown, aggregates excluded from cross-country pairs.
- Forecasts defined before outcome, sealed with hash and timestamp,
  falsifier stated, scored when due, misses published. No probability
  issued until the scoring gate in the analysis plan is met.

## Analysis plan

Coverage denominators per tier (global bodies, national, subnational,
institutional); completeness % only where denominator is known.
Forecast scoring: Brier and log score, calibration plot, baseline
comparison, by horizon and sector. Deviations logged with date and
reason; locked files never edited — corrections are new dated records.

## Monthly schedule (planned; starts only after registration)

- Day 1-3 each month: watchlist fetch from licence-verified sources
  (official API/bulk/RSS first; scraping only where robots/terms
  allow, rate-limited, identified agent).
- Day 4-7: licence gate, hash change-detection/dedupe, claim
  labelling, completeness audit against stated denominators.
- Day 8: Fresh-this-month panel published; previous month fresh
  items roll into the dated timeline (never carried as fresh).
- Day 9: forecasts due for scoring are scored (Brier/log vs
  no-change and base-rate baselines, by horizon and sector); new
  sealed forecasts issued only if the method gate passes, each with
  falsifier and horizon 3/6/12/24/36/48/60 months as applicable;
  harsh decisions create 3- and 6-month fast-effect checks.
- Day 10: monthly snapshot sealed (SHA-256 manifest + Merkle root +
  exact-restore pack); delta from previous month published with it.
- Quarterly: coverage-tier review (which countries move Tier 1 -> 2
  -> 3), registry licence re-verification, deviation log review.
- Annually: calibration report across all scored horizons, including
  misses and null results; protocol amendments only as new dated,
  versioned registrations, never edits to locked files.
- If a month is missed, the gap is published as a gap; no backfilled
  "fresh" items and no forecasts issued retrospectively.

## Ethics and limits

Public records only; no private personal data; no operational military
detail (public-policy level only); no partisan country ranking; secret
or unpublished decisions are unknown. Inclusion in the frame is not a
sovereignty judgement. Author native-speaker language check covers
Gujarati/Hindi/English only; other languages labelled not
native-validated. Single-author project; independent reproduction is
invited via branch/pull request — only the author merges to main.

## Files to attach (when Keyur approves submission)

- This registration text; study/PROTOCOL.md + PROTOCOL.sha256;
  study/RESULTS.md (exploratory, labelled);
  study/run_a_till_2022/PROTOCOL.md + PROTOCOL.sha256 + RESULTS.md;
  study/run_b_till_2026/PROTOCOL.md + PROTOCOL.sha256 + RESULTS.md;
  data snapshot manifest (snapshots/world-2026-12-28/MANIFEST.json);
  README; source registry summary. No DOI is claimed until OSF
  issues one.
