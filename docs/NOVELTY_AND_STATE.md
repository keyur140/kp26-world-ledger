# State of the Art (SOTA) Comparison — Novelty and State of KP26 World Ledger

**Latest edition: 2026-12-30** · Author: KEYUR SHAILESHKUMAR PATEL ·
ORCID https://orcid.org/0009-0008-5261-043X · KP26 Research Lab
(independent; not an official Brunel University London project).
Documents CC BY 4.0; code AGPL-3.0-only or commercial (dual licence,
whole project). Status: public; latest released version **v0.1.2**
(2026-12-30, consistency sync, authoritative current release;
Zenodo DOI stays labelled v0.1.1, 10.5281/zenodo.25772509,
until the v0.1.2 archive DOI is connected); OSF preregistered
10.17605/OSF.IO/EJZV4. Harvard Data Science Review article **proposal**
submitted 2026-12-30, manuscript HDSR-2026-333 (proposal only,
not an accepted paper).

> **Honest scope of this comparison.** This is a comparison against
> well-known reference systems, from their official pages accessed
> 2026-12-29 (References). It is **not** an exhaustive systematic
> search of all systems in the world, so this document makes **no
> unverified "world-first" claim**. Where it says "novel", it means:
> this combination was not found in the compared reference systems'
> own official descriptions. A reader who knows a closer system is
> invited to open an issue with its official reference.

## 1. Today's state — exact numbers (2026-12-30)

All numbers below are from this repository's own files and checks,
re-run for this edition. Nothing is rounded up.

| Item | Exact state |
|---|---|
| Countries by name | **249** across 7 continents: Africa 58, Asia 52, Europe 51, North America 41, South America 14, Oceania 29, Antarctica 4 (`docs/COUNTRIES.md`) |
| Special focus | **India** (Tier 3 deep, author-checked Gujarati/Hindi/English); Pakistan Tier 3 deep pair; every other entry Tier 1 named/indexed |
| Whole-world snapshot | **296 entities** (217 economies + 79 aggregates) · **12 licence-gated series** · 1960–2024 · **120,593 values / 230,880 cells · 47.77% missing, never imputed** |
| Latest-value join | **215** of 249 entries joined with latest snapshot values; **34 unknown**, labelled unknown, never zero |
| Decision records inside | **20** labelled records (India + Pakistan deep example), 11 registered sources, 1 fresh item (Dec 2026), 3 promise entries, 16 published checker lines |
| Source registry | **108 source families: 37 licence-verified, 71 to-verify** (to-verify = link-and-summarise until terms read/archived) |
| Exploratory Run A (till 2022) | 92,951 values, 43.34% missing; 60/60 series-horizon cells; **no-change baseline best 54, drift 5, log-drift 1 — honest null** |
| Exploratory Run B (till 2026) | Indicators through 2024: 96,946 values, 42.72% missing; ledger through Dec 2026; **probabilities issued 0, scored outcomes 0** |
| Forecast report | All **249 by name** (`docs/FORECAST_REPORT.md`): tier, decisions inside, latest values or unknown, horizons 3/6/12/24/36/48/60 months all **not issued** until readiness gate passes, no-change baseline stated |
| Code | Package `src/world_ledger/`, CLI `world-ledger` (validate, ingest-world-bank, snapshot, seal, chunk, shrink-pack, restore, query/index, countries, country, forecast-score, study-check); fresh-copy install verified |
| Decision coverage | **195 A** bulk decision-like + **49 B** government-profile/election evidence + **4 C** context-only = **248/249** any record inside, tiers never collapsed; **1 UNKNOWN** (US minor outlying islands); deep checked India + Pakistan only |
| Monthly / forecast gate | Monthly snapshot + fresh signals + scoring from 1 Jan 2027, approval-gated publication; gate **NOT ISSUED** at 3/6/12/24/36/48/60 months in final exploratory run — sealed **0**, probabilities **0**, scored **0** |
| Languages | **16 UI language packs** (English + 15; 895 entries ×14, Urdu 811); Gujarati/Hindi author languages, verification pending; other 13 machine/unchecked and labelled |
| Tests / validator | **210/210 tests OK**; bulk **152 files / 224,872,684 bytes, 38 sources, 24/24 sectors**; validator **VALID**; independent verifier `tools/verify_ledger.py` VERIFIED |
| PWA | Live at https://keyur140.github.io/kp26-world-ledger/ ; manifest + service worker + 192/512 icons, Ask the Ledger, forecast-249, install/offline handling |
| Benchmarks (measured 2026-12-29) | Validator median 0.677793 s (5 runs); country search (find India) 61.0 µs median; snapshot load median 0.066941 s; chunk dedupe 0 new on identical re-put, restore hash match; brotli ×2.618–×12.111 exact files (`docs/BENCHMARKS.md`) |
| Licence | **Dual licence, whole project:** code AGPL-3.0-only or commercial; documents CC BY 4.0; third-party data keep their own terms |
| Method credit | Built with the **KP26 Method** (kp26-method repo, kp26kit 1.2.6) as working application / proof-of-use; kp26kit code **not imported yet**, stated honestly (`docs/KP26_METHOD_CREDIT.md`) |
| Public state | Public repository; v0.1.2 GitHub/PyPI release (2026-12-30), Zenodo v0.1.1 DOI 10.5281/zenodo.25772509 until v0.1.2 archive DOI connected (v0.1.0: 10.5281/zenodo.25768573); OSF preregistration 10.17605/OSF.IO/EJZV4; Wiki (9 pages) and PWA live; HDSR proposal HDSR-2026-333 submitted (not a paper); probabilities issued 0, scored 0 |

