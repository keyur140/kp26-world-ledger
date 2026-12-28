# Schema: entities, decisions, claims, connections, indicators, forecasts

KP26 World Ledger — Global Uncertainty, Decisions and Forecasts.

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).
Machine-readable schemas: `schema/record.schema.json`,
`schema/forecast.schema.json`, `schema/fresh_signal.schema.json`,
`schema/claim_line.schema.json`. Validator: `tools/monthly_update.py`.

## Era layers

| Era id | Span | What belongs there |
|---|---|---|
| `origins` | earliest record to c.1500 | Peoples, places, kingdoms, empires, civilisations. Sparse, survival-biased. Never modern country data. |
| `early_modern` | c.1500/1600-1815 | Empires, trade routes, treaties, colonisation. Record the entity that existed then. |
| `state_system` | 1816-1945 | Comparable states, wars, alliances, territorial change. |
| `modern_core` | 1946-present | UN era: government decisions, conflicts, treaties, global bodies. |
| `dense_live` | c.1960-present | Broad indicators, coded events, recent decisions with freshness dates. |
| `future` | 3 months to 5 years ahead | Sealed forecasts only, scored when due. |

Territory/people/empire history and state history are separate lines that
connect; a modern state is never projected backwards.

## Claim types (every record carries exactly one)

`fact` (sourced, uncontested in checked sources) · `official_claim` (a
government/body says so) · `report` (secondary reporting) · `inference`
(KP26 reasoning from labelled inputs) · `forecast` (sealed, defined outcome)
· `unknown` (gap shown on purpose).

## Record (decision / event / claim)

Required: `id`, `date_label`, `year_start`, `era`, `entity_type`
(people_place, civilisation, empire, state, treaty, global_body, unknown),
`actors`, `sectors` (from the 13-sector list), `claim_type`, `title`,
`summary`, `source_id` (must exist in the source registry), `checked_date`,
`freshness`, `coverage_tier` (1 frame, 2 active, 3 deep), `quality`,
`unknowns`. Optional: `source_date`, `stated_reason`, `evidence_for`,
`evidence_against`, `disagreement`.

"Why" rule: `stated_reason` is what the actor said. Incentives are
`inference` with evidence for and against. No mind-reading.

## Entity

Country frame: `code_alpha2`, `name`, `continent_primary` (navigation frame;
transcontinental states need a multi-continent note in deep records),
`coverage_tier`, `entity_type`, `claim_type`, `source_id`, `checked_date`,
`freshness`, `unknowns`. Inclusion in the frame is not a sovereignty judgement.

## Connection

`type` (border, rivers, trade, energy, arms, alliance, sanctions, votes,
grouping, migration, culture), `label`, `claim_type`, `source_id`, plus
`strength` and `years` only when a sourced series exists. No strength number
without a series.

## Indicator (not loaded in v1)

`series_id`, `definition`, `unit`, `source_id`, `licence`, `years`,
`missingness`, `vintage_date`. A number without definition, date and licence
is refused by the monthly pipeline design.

## Forecast

`outcome` (binary or range, resolvable from named primary sources),
`months` (3, 6, 12, 24, 36, 48, 60), `role` (3m early-warning fast signals, wide uncertainty, scored monthly; 6m decision-effect/promise-check; 12-60m structural), `fast_effect_flag` (harsh decisions automatically create 3- and 6-month checks), `probability` or range, `reasons_for`,
`reasons_against`, `falsifier`, `baseline` (no-change and historical base
rate), `issued_date`, `seal_sha256`, `score` (filled only when due).
Scoring: Brier and log score for binary; interval score for ranges.
A demo format must carry `probability: null` and a NOT A FORECAST label;
the validator refuses probabilities in demo records.

## Correlation

Computed only from loaded indicator series, always with n, years,
missingness and era split. Correlation and causal claim are separate fields;
a cause needs its own evidence chain.

## Fresh signal item + taxonomy

`signal_taxonomy`: exactly 15 types (summit/talks announcements, government
decisions, treaty actions, sanctions/trade, military posture at public policy
level, budgets, central bank/finance, energy/food prices, climate/disasters,
health, migration, technology/AI/space, elections/appointments, court/legal,
infrastructure). Each carries `source_family`, `update_cadence`,
`freshness_rule`, `forecast_horizons_months` (subset of 3,6,12,24,36,48,60)
and `sectors`. Full table: `docs/SIGNALS.md`.

`fresh_this_month`: `month` (YYYY-MM), `checked_date`, `coverage_status`,
`coverage_label` (honest coverage, required), `rollover_rule`, `items`
(newest first). Each item: `id`, `record_id` (timeline link), `date` inside
the fresh month, `actor`, `countries`, `title`, `summary`, `claim_type`
(fact/official_claim/report only), `signal_type`, `sectors`, `source_id`,
`checked_date`, `fast_effect` (bool), `unknowns`. Validator refuses missing
date/source/label, out-of-month items and unknown signal types. Rollover:
fresh expires into the timeline; new month starts empty.

## Claim line (open checker) + language engine

See `docs/CHECKER_LANGUAGE.md`. Claim lines carry id, text, claim_type,
record_ids, source_ids, date, checked_date, reasoning_chain and
reading_levels (simple/standard/deep). Answer surfaces without valid claim
IDs are refused. Language engine: glossary, language map, native-check
honesty (Gujarati/Hindi/English author-checked only).

## Decision ledger + completeness audit

Every record also carries `ledger_kind` (`decision` / `event` / `context` /
`gap`), `countries`, `continent` and `signal_type` (from the 15-type
taxonomy; required for decisions, `null` for pre-state context/gaps).
`completeness_audit` carries the everything-not-only-biggest principle,
coverage statement (never literal global completeness; secret/unpublished =
unknown), checked scope, `sources_checked`, reconciling `counts`
(records/decisions found and loaded/events/context/gaps/fresh/rejected, by
label and by sector), `rejected` with reasons, `unchecked_sources`, and the
ranking rule: sort/filter only, no top-N hiding. See
`docs/COMPLETENESS.md`. The validator refuses unreconciled counts.
