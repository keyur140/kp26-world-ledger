# KP26 World Ledger — Global Uncertainty, Decisions and Forecasts (private project brief)

Date: 2026-12-28
Status: idea described by Keyur Shaileshkumar Patel; private planning only.
Nothing has been built, published, registered, or put on GitHub/Hugging Face/OSF.

## Keyur's idea, in plain words

Make a new KP26 research project, using the KP26 Method itself, for global
uncertainty. A person selects one country, two countries, or three countries
and gets a precise, clear view of:

- recent conflicts and tensions;
- decisions each government is taking, and the stated reasons;
- how the countries are connected;
- which direction the situation appears to be moving;
- development, military, policy, trade, technology, energy and other public
  decisions;
- global bodies and groupings such as the G20 and similar forums;
- early-warning numbers, sealed in advance like a forecast, then scored later.

Example: select India and Pakistan and see the recent conflict, both
governments' decisions and statements, the connections between them, what has
changed, and what may happen next — with evidence, not only a summary.

The aim is to cover the whole globe and to do it perfectly.

## Candid assessment

This is a strong KP26 idea only if it is not another news summariser.

News sites and chatbots already summarise events. The KP26 difference must be
checkability:

1. Every claim is separated into fact, official claim, independent report,
   inference, forecast, or unknown.
2. Every fact and number carries its source, date, and freshness.
3. Both/all sides are shown in their own words, separately from independent
   reporting.
4. "Why" is never presented as mind-reading. The system shows the stated
   reason, the evidence for and against possible incentives, and what is
   still unknown.
5. Forecasts are written before the outcome, with a defined outcome and
   horizon, sealed with a hash/timestamp, and scored later against simple
   baselines. Misses and null results stay visible.
6. Missing, stale, disputed, or low-quality data is labelled as such. A blank
   labelled "unknown" is more perfect than a confident invented number.

Without those gates, the project would be a dashboard. With them, it becomes a
public decision-and-forecast ledger that other people can check and rerun.

## Relationship to existing KP26 work

- KP26 Method: preregistration, sealing, known-answer gates, honest scoring.
- EARLY-ACT: country-level forecasting experience across many countries.
- MEWS: early-warning forecasting with real public data and a live record
  still to be proven.

This project must not duplicate those. Its new part is the country-decision
graph: who decided what, when, why they said they did it, how countries are
connected, and whether early-warning forecasts about defined outcomes were
right.

## What "cover all countries perfectly" can honestly mean

Equal deep, live coverage of every country on day one is not possible for one
lab, and claiming it would break the KP26 standard. Perfect coverage means a
complete frame with honest depth labels:

- Tier 1 — every country: profile, region, groupings, key public indicators,
  data freshness, and links to sources.
- Tier 2 — active decision/conflict countries: dated decision timeline,
  official statements from each side, connections, signals, and changes.
- Tier 3 — deep cases: full evidence trail, competing explanations, sealed
  forecasts, and later scoring.

The selector can include all countries from the start. Depth grows case by
case, and the interface must show the tier and last-checked date for each
country so nobody mistakes Tier 1 for deep coverage.

## Proposed product shape

Select 1–3 countries, then show:

1. **Clear answer first** — what is happening, in plain words.
2. **What changed** — newest decisions/events since the last check.
3. **Timeline** — dated public decisions and events, each with source links.
4. **Each side** — official statements kept separate, never merged into one
   voice.
5. **Connections** — borders, treaties, trade, energy, arms, alliances,
   sanctions, votes, and shared groupings, drawn as a graph.
6. **Numbers** — only sourced indicators with date and definition; no fake
   precision.
7. **Why** — stated reason; possible incentives labelled as inference;
   evidence for/against; unknowns.
8. **Direction and forecast** — defined outcomes, probabilities, horizon,
   seal/hash, baseline, and later score.
9. **Trust panel** — source quality, disagreement between sources, stale
   items, missing data, and what would change the answer.

## First private prototype proposed

Private only, nothing online:

- country selector covering all countries at Tier 1 frame level;
- one deep worked example: India + Pakistan;
- evidence-labelled timeline and both-sides view built only from public
  sources checked at build time;