## 2. SOTA comparison — reference systems (official descriptions)

Each row states what the reference system says it is, on its official
page accessed 2026-12-29, then the factual difference from KP26 World
Ledger. Differences are about **combination and discipline**, not
scale: every reference system below is far larger in its own domain.

| Reference system | What it is (official description) | What KP26 World Ledger does differently |
|---|---|---|
| **World Bank WDI** [1][2] | The World Bank's premier compilation of cross-country development statistics: around 1,600 time-series indicators for almost 220 economies, many series back more than 50 years, via Open Data/DataBank/API. | World Ledger **uses** WDI as a licence-gated source (12 series so far, third-party series refused until terms verified) and adds what WDI does not claim: government decision records with both sides separate, claim labelling (fact/claim/inference/forecast/unknown), sealed monthly snapshots, and gated, scored forecasts. WDI is the data foundation, not a competitor. |
| **Our World in Data** [3] | Free non-profit publication (Oxford researchers + Global Change Data Lab): data on 120+ topics, 14,000+ interactive charts, narrative articles and data insights, charts free to reuse. | OWID explains topics with charts; World Ledger is a **ledger**: every country by name in one frame, each decision/claim expandable to source + date + snapshot hash in an open checker, unknowns and missingness as first-class rows, and forecasts sealed before outcome. OWID does not issue sealed, scored forecasts or per-decision both-sides records. |
| **GDELT Project** [4] | Monitors broadcast, print and web news from nearly every country in 100+ languages, identifying people, locations, organisations, themes and events in near-realtime; archives back to 1979, updating every 15 minutes; free open platform. | GDELT is automated news mining at massive scale; World Ledger is the opposite discipline: **checked** records only, licence gate before ingestion, each government's stated reason kept separate from inference, completeness denominator stated, and "unknown" instead of a machine-coded guess. GDELT-scale mining is a candidate future source family, not today's claim. |
| **ACLED** [5][6] | Human-coded political violence and protest event data (who/what/where/when, precision scores, fatalities), collected weekly by researchers from secondary sources with multi-stage review; collects for 240+ countries/territories in near real time; CAST forecasts monthly political-violence event counts six months ahead. | ACLED is the SOTA for conflict events and already forecasts violence counts. World Ledger covers **all sectors** (economy, trade, energy, development today; more only after licence verification) and all decision types, not only violence/protest; its forecasts are preregistered, sealed, readiness-gated (no probability until the gate passes) and scored against no-change/base-rate baselines with nulls published. Depth today is honestly India + Pakistan only — ACLED depth is far greater in its domain. |
| **Metaculus** [7] | Forecasting platform where forecasters submit probabilities on questions; scores are proper scoring rules (log-score-based Baseline and Peer scores), rewarding sincere beliefs, accuracy and foresight. | Metaculus scores **people's** probabilities on chosen questions. World Ledger issues **system** forecasts only when its readiness gate passes (evidence, baseline, falsifier, seal, licence-verified inputs), at fixed 3–60-month horizons for every country in the report — including honest "not issued" rows. Zero probabilities issued so far is a feature of the gate, not a missing feature. |
| **Google News** [8][9] | Automated news organisation: algorithms organise millions of stories in dozens of languages by relevance, location, prominence, authoritativeness, freshness and interests; personalised, constantly updating. | Google News ranks what to read; World Ledger records what was **decided**, by whom, with stated reasons, connections, promises vs evidence, and what is unknown — ranking may sort, never hide, and every country stays in the denominator. No personalisation: the same ledger for every human. |

