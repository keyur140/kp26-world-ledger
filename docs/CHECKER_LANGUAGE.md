# Open checker + language engine (Vidya Open layer)

KP26 World Ledger — Global Uncertainty, Decisions and Forecasts.

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).
Keyur's instruction (2026-12-28): the answer, changes and effects must carry
their own credibility through an open checker, from the facts themselves.
Not a single line that cannot prove itself. Pure, precise, readable by any
human, with the Vidya Open language engine inside.

## Open checker rules

- Every answer, change, effect and fresh line carries a claim ID
  (`claim_...`). The validator refuses answer surfaces without valid claim
  IDs: clear answer, what-changed lines, effect-chain steps, fresh items.
- Expanding a claim line shows: label (fact / official claim / report /
  inference / forecast / unknown), evidence record IDs, source links, date,
  checked date, reasoning chain, and the monthly snapshot SHA-256.
- A claim line keeps the weakest label of its records. Inference stays
  inference at every reading level.
- Schema: `schema/claim_line.schema.json`. Data: `open_checker.claim_lines`
  in `data/records.json`.

## Reading levels: simple / standard / deep

- **Default: simple AND standard shown together** (Keyur's decision,
  2026-12-28), so a normal human and a technical reader both see the full
  line without choosing first. Simple-only, standard-only and deep remain
  selectable. Validator enforces `default_reading_levels`.

- Plain language is generated only from labelled records.
- Simplification must never strengthen a claim. Validator checks: non-fact
  simple lines keep attribution or hedging (says / reported / may / unknown),
  and numbers in the simple level must already appear in the standard level.
- Deep level adds evidence records and the reasoning chain.

## Vidya Open language layer

- Explain terms: glossary with simple meaning, standard meaning, and a
  lesson-style check (treaty, sanction, ceasefire, abeyance, correlation,
  forecast, official claim in this example).
- Teach concepts in lessons, Vidya style: what to check before believing.
- Language map from country/continent data: official languages and scripts
  per country, labelled by source, as sourced records are loaded. In this
  example the map is honestly `candidate_to_verify` / `not_yet_loaded`:
  no official-language facts are asserted without a registered source.
- Native-check honesty: author-checked Gujarati / Hindi / English only.
  Every other language version must be labelled **not native-validated**
  until checked. The validator enforces this wording.
- Translation of interface/summaries is design only in this example; no
  translated text is published here, so nothing is claimed as validated.

## Not tested yet

Real browser/phone rendering of the checker panel, screen-reader behaviour of
expandable lines, any actual translation quality, and language-map data
loading. Keyur's phone check still owed before any public step.