- connections view;
- one example sealed-forecast format, clearly marked as a format demo unless
  Keyur approves a real registered forecast;
- trust/freshness panel;
- tests for source/date/labelling rules;
- show Keyur first. No GitHub, Hugging Face, OSF, release, DOI, paper, or
  LinkedIn step without his separate yes for that exact step.

Before building, audit candidate public data sources for licence, freshness,
coverage, and whether reuse is allowed. Do not assume a source is free to
reuse because it is public to read.

## Open decisions for Keyur

1. Project name.
2. Approve the private prototype above, or change the first deep example.
3. Whether the first public home, later and only after approval, should be
   GitHub, Hugging Face, or both.

## Expanded plan described by Keyur later on 2026-12-28

Keyur expanded the idea: go completely deep, to the deepest/largest level,
covering every feature that can honestly be covered, while keeping the human
view advanced and simplified at the same time. Creative additions and
recommendations from KP26 are welcome.

### Scale of the view

- One central world view: how the whole world is moving.
- Seven-continent view, used as the example of the whole world, with
  continent-to-continent correlations.
- Every country combined into its continent and into the world view.
- One country, two countries, three countries, and multiple-country
  relations/correlations.
- Country-to-country, country-to-continent, continent-to-continent, and
  country-to-global-body relations.

### Depth of the record

- Every public government decision that can be sourced: policy, military,
  development, trade, energy, technology, climate, finance, health,
  education, migration, law, and other sectors.
- Every policy and signed agreement that can be sourced, with what was signed,
  when it starts, who must act, and what numbers or duties it contains.
- Big international treaties and global summits/groupings, including G5/G10/G20
  style bodies and other forums, with the decision taken and its expected
  effect chain.
- Correlations between countries, nations, continents, sectors, and decisions.
  Correlation must be labelled as correlation; a claimed cause needs its own
  evidence chain.

### Prediction layer

- For a normal human: "because this government took this decision and signed
  this policy, this could affect these countries/sectors in this way."
- Horizons: 1, 2, 3, 4, and 5 years ahead.
- For each horizon: how the decision may change things, which sectors may move
  up or down, which numbers are expected to move and to where, and what would
  prove the prediction wrong.
- Predictions are ranges/probabilities with reasons, sealed before the
  outcome and scored later. A five-year prediction is a scenario with
  uncertainty, never a certain fact.

### Use all KP26 tools built so far, where they genuinely fit

- KP26 Method/kp26kit: preregistration, sealing, hashes, known-answer gates,
  honest scoring.
- EARLY-ACT and MEWS: forecasting and early-warning experience, baselines,
  and live-record discipline. Do not duplicate their claims.
- AI AUDIT ACT KP26: duty/evidence audit style — what was promised, what
  evidence shows, what is missing.
- Discovery Horizon / Replication-Oracle style checks: source disagreement,
  reproducibility, and whether another run gets the same answer.
- Vidya Open lesson style: plain-language explanation a normal human and a
  student can follow, in layers from simple to deep.
- KP26 Shrink: only if sealed evidence packs need compact preservation; do
  not force it in where it adds nothing.
- Lab dashboard/profile/website/Hugging Face: public surfaces only after
  Keyur approves each exact step.

### Data to audit before building

Candidate public source families to check for licence, freshness, coverage,
and reuse rights before any use: official government and summit statements;
treaty texts; UN and agency data; World Bank/IMF-style indicators; conflict
and event datasets; trade, energy, climate, health, and military-spending
datasets; election and policy trackers; reputable news for discovery, with
primary sources preferred for the record. Public to read does not always mean
free to reuse or redistribute.

### Creative recommendations from KP26

1. **Decision → effect chain:** click any decision and see who it touches,
   through which connection, in which sector, over 1–5 years.
2. **What changed since you last looked:** a personal change feed for chosen
   countries/continents.
3. **Disagreement map:** where governments, sources, or numbers disagree,
   shown plainly instead of averaged away.
4. **Promise tracker:** signed policy → deadline → evidence of action →
   kept / partly kept / missed / unknown.
