# 🌍 KP26 World Ledger — Global Uncertainty, Decisions and Forecasts

![KP26 World Ledger data-art banner: 249 countries, India special focus, 120,593 snapshot values, 108 source families, tested in CI, 152 bulk files, with dot columns showing country counts by continent](assets/banner.png)

[![Tests](https://github.com/keyur140/kp26-world-ledger/actions/workflows/tests.yml/badge.svg)](https://github.com/keyur140/kp26-world-ledger/actions/workflows/tests.yml)
[![Open the app](https://img.shields.io/badge/app-open_it-0f766e)](https://keyur140.github.io/kp26-world-ledger/)
[![Countries](https://img.shields.io/badge/countries-249_by_name-blue)](docs/COUNTRIES.md)
[![Snapshot](https://img.shields.io/badge/snapshot-296_entities-orange)](docs/WORLD_SNAPSHOT.md)
[![Licence](https://img.shields.io/badge/code-AGPL--3.0--only_or_commercial-purple)](LICENSE)
[![Docs](https://img.shields.io/badge/docs-CC_BY_4.0-teal)](LICENSE-DOCS.md)
[![Status](https://img.shields.io/badge/status-public_v0.1.3-brightgreen)](#limits-and-not-tested)
[![OSF](https://img.shields.io/badge/OSF-10.17605%2FOSF.IO%2FEJZV4-blue)](https://doi.org/10.17605/OSF.IO/EJZV4)
[![Zenodo](https://zenodo.org/badge/DOI/10.5281/zenodo.25774259.svg)](https://doi.org/10.5281/zenodo.25774259)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0008--5261--043X-green)](https://orcid.org/0009-0008-5261-043X)

## [Open the app](https://keyur140.github.io/kp26-world-ledger/)

It opens in any browser, can be installed, and works offline once opened.

**Every country by name. Every decision in the checked record. Every claim
labelled, sourced and checkable. India special focus — never India only.**

📊 **[State of the Art (SOTA) Comparison — Novelty and State, latest
edition 2026-12-30](docs/NOVELTY_AND_STATE.md)** — today's exact state,
referenced comparison vs World Bank WDI, Our World in Data, GDELT,
ACLED, Metaculus and Google News, what is novel (the combination),
what is not, no unverified world-first claim.

| At a glance | Value |
|---|---|
| 🌐 Countries by name | **249** across 7 continents ([full list](docs/COUNTRIES.md)) |
| ⭐ Special focus | **India** (Tier 3 deep) · Pakistan Tier 3 deep pair |
| 🗄️ Whole-world snapshot | **296 entities · 12 series · 120,593 values** (47.77% missing, honest) |
| 🧪 Exploratory Run A (till 2022) | No-change baseline **54/60** vs drift 5, log-drift 1 — honest null |
| 🔭 Exploratory Run B (till 2026) | Indicators 2024 · ledger Dec 2026 · probabilities **0** |
| 🏁 Final live-data run (2026-12-29) | 152 files · 24/24 sectors · 249 countries · probabilities **0** · [results](docs/FINAL_EXPLORATORY_RUN_2026-12-29.md) · [full PDF 20pp, all 249 countries](docs/FINAL_EXPLORATORY_RUN_2026-12-29.pdf) |
| ✅ Tests | **226/226** in Python, plus 64 checks in a real browser · validator VALID · independent verifier `tools/verify_ledger.py` (24/24 sectors non-empty) |
| 📅 Monthly | Runs by itself since 1 Jan 2027: data on days 1–3, seal on day 10. First read 1 Jan 2027: 478,771 World Bank values, 1,178 projects, nothing changed against December. Forecasts only when a method passes the readiness gate; nothing is published without Keyur approval |
| 🗳️ Decision coverage | **195 A + 49 B + 4 C = 248/249** any record inside, tiers separate; **1 UNKNOWN**; deep checked India + Pakistan only |
| 📄 HDSR proposal | Harvard Data Science Review **proposal** submitted 2026-12-30, **HDSR-2026-333** — proposal only, not an accepted paper |
| 🔒 Status | Public, **v0.1.3 latest released** (2026-12-31) · **OSF preregistered** [10.17605/OSF.IO/EJZV4](https://doi.org/10.17605/OSF.IO/EJZV4) ([OSF](https://osf.io/ejzv4/overview)) · **Zenodo, all versions** [10.5281/zenodo.25768572](https://doi.org/10.5281/zenodo.25768572) · PyPI `pip install kp26-world-ledger` |
| 🗂️ All-data waves 1+2 final | **152 files · 224,872,684 bytes** licence-sorted (bulk 128/205,997,055 B, SA 5/18,685,897 B, NC-quarantine 19/189,732 B) · [gap closing](docs/GAP_CLOSING_2026-12-29.md) · **24/24 sectors non-empty** · [sector matrix](docs/SECTOR_COMPLETENESS.md) · [refusals](docs/REFUSALS.md) · [wave 3 + freeze gate](docs/WAVE3_AND_FREEZE_GATE.md) |

## All-data waves 1+2 final + wave 3 (2026-12-29, public, OSF preregistered)

Licence-sorted bulk integration: `data/bulk/` (licence-clear,
128 files / 205,997,055 bytes), `data/bulk_sa/` (V-Dem, UNESCO UIS -
CC BY-SA, separate, 5 / 18,685,897), `data/quarantine_nc/` (UNGA,
UNSC, IPU, OpenSanctions, EuRepoC, Dec-2026 UN aggregates -
non-commercial only, **not for commercial redistribution**,
19 / 189,732). Total **152 bulk files, 224,872,684 bytes, 38 sources,
24/24 sectors non-empty**. Provenance graph: `data/bulk_index.json`
(file -> source, licence, SHA-256, retrieved). Final integration:
religion CIA Factbook CC0, sport Olympic CC BY, disasters
ReliefWeb/HDX CC BY, space GCAT CC-BY, cyber CISA KEV CC0 + EuRepoC
CC BY-NC quarantine; WHO both-sex headline 32 and UNESCO UIS
both-sex 20 replace wave-1 files (SA layer for UIS); ILO missing-4
added (15/15); Dec-2026 aggregates + licence clearance (SDG / World
Bank tier-2 / WHO all CONDITIONAL). Wave 3 integrity layer
(adversarial mutation tests, evidence independence, comparability
refusals, historical replay, claim robustness, no-grand-score
integrity report, forecast tournament, canary/denominator/
heartbeat/licence-recheck/anomaly queue, protocol lock, statistical
known-answers, negative controls, clean-env verifier, RO-Crate):
[docs/WAVE3_AND_FREEZE_GATE.md](docs/WAVE3_AND_FREEZE_GATE.md) -
**freeze gate verdict NOT READY** (Dec-2026 UN/UCDP/Ember gaps and
conditional licences named there; failures not hidden). Expansion
stops here - no wave 4. Refused link-only sources:
[docs/REFUSALS.md](docs/REFUSALS.md). Sector matrix:
[docs/SECTOR_COMPLETENESS.md](docs/SECTOR_COMPLETENESS.md).
Blueprint fixes: [docs/WAVE2_BLUEPRINT.md](docs/WAVE2_BLUEPRINT.md).
Report system: `report/` (index + 7 continents + 249 countries).
PWA: Earth timeline, sector/country/region/world select + compare,
download builder; grounded Ask five checks.
**OSF preregistration submitted 2026-12-29: [10.17605/OSF.IO/EJZV4](https://doi.org/10.17605/OSF.IO/EJZV4). Final live-data exploratory run done 2026-12-29** (protocol sealed `f96e83b5…`, [results](docs/FINAL_EXPLORATORY_RUN_2026-12-29.md), probabilities 0).

## Results (exploratory, never confirmatory)

| Run | Data | Headline result | Honest read |
|---|---|---|---|
| Run A till 2022 | 92,951 values, 43.34% missing | No-change 54/60, drift 5, log-drift 1 | Naive drift does **not** beat no-change — the bar live forecasts must beat |
| Run B till 2026 | 96,946 values, 42.72% missing, indicators 2024 | 45 correlation pairs (2024), null sectors listed; probabilities 0, scored 0 | Correlation never causation; no probability issued |
| Final live till Dec 2026 | 152 files, 224,872,684 B, 38 sources, 24/24 sectors, 249 countries | Gate NOT ISSUED all horizons, sealed 0, probabilities 0, scored 0 | Exploratory, declared in OSF preregistration; honest null, gaps named |
| Decision-coverage till Dec 2026 | UNGA 954,382 + UNSC 41,559 vote rows, WB 22,525 projects, IPU 278 elections, CR-UNSC 2,815 resolutions | **195/249** ≥1 bulk decision-like inside, **54 UNKNOWN**; deep checked India+Pakistan only — [results](docs/DECISION_COVERAGE_2026-12-29.md) · [full PDF 12pp, all 249](docs/DECISION_COVERAGE_2026-12-29.pdf) | Bulk presence is **not** deep checking; UNKNOWN means none inside these sources, never that no decisions happened |
| Decision-coverage expansion (54 unknown) | Factbook gov profiles (CC0) + Wikidata elections 90,790 items (CC0) + ReliefWeb (CC BY) + Natural Earth (public domain) | **195 A + 49 B + 4 C = 248/249** any record inside, tiers separate; **1 UNKNOWN** (US minor outlying islands); deep checked India+Pakistan only — [results](docs/DECISION_COVERAGE_EXPANSION_2026-12-29.md) · [full PDF 12pp, all 249](docs/DECISION_COVERAGE_EXPANSION_2026-12-29.pdf) | 248/249 is any-record coverage, **not** 248 deep records; B is profile/election evidence, C is context only — tiers never collapsed into decisions |


### 🏁 Last results — final live-data exploratory run (2026-12-29)

> 📄 **[Full results PDF — 20 pages, all 249 countries by name](docs/FINAL_EXPLORATORY_RUN_2026-12-29.pdf)**
> · 📝 [Results in Markdown](docs/FINAL_EXPLORATORY_RUN_2026-12-29.md)
> · 🔬 [Sealed study record](study/final_live_till_2026-12/RESULTS.md)
> · 🔒 [OSF preregistration 10.17605/OSF.IO/EJZV4](https://doi.org/10.17605/OSF.IO/EJZV4)

| Last run | Exact result |
|---|---|
| 🌍 Coverage | **249 countries** by name · **24/24 sectors** non-empty · **38 sources** · snapshot join **215** with latest values, **34 unknown** |
| 🗂️ Data inside | **152 files · 224,872,684 bytes** licence-sorted |
| 🔭 Forecast gate | **NOT ISSUED** at 3/6/12/24/36/48/60 months — sealed **0**, probabilities **0**, scored **0** (honest null; no probability until the gate passes) |
| 📏 Baseline bar | No-change **54/60** vs drift 5, log-drift 1 (Run A) — the bar live forecasts must beat |
| ✅ Checks | Tests **210/210** · validator VALID · independent verifier VERIFIED |
| ⚠️ Gaps named | UNGA Oct–Dec 2026 missing · UCDP/Ember Dec absent · WDI zero 2026 · company data unknown — never filled in |

## Benchmarks (measured, honest)

| Benchmark | Measured |
|---|---|
| Validator wall time | median 0.677793 s (5 runs, measured 2026-12-29) |
| Country search, 249 entries | 61.0 µs median (find India, 200 repeats) |
| Snapshot load | median 0.066941 s (2,729,886 B, 5 runs) |
| Chunk dedupe | 42 unique chunks, 0 new on identical re-put, restore hash match |
| Storage | brotli exact files only: country index ×12.111, UI data ×8.767, records ×4.592, world snapshot ×2.618 |
| Forecast baselines (Run A) | no-change best 54/60 — honest null, the bar live forecasts must beat |

Advanced layer: [roadmap](docs/ROADMAP.md) · [security & ethics](docs/SECURITY_AND_ETHICS.md) · [accessibility](docs/ACCESSIBILITY.md) · [data-quality scorecard](docs/DATA_QUALITY_SCORECARD.md) · [India profile example](docs/examples/INDIA_PROFILE.md) (any of 249: `python3 tools/country_profile.py NAME`). Forecast readiness gate: `src/world_ledger/readiness.py` — no probability until every check passes. Every-country forecast report: [docs/FORECAST_REPORT.md](docs/FORECAST_REPORT.md) + `data/forecast_report.json` (all 249 by name, decisions inside, horizons 3/6/12/24/36/48/60m not issued until gate passes, no guessing; `python3 tools/build_forecast_report.py`).

Full method, machine, repeats and limits: [docs/BENCHMARKS.md](docs/BENCHMARKS.md)
· raw data `benchmarks/results.json` · recompute `python3 tools/run_benchmarks.py`.
No competitor was run on matched inputs, so no comparative claim is made.

## Charts (colourful, exact data, generated)

Every chart is generated by `python3 tools/build_assets.py` from this
repo's own data files, with the exact numbers asserted before drawing.
Captions state the honest read; alt text carries the numbers.

![Bar chart of country entries by continent: Africa 58, Asia 52, Europe 51, North America 41, South America 14, Oceania 29, Antarctica 4, totalling 249](assets/continent-countries.png)

*Every country by name: 58+52+51+41+14+29+4 = 249. India special
focus, never India only. Full list: [docs/COUNTRIES.md](docs/COUNTRIES.md).*

![Donut and bars of snapshot coverage: 120,593 values present (52.23%) and 110,287 missing (47.77%) of 230,880 cells](assets/snapshot-coverage.png)

*Whole-world snapshot: 296 entities, 12 series, 1960–2024.
47.77% missing is shown, never imputed.*

![Bar chart of Run A baseline wins: no-change 54 of 60 cells, drift 5, log-drift 1](assets/run-a-baselines.png)

*Run A till 2022, honest null: naive drift does not beat no-change.
That 54/60 is the bar live sealed forecasts must beat.*

![Stacked bars of 108 source families by category, split 37 licence-verified and 71 to-verify](assets/source-registry.png)

*Source registry: ingestion only after licence verification;
to-verify families are link-and-summarise. Master table:
[docs/SOURCES_AND_LICENCES.md](docs/SOURCES_AND_LICENCES.md).*

![Bar chart of measured brotli storage ratios: country index x12.111, UI data x8.767, records x4.592, world snapshot x2.618](assets/benchmark-storage.png)

*Benchmark storage, exact files only, restore SHA-256 match on every
file. Real data hits the entropy wall; no headline-ratio claim.
Method and limits: [docs/BENCHMARKS.md](docs/BENCHMARKS.md).*

![Bar chart of licence-segregated bulk by bucket: bulk 128 files 206.0 MB, bulk_sa 5 files 18.7 MB, quarantine_nc 19 files 0.2 MB, totalling 152 files and 224,872,684 bytes](assets/bulk-buckets.png)

*All-data waves 1+2 final, licence-segregated. NC quarantine is
never commercial; SA stays ShareAlike. 24/24 sectors non-empty;
Dec-2026 and conditional-licence gaps remain - freeze gate verdict
NOT READY in [docs/WAVE3_AND_FREEZE_GATE.md](docs/WAVE3_AND_FREEZE_GATE.md).*

![Bar chart of translated UI entries per language pack: 15 non-English packs, 895 entries each except Urdu 811, Gujarati and Hindi author-native with verification pending, the other 13 machine/unchecked and labelled](assets/language-coverage.png)

*16 languages like Vidya Open: every page, chrome label and
download (PDF/TXT/MD/DOC/CSV/JSON) in the selected language and
script, embedded fonts so no tofu boxes. Validation labels stay
honest: only Gujarati/Hindi/English are author languages.*

## How it works

```mermaid
flowchart LR
    A[Licence-verified sources] --> B[Licence gate]
    B --> C[Labelled ledger<br/>fact / claim / report /<br/>inference / forecast / unknown]
    C --> D[Open checker<br/>simple + standard]
    C --> E[Sealed monthly snapshot<br/>SHA-256 + Merkle]
    E --> F[Sealed forecasts<br/>3m · 6m · 1-5y]
    F --> G[Scored vs baselines<br/>misses stay visible]
```

## Built with the KP26 Method

KP26 World Ledger was built with, and is a working application and
proof-of-use of, the **KP26 Method** by KEYUR SHAILESHKUMAR PATEL,
KP26 Research Lab — repository
[github.com/keyur140/kp26-method](https://github.com/keyur140/kp26-method),
package `kp26kit` 1.2.6 on PyPI
([pypi.org/project/kp26kit](https://pypi.org/project/kp26kit/)).
The Method came first; this project applies its way of working to
global decisions, uncertainty and forecasts: seal before analysis,
known-answer/readiness gates before any claim, scoring against a
no-change baseline, null results published (Run A 54/60 honest null),
every claim labelled, licence-gated ingestion, hash-verified exact
restore. Honest status: the Method's principles are implemented and
tested here; the `kp26kit` package itself is not imported yet
— sealing is a local SHA-256 manifest, and kp26kit integration is the
named next test. Full credit and principle-by-principle mapping:
[docs/KP26_METHOD_CREDIT.md](docs/KP26_METHOD_CREDIT.md).

## Quickstart

```bash
python3 tools/monthly_update.py --validate
PYTHONPATH=src python3 -m world_ledger countries --search India
PYTHONPATH=src python3 -m world_ledger country India
python3 -m unittest discover -s tests
# open index.html in a browser — offline, no server needed
```

*Renamed 2026-12-28 by Keyur's choice (formerly KP26 Global Uncertainty;
folder name and the sealed exploratory protocol keep the historical name
so the seal stays valid).*

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** (1) MSc Artificial Intelligence student, Department of
Computer Science, Brunel University London, UK; (2) Independent researcher.
*Conducted independently; not an official Brunel University London project.*
KP26 Research Lab is the author's personal research name, not a registered
company. AI assistants used: KP26 (Muse assistant) to draft, build and test; Claude
(Anthropic) to check and repair the app on 31 December 2026. Neither is an
author. The author, KEYUR SHAILESHKUMAR PATEL, takes responsibility for decisions. Contact: kp26.research.lab@gmail.com

> **Public repo. Not a live feed.**
> GitHub repo `keyur140/kp26-world-ledger` is public (2026-12-29) and
> latest release v0.1.3 (2026-12-31) archived on Zenodo
> [10.5281/zenodo.25774259](https://doi.org/10.5281/zenodo.25774259);
> v0.1.1 snapshot archived on Zenodo
> [10.5281/zenodo.25772509](https://doi.org/10.5281/zenodo.25772509); v0.1.0 archived on Zenodo
> [10.5281/zenodo.25768573](https://doi.org/10.5281/zenodo.25768573)
> and published on PyPI [`kp26-world-ledger`](https://pypi.org/project/kp26-world-ledger/).
> OSF preregistration is connected ([10.17605/OSF.IO/EJZV4](https://doi.org/10.17605/OSF.IO/EJZV4)).
> Live PWA: https://keyur140.github.io/kp26-world-ledger/
> Hugging Face and LinkedIn are still pending Keyur's separate yes
> for each exact step.

## In easy words

Pick one, two or three countries. See everything in the checked record —
not only the biggest stuff — what each government decided and said, how the countries connect, what is disputed, what is
unknown, and what may happen in 3 months, 6 months and 1–5 years — with every
claim labelled and sourced. Unknown means unknown.

## What this build contains (real vs demo)

Real, sourced, data checked 2026-12-29, status synced 2026-12-31 (v0.1.3):

- **Every country by name**: 249 country/territory entries across seven
  continents (Africa 58, Asia 52, Europe 51, North America 41, South
  America 14, Oceania 29, Antarctica 4), grouped and searchable in UI
  section 18, CLI `world-ledger countries` / `country NAME`, generated
  index `data/country_index.json`, full list `docs/COUNTRIES.md`.
  **India is special focus** (Tier 3, author-checked Gujarati/Hindi/
  English); Pakistan remains Tier 3 deep pair; nobody is demoted or
  hidden. 215 entries join the sealed snapshot with latest values;
  34 are unknown, labelled. Inclusion is not a sovereignty judgement.
- One deep pair, India + Pakistan: origins-to-2026 layered timeline
  (20 labelled records), both governments' sides kept separate, connections,
  13-sector status, decision → effect chains, promise tracker, disagreements
  and unknowns board.
- Latest primary statement checked: Pakistan MOFA, 10 Dec 2026.
- **Everything view / decision ledger**: every loaded record listed (20:
  11 decisions, 5 events, 2 context, 2 gaps), filterable by country,
  continent, sector, signal type, label, kind and year, always showing
  "X of Y". Ranking may sort, never hide; no top-N cut. The completeness
  audit lists sources checked, decisions found/loaded, rejected material
  with reasons, and unchecked sources/gaps. "Everything" means everything
  in the checked public record within stated coverage — not literal global
  completeness; secret/unpublished decisions are unknown. See
  `docs/COMPLETENESS.md`.
- **Fresh this month** panel near the top: December 2026 sourced
  summit/talks/government announcements, newest first, labelled with source,
  checked date and fast-effect flags. One verified item so far (Pakistan
  MOFA, 10 Dec 2026). Coverage is labelled honestly: global structure ready,
  deep fresh coverage India + Pakistan only, other countries Tier 1 unknown /
  not yet checked. Fresh items roll into the timeline next month.
- **Open checker**: every answer/change/effect/fresh line carries a claim ID;
  expanding it shows label, records, sources, date, checked date, reasoning
  chain and snapshot SHA-256. Reading levels: **simple and standard shown
  together by default**, deep available; simplification never strengthens a
  claim (validator-enforced).
- **Language engine (Vidya Open layer)**: glossary with lesson-style checks,
  language-map structure from country/continent data (honestly
  candidate-to-verify until sourced), native-check honesty — author-checked
  Gujarati/Hindi/English only, others labelled not native-validated.
  See `docs/CHECKER_LANGUAGE.md`.
- **All signals mix** taxonomy: 15 signal types (summit/talks, government
  decisions, treaty actions, sanctions/trade, military posture at public
  policy level, budgets, central bank/finance, energy/food prices,
  climate/disasters, health, migration, technology/AI/space,
  elections/appointments, court/legal, infrastructure), each with source
  family, cadence, freshness rule and forecast horizons. See
  `docs/SIGNALS.md`.
- **KP26 lab tech inside (mixed advanced)**: Method/kp26kit, Vidya Open,
  EARLY-ACT, MEWS, Regional, AI AUDIT ACT, Discovery/Replication,
  Charter-Eval, KP26 Shrink evidence packs, PWA, and approval-gated public
  surfaces — each labelled integrated/designed/candidate with evidence and
  next test. See `docs/KP26_TECH.md`. Only the PWA shell is integrated;
  Shrink storage measured; local exact container tested, installed package not yet.
- **Source registry (double-checked seed)**: 108 source families
  (37 licence-verified, 71 to-verify) across UN/global bodies, regional
  bodies, conflict, economy/trade, energy/climate, health/food, migration,
  tech/AI/space, law/treaties, elections, portals and a 16-type per-country
  official pattern. Counting honesty: families are not endpoints —
  249 x 16 = 3,984 core endpoints estimated; a wider labelled scenario
  reaches 46,454 endpoints; 100,000 would need about 401.6 endpoints per
  frame entry and is never claimed as verified sources. Monthly
  living-architecture pipeline and scraping rules (APIs/feeds first,
  robots/terms/rate limits, licence gate) in `docs/SOURCE_REGISTRY.md`;
  every family with category/scope/access/licence status/terms/cadence/gate
  in [`docs/SOURCES_AND_LICENCES.md`](docs/SOURCES_AND_LICENCES.md)
  (generated by `python3 tools/build_sources_doc.py`);
  data in `data/source_registry.json`. Licence-gated bulk ingestion done (152 files, below); no unlicensed scraping.
- **Decision universe**: each and every single decision across the whole
  globe, tier by tier — global bodies, national governments, subnational,
  institutional — each with denominator definition and coverage audit
  fields. Completeness % only where the denominator is known (frame and
  loaded-ledger counts); decision denominators are honestly unknown.
- **Storage & KP26 Shrink (measured)**: exact file sizes, gzip/brotli
  ratios, per-decision-record bytes and labelled projections to 1M
  records in `docs/STORAGE_SHRINK.md` + `data/storage.json`. Text classes
  tested separately: repetitive/templated and synthetic recipe
  regeneration reach extreme ratios only because synthetic; real
  structured records and prose measure single-digit ratios. Local
  kp26shrink.py exact pack/unpack tested with restore hash gate;
  installed PyPI package not tested. Vidya-mechanism content-addressed
  chunk store measured: string chunks deduped by SHA-256 address
  (hash = address + proof, not storage itself), Merkle root per
  snapshot; Vidya engine designed, not run here.
- **Information multiverse + FS-AI (five universes approved by Keyur)**: five
  universes over the same entities (Past/Origins, Reality Now, Fresh
  This Month, Forecast Futures, Counterfactual What-If), universe label
  on every record/claim line, validator refuses mixing
  forecast/counterfactual into reality; FS-AI fast retrieval/index
  layer candidate with measured local timing. See `docs/MULTIVERSE.md`.
- **PWA**: manifest + service worker + local icons; served over http(s) it
  is installable/offline-capable from the checked snapshot. `file://`
  opening still works. Phone install not tested yet.

- **First numeric ingestion + exploratory run (2026-12-28)**: World Bank WDI
  via official API, licence-verified registry source, per-series source
  check (third-party series refused): GDP per capita, GDP growth, trade
  (% of GDP), access to electricity — India/Pakistan/World, 2000–2024,
  300 values, 0 missing, API last updated 2026-12-16, retrieved
  2026-12-28 (`data/indicators.json`, section 16). 9 correlations with
  n=25, labelled correlation, never causation. Exploratory run KP26 way:
  protocol sealed first (`exploratory/PROTOCOL.md`, SHA-256 in
  `exploratory/PROTOCOL.sha256`), results `exploratory/RESULTS.md` +
  `results.json` — **exploratory, not confirmatory**, nulls/failures
  reported (none failed; empty sectors/universes/signals listed).

Format demo only, clearly labelled:

- Forecast horizons 3 months (early warning, wide uncertainty, scored
  monthly), 6 months (decision effect / promise check) and 1–5 years
  (structural), with defined outcomes, reasons and falsifiers.
  **No probability is issued.** The SHA-256 shown proves format only.
- Correlations: first batch computed (see below), labelled
  correlation-not-causation with n/period; shared trends can inflate r.

Known gaps, shown in the app: early-modern and 1816–1945 layers for the deep
pair are not yet populated; most sectors for the pair are partial or unknown;
government-statement reuse terms are unverified, so statements are linked and
summarised, not republished.

## Full build 2026-12-28: code package, whole-world snapshot, study, OSF pack

- **Actual code package** `src/world_ledger/` (CLI `world-ledger`:
  validate, ingest-world-bank, snapshot, seal, chunk, shrink-pack,
  restore, query/index, countries/country, forecast-score, study-check), `pyproject.toml`
  (public; v0.1.0 first released 2026-12-29; every release with its Zenodo DOI is listed under Status below),
  `CITATION.cff` (Zenodo DOI for all versions 10.5281/zenodo.25768572; OSF DOI 10.17605/OSF.IO/EJZV4), `CONTRIBUTING.md`,
  `CHANGELOG.md`, CI workflow (read-only permissions), dual licence
  (below).
- **Whole-world snapshot** `data/world_snapshot.json`: World Bank WDI,
  296 entities (217 economies + 79 aggregates), 12 licence-gated series,
  1960–2024, 120,593 values present of 230,880 cells (47.77% missing,
  never imputed). Third-party series (health, education, technology,
  environment, military, population) refused and listed. Sealed in
  `snapshots/world-2026-12-28/` with SHA-256 manifest, Merkle root and
  exact Shrink-style container; restore hash verified. See
  `docs/WORLD_SNAPSHOT.md` and UI section 17.
- **Whole exploratory study** `study/`: protocol sealed before analysis,
  results exploratory-not-confirmatory, continent coverage, 45 reported
  2024 correlation pairs and 66 mean pairs (n≥30, correlation never
  causation), change distributions, nulls. Recompute:
  `python3 tools/run_study.py`.
- **Reuse audit** `docs/REUSE_AUDIT.md`: EARLY-ACT/MEWS/Regional/Vidya
  routes and methods reused; locked/dated/results files never copied.
- **OSF preregistered**: [10.17605/OSF.IO/EJZV4](https://doi.org/10.17605/OSF.IO/EJZV4) · `osf/REGISTRATION_DRAFT.md` (submitted text)
  (exploratory done vs confirmatory future separated),
  `osf/SUBMISSION_CHECKLIST.md`, `osf/REPO_METADATA.md`.

## Open it

Advanced PWA: **Ask the Ledger** (any country/decision/forecast, answers only from inside data with label/source/unknown), every-country forecast report (section 19, all 249), install prompt + offline status, sticky navigation, simple + standard reading. Offline, no server needed: open `index.html` in a browser. A test-signed APK exists for the author phone check (multi-page redesign 2026-12-29), not a public release; GitHub repo is public; wiki source pages are in `docs/wiki/`; live Wiki (9 pages) and GitHub Pages PWA verified 2026-12-29.
Or serve locally:

```bash
git clone https://github.com/keyur140/kp26-world-ledger
cd kp26-world-ledger
python3 -m http.server 8000
# then open http://localhost:8000
```

## Rebuild, validate, seal, test

```bash
python3 tools/build_countries.py
python3 tools/build_country_index.py  # every country by name + docs/COUNTRIES.md
python3 tools/build_source_registry.py
python3 tools/build_sources_doc.py  # docs/SOURCES_AND_LICENCES.md from registry
python3 tools/build_assets.py  # assets/*.png charts from exact data
python3 tools/build_forecast_report.py  # every-country forecast report
python3 tools/ingest_world_bank.py  # licence-verified WDI batch (official API)
python3 tools/ingest_world_snapshot.py  # whole-world snapshot, sealed
python3 tools/run_study.py  # exploratory study vs sealed protocol
PYTHONPATH=src python3 -m world_ledger --help  # code package CLI
python3 tools/run_exploratory.py  # exploratory audit vs sealed protocol
python3 tools/measure_storage.py  # measured sizes + Shrink text tests
python3 tools/monthly_update.py --validate
python3 tools/monthly_update.py --seal 2026-12
python3 tools/build_app_data.py  # after sealing, so checker shows snapshot hash
python3 tools/evidence_pack.py 2026-12  # Shrink-layer pack manifest (designed)
python3 -m unittest discover -s tests -v
node tools/browser_check.cjs  # the app in a real browser (npm install --no-save playwright-core)
python3 tools/sums.py  # SHA256SUMS last; --check compares
```

The steps that read `data/bulk/`, `data/bulk_sa/` and `data/quarantine_nc/`
need the bulk files. Those 152 files (225 MB) are not in this repository;
`data/bulk_index.json` lists each with its source, licence and SHA-256.
Known faults and limits: [ISSUES.md](ISSUES.md).

The monthly pipeline refuses unlabelled or unsourced records and seals a
SHA-256 snapshot manifest. The data part runs by itself (`.github/workflows/monthly-update.yml`, first read published 1 Jan 2027); nothing is published without Keyur approval.
Design: `docs/MONTHLY_UPDATE.md`, `docs/SIGNALS.md`, `docs/CHECKER_LANGUAGE.md`, `docs/KP26_TECH.md`, `docs/COMPLETENESS.md`, `docs/SOURCE_REGISTRY.md`,
`docs/SOURCES_AND_LICENCES.md`, `docs/STORAGE_SHRINK.md`. Data audit: `docs/DATA_CATALOGUE.md`.
Schema: `docs/SCHEMA.md` and `schema/`. Brief: `PROJECT_BRIEF.md`.

## Limits and not tested

- Not live: checked 2026-12-29; anything after the latest checked primary
  statement is unknown here. The fresh panel is not a global live feed:
  only the deep pair has checked December 2026 fresh items.
- Secondary timelines are labelled `report`; bulk numeric/decision-like
  data are ingested licence-sorted (152 files), but deep checked decision
  records remain India + Pakistan only and primary treaty/legal texts are
  link-and-summarise until licence-verified.
- MEWS data-card/licence audit not done yet (method reuse only).
- kp26kit integration not tested; sealing here is a local SHA-256 manifest.
- Installed PyPI kp26-shrink package not tested; local old kp26shrink.py
  exact container tested (see `docs/STORAGE_SHRINK.md`), phone restore
  time not tested. PWA install on a real phone not tested.
- Released v0.1.3 (2026-12-31): check and repair of the whole app, the monthly update that runs by itself, and the PyPI description, Zenodo DOI [10.5281/zenodo.25843718](https://doi.org/10.5281/zenodo.25843718); v0.1.2 (2026-12-30): consistency sync, Zenodo DOI [10.5281/zenodo.25774259](https://doi.org/10.5281/zenodo.25774259); v0.1.1 (2026-12-29): GitHub/PyPI, Zenodo DOI [10.5281/zenodo.25772509](https://doi.org/10.5281/zenodo.25772509); v0.1.0 Zenodo [10.5281/zenodo.25768573](https://doi.org/10.5281/zenodo.25768573). OSF DOI: 10.17605/OSF.IO/EJZV4.
- Harvard Data Science Review article **proposal** submitted 2026-12-30, manuscript **HDSR-2026-333** — proposal only, not an accepted paper; full manuscript only if invited.

## Your decision next

Name chosen: KP26 World Ledger. Licence decided 2026-12-28 (below).
OSF preregistration done (10.17605/OSF.IO/EJZV4); repo public; v0.1.3 released 2026-12-31 on GitHub/PyPI, Zenodo v0.1.3 DOI [10.5281/zenodo.25843718](https://doi.org/10.5281/zenodo.25843718), on the author's word; v0.1.2 consistency release (v0.1.1 snapshot 2026-12-29); Zenodo v0.1.2 DOI [10.5281/zenodo.25774259](https://doi.org/10.5281/zenodo.25774259) (v0.1.1 DOI [10.5281/zenodo.25772509](https://doi.org/10.5281/zenodo.25772509); v0.1.0 DOI [10.5281/zenodo.25768573](https://doi.org/10.5281/zenodo.25768573)). Monthly data run from 1 Jan 2027; forecasts only when a method passes the readiness gate. HDSR proposal HDSR-2026-333 submitted 2026-12-30 (not a paper). v0.1.2 released 2026-12-30 on exact-version yes; Zenodo v0.1.2 DOI 10.5281/zenodo.25774259 connected 2026-12-30; no new release for this DOI sync.

## Licence (same dual licence as AI AUDIT ACT KP26)

- **Code:** GNU AGPL-3.0-only (full text in `LICENSE`) **or** a separate
  commercial licence from KP26 Research Lab (`COMMERCIAL.md`).
  Every code file carries `SPDX-License-Identifier: AGPL-3.0-only`.
- **Documents:** Creative Commons Attribution 4.0 International
  (CC BY 4.0), see `LICENSE-DOCS.md`.
- **Third-party source data:** each source keeps its own licence/terms
  (`data/source_registry.json`, `docs/DATA_CATALOGUE.md`,
  [`docs/SOURCES_AND_LICENCES.md`](docs/SOURCES_AND_LICENCES.md));
  ingestion is licence-gated. Government statements linked and
  summarised only.

Author and copyright holder: KEYUR SHAILESHKUMAR PATEL, KP26 Research
Lab. See `NOTICE.md` for author, ORCID and citation.

## Documentation

All docs are made in this repository itself. Full index:
[`docs/README.md`](docs/README.md) — design/method, data/sources,
storage/monthly running, root documents, study and OSF pack.