## 3. What is novel — the combination

No single ingredient below is new. The novelty claim of this project
is the **combination in one checkable system**, which was not found
in the compared systems' official descriptions:

1. **Every country by name in one frame (249)**, grouped by continent,
   with coverage tiers and last-checked honesty — deep where checked
   (India special, Pakistan pair), named-and-unknown where not, never
   silently absent.
2. **Decision ledger, not news feed:** government decisions with each
   side's stated reason kept separate, independent reporting separate,
   inference labelled, disagreements and unknowns as first-class rows.
3. **Claim-level labelling + open checker:** fact / official claim /
   independent report / inference / forecast / unknown, each published
   line expandable to source, date and snapshot SHA-256.
4. **Licence-gated ingestion:** 108 source families registered, only
   37 licence-verified may be ingested; third-party series refused
   and listed until their own terms are verified.
5. **Sealed monthly snapshots:** SHA-256 manifest + Merkle root,
   exact-restore packs, missingness shown (47.77%), never imputed.
6. **Forecast discipline:** preregistered hypotheses, readiness gate
   refusing unearned probabilities, no-change baseline bar set by an
   honest null (54/60), scoring only at N≥30 resolved, nulls
   published, misses kept visible.
7. **Five universes never mixed** (Past/Origins, Reality Now, Fresh
   This Month, Forecast Futures, Counterfactual What-If) over the
   same entities, with simple + standard reading levels for any human.
8. **Proof-of-use of the KP26 Method:** seal-before-analysis, gates,
   baselines, null reporting and hash-verified restore applied to a
   whole-world problem, with integration status stated honestly.

## 4. What is NOT novel — stated plainly

- Indicator databases, country statistics and charts (WDI, OWID do
  this at far greater scale and maturity).
- Automated global news/event mining (GDELT, Google News).
- Human-coded conflict event data and violence forecasting (ACLED,
  including CAST).
- Probability forecasting with proper scoring rules (Metaculus and
  the wider forecasting literature).
- Hashing, sealing, preregistration and null-result reporting as
  individual techniques.
- The data itself: World Bank values are the World Bank's; government
  statements belong to their issuers. This project's contribution is
  the ledger discipline around them.

## 5. Rating and path (author's own candid assessment)

**8/10 as a public v0.1.2 build (2026-12-30).** Real code, real data,
sealed exploratory runs, honest null, every-country forecast report,
advanced PWA, CI green. Not higher yet because: deep decision
coverage is India + Pakistan only; no live forecast has been scored;
no external reproduction yet; phone/PWA install untested by the
author; 71 source licences still to verify.

Path to 9+: first January 2027 monthly run under the OSF
preregistration; first sealed forecast only when the readiness gate
passes; deepen five countries (India, Pakistan, USA, China, UK);
licence verification in batches; external reproduction.

## References (official pages, accessed 2026-12-29)

1. World Bank, *World Development Indicators: The Story* —
   http://datatopics.worldbank.org/world-development-indicators/stories/world-development-indicators-the-story.html
2. World Bank, *User Guide to WDI Resources* —
   http://datatopics.worldbank.org/world-development-indicators/user-guide.html
3. Our World in Data, *About us* — https://ourworldindata.org/about
4. The GDELT Project — https://gdeltproject.org/
5. ACLED, *Methodology Overview* —
   https://acleddata.com/acleddatanew/wp-content/uploads/dlm_uploads/2019/04/Methodology-Overview_FINAL.pdf
6. ACLED, *About the Conflict Index* —
   https://acleddata.com/general-guide/about-conflict-index
7. Metaculus, *Scores FAQ* — https://www.metaculus.com/help/scores-faq/
8. Google, *Understanding How News Works on Google* —
   https://www.google.com/search/howsearchworks/how-news-works
9. Google, *5 facts about how Google News works* —
   https://blog.google/products-and-platforms/products/news/how-google-news-works/

Project-internal sources for Section 1: `README.md`,
`docs/COUNTRIES.md`, `docs/WORLD_SNAPSHOT.md`,
`docs/FORECAST_REPORT.md`, `docs/SOURCES_AND_LICENCES.md`,
`docs/BENCHMARKS.md`, `docs/KP26_METHOD_CREDIT.md`,
`study/run_a_till_2022/RESULTS.md`, `study/run_b_till_2026/RESULTS.md`,
`docs/FINAL_EXPLORATORY_RUN_2026-12-29.md`,
`docs/DECISION_COVERAGE_2026-12-29.md`,
`docs/DECISION_COVERAGE_EXPANSION_2026-12-29.md`.