5. **Scenario switch:** "if this treaty holds / breaks / is delayed" with the
   numbers and sectors that move in each case.
6. **Explain like a human, prove like KP26:** simple top layer, deep evidence
   layer underneath, every claim one click from its source.
7. **Forecast scoreboard:** every sealed prediction, its score when due, and
   the misses kept visible.
8. **Unknowns board:** all missing data per country/continent, counted, so the
   map of ignorance is as clear as the map of knowledge.

### Time depth: origins to the end

Keyur's plan is to take the whole human record that can be taken, from the
earliest possible point (he named 700 and 1600 as examples) — origins to the
end. KP26 recommendation: yes, take it all, but in labelled layers, because
a modern country, an empire on the same land, and a sparse ancient estimate
are not the same kind of record.

1. **Origins / deep history** — earliest reliable record for each place,
   people, kingdom, or empire, even before 700 where sources exist. Context
   and roots only; sparse, survival-biased, never treated as modern country
   data. Example: the land and peoples of today's India and Pakistan have a
   long record before either modern state existed, so territory/people/empire
   history and state history are separate lines that later connect.
2. **Early-modern layer, roughly 1500/1600–1815** — empires, trade routes,
   treaties, colonisation, wars. Borders and rulers change often; record the
   entity that actually existed at that date.
3. **State-system layer, 1816–present** — structured states, wars, alliances,
   and territorial change become comparable across countries.
4. **Modern institutional layer, 1946–present** — UN era; core layer for
   government decisions, conflicts, treaties, and global bodies.
5. **Dense-data layer, roughly 1960/1979/1989–present** — broad indicators,
   machine-coded events, and geolocated conflict events, depending on source.
6. **Live layer** — recent and current decisions, updated as sources publish,
   with freshness dates.
7. **Future layer** — sealed 1–5 year predictions, scored when due. This is
   the "to the end" part: origins, present, and checked future.

Forecast rule: older layers explain roots and rare long patterns; recent
decades carry the most weight for 1–5 year predictions. Test accuracy by era
so ancient sparse data cannot quietly drive a two-year forecast. Every record
carries era, entity type (people/empire/state/body), source, and a data-quality
label.

## Build decision described by Keyur later on 2026-12-28

- Make the first example within a few days: origins to 2026, then live/latest
  forecasts with monthly updates.
- Finish the whole project deep, covering everything and every sector that
  can honestly be sourced.
- Reuse data already collected in earlier KP26 projects where it fits and its
  licence/provenance allows: Regional Opportunity Finder, MEWS (migration),
  EARLY-ACT (global data), and other KP26 projects. More data keeps being
  added inside over time.
- The system must be capable of updating every month, KP26 way: public data,
  zero-cost computational research where possible, KP26 Method sealing,
  gates, honest labels, and scored forecasts.
- Keyur said: "Let's just do it as KP26 way and use KP26 method to build it."

Interpretation for the first build step: private local prototype and data
audit first, shown to Keyur before any GitHub/Hugging Face/OSF/release step.
Monthly update means a repeatable monthly pipeline design; no public schedule
or online automation is switched on without his separate yes.

### Short horizons added by Keyur

Keyur suggested adding 6-month and possibly 3-month forecast horizons because
some decisions are harsh and effects can arrive quickly, while noting both are
hard to call. KP26 recommendation: include both, with different jobs.

- **3 months:** early-warning horizon. Fast signals only — escalation or
  de-escalation, sanctions/trade shocks, food/energy price moves, migration
  pressure, policy implementation starts. Wide uncertainty, scored monthly.
- **6 months:** decision-effect horizon. Budget/policy/treaty effects begin,
  sector moves become visible, promises can be checked against deadlines.
- **1–5 years:** structural horizon. Direction, sector and number ranges,
  scenario paths.

Short horizons get more frequent scoring and faster learning; they must never
be presented as more certain because they are nearer. Harsh decisions get a
"fast effect" flag that automatically creates 3- and 6-month checks.

### Fresh this month + all signals mix

Keyur added: all mix of signals possible, up to the level possible. If a
government took a decision in a recent summit or recent talks and announced
something this month, it must be shown as fresh information going around the
globe this month. Design: prominent "Fresh this month" panel (newest first,
labelled, sourced, fast-effect flags), full signal taxonomy across sectors,
fresh items roll into the timeline next month, coverage labelled honestly
until global fresh checking is actually done each month.
Implemented 2026-12-28 (private local): Fresh this month panel (Dec 2026,
1 verified item, Pakistan MOFA 10 Dec 2026, honest Tier 1 unknowns elsewhere),
15-type all-signals taxonomy in data/schema/docs/UI, validator refusal rules,
month rollover into timeline, tests. Not live/global fresh coverage yet.

### Open checker + language engine

Keyur added: the answer, changes, and effects must carry their own credibility
through an open checker, from the facts themselves. Not a single line that
cannot prove itself. Pure, precise, and readable/understandable by any human.
Put the open learning language engine (Vidya Open) inside as well: continent/
country data can help build language inside the system itself, in advanced
manners.

Design rules:
- Every answer sentence carries claim IDs; clicking a line opens its source,
  label (fact/claim/report/inference/forecast/unknown), date, checked date,
  reasoning chain, and snapshot hash. Validator refuses answer lines without
  claim IDs.
- Plain-language layer is generated only from labelled records; simplification
  must never strengthen a claim. Reading levels: simple / standard / deep.
- Vidya Open language layer: explain terms, translate interface and summaries,
  teach the concepts (treaty, sanction, correlation) in lessons. Native-check
  honesty: author-checked Gujarati/Hindi/English only; other languages
  labelled not native-validated until checked. Language data from countries/
  continents (official languages, scripts) feeds the language map, labelled
  by source.
Implemented 2026-12-28 (private local): open checker with 16 claim lines,
claim IDs on clear-answer/what-changed/effect/fresh lines, expandable
source/label/date/reasoning/snapshot-hash view, simple/standard/deep reading
levels with no-strengthening validator rules, Vidya glossary + language-map
panel with native-check honesty. Translation itself not built/tested.

### Defaults + all KP26 lab tech, mixed advanced

Keyur decided: simple AND standard reading levels both shown by default.
Use all KP26 Research Lab tech inside where it genuinely fits — Shrink, other
engines, infrastructure, even PWA itself — everything in a mixed advanced way.
Integration honesty: each lab technology labelled integrated / designed /
candidate, never claimed integrated before it is tested.
Implemented 2026-12-28 (private local): simple+standard both by default
(deep selectable, validator-enforced), PWA manifest/service worker/local
icons (file:// still works, phone install not tested), KP26 tech map
docs/KP26_TECH.md + UI panel (11 entries: PWA integrated; Method, Vidya,
Audit, Discovery/Replication, Shrink designed; EARLY-ACT, MEWS, Regional,
Charter-Eval, public surfaces candidate), Shrink-layer evidence-pack
manifest tool (designed, package not tested). Validator VALID, 26/26 tests.

### Completeness correction: everything, not only biggest

Keyur corrected: it will not be only the biggest stuff. It will be everything
— a view of everything, each and every decision made or taken. Ranking may
sort, never hide. Completeness is audited: sources checked, decisions found,
decisions loaded, gaps and unchecked sources shown with counts. "Everything"
means everything in the checked public record within stated coverage; secret/
unpublished decisions remain labelled unknown, never invented.
Implemented 2026-12-28 (private local): Everything view / decision ledger
listing every loaded record (11 decisions, 5 events, 2 context, 2 gaps) with
country/continent/sector/signal/label/kind/year filters, shown-of-total
counts, completeness audit (sources checked, decisions found/loaded,
rejected with reason, unchecked sources/gaps), validator reconciliation and
no-top-N tests. Coverage honestly stated; no literal global completeness.

### Synthetic living architecture + source registry

Keyur added: go deeper taking data — public/research data, scraped or taken
under official licences (MIT/CC/public terms as each source allows), maximum
sources. Monthly checks: every new decision around the globe that month comes
in and makes any person accessing the tech aware straight away — decision,
sector, effect, forecast vs reality. In tech-engineering words: a synthetic
mind / KP26 synthetic engineering, synthesis inside itself, almost living
architecture, always updated, clear view within a second. He asked for all
data sources to be double-checked, expecting the list could reach 10,000 to
100,000+ official sources. Counting honesty: distinguish source organisations,
datasets, and endpoints/feeds/pages; never inflate one into another.
Implemented 2026-12-28 (private local): source registry seed of 108 source
families (37 licence-verified, 71 to-verify) in data/source_registry.json +
docs/SOURCE_REGISTRY.md, counting model (249x16=3,984 core endpoints
estimated; labelled scenario 46,454; 100k needs ~401.6 endpoints/entry,
never claimed verified), monthly living-architecture pipeline + scraping
rules, UI registry panel, validator/tests. No ingestion/scraping run yet.

### Every single decision + Shrink storage

Keyur clarified: not a specific way or generalised category — each and every
single decision made across the whole globe/earth is what we try to cover.
Store the data with KP26 Shrink, shrinking toward KB/MB scale, using all KP26
research prototypes and infrastructure techs to maximise it. Honesty rules:
decision universe defined in tiers (global bodies, national, subnational,
institutional) with denominator/coverage audit; Shrink sizes measured, never
promised — structured records compress well, real/noisy evidence hits the
entropy wall, exact restore hash-gated.

### Information multiverse + FS-AI speed

Keyur added: consider all infrastructure like FS-AI for speed and precision;
make a complete multiverse of information — five different multiverses inside
one big multiverse — storing data in a tech way, fast retrieval, go deep and
come back, store really deep; forecasts use the data references with all KP26
methods/engines in the deep. Working interpretation to confirm with him:
five universes over the same entities — Past/Origins, Reality Now, Fresh This
Month, Forecast Futures (scenarios), Counterfactual What-If — never mixed,
each line labelled by universe. FS-AI role: fast precise retrieval/indexing
layer, status designed/candidate until actually integrated and measured.

Keyur approved the five-universe description and said we can go more, as long
as it becomes more rigorous and empirical. End answer is for each and every
human being on earth, and it is reality. Expansion rule: sub-universes only
where they add empirical separation (disagreement, unknowns, promises vs
evidence, scored outcomes), never decoration.
Implemented 2026-12-28 (private local): measured storage in
docs/STORAGE_SHRINK.md + data/storage.json (tools/measure_storage.py),
decision-universe tiers with unknown denominators, text-class Shrink tests
(synthetic recipe x20,520 measured; real structured x4.961, prose x2.867;
never 10,000x for real records), local kp26shrink.py exact container with
restore hash gate, Vidya-mechanism content-addressed chunk dedupe measured
(52.34% string-chunk saving, Merkle roots; Vidya designed, not run),
FS-AI candidate retrieval timing measured on local index, five approved
universes + four empirical sub-universe views (Disagreement, Unknowns,
Promises vs Evidence, Scored Outcomes count 0), universe labels on
records/claim lines, validator refuses mixing. 40/40 tests, resealed.

### Build phase + exploratory run (2026-12-28)

Keyur approved building the whole project here plus one exploratory run.
Done private/local: exploratory protocol written and SHA-256 sealed before
running (`exploratory/PROTOCOL.md`), run completed with nulls/failures
reported (`exploratory/RESULTS.md`), labelled exploratory not
confirmatory. First ingestion batch from licence-verified World Bank WDI
only (per-series source check, third-party series refused): 4 series x
India/Pakistan/World 2000-2024, 300 values, correlations labelled
correlation-not-causation. UI section 16, validator/tests extended,
snapshot resealed. Nothing public; each public step still needs his
exact yes.

### Name decision + PDF standard

Keyur chose **KP26 World Ledger** (2026-12-28) from top-5 suggestions, subtitle
Global Uncertainty, Decisions and Forecasts. PDF standard he set: all graphs,
colourful graphs/tables/charts/illustrations, max perfection, max advanced,
detailed, high-tech, the way he does it.

Rename applied locally 2026-12-28: UI, README, manifest, docs titles,
schemas, tools and records project field now say KP26 World Ledger with
the subtitle above. Folder name unchanged; exploratory/PROTOCOL.md and
RESULTS.md untouched so the protocol seal stays valid.
