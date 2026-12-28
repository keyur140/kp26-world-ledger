# Completeness: everything, not only the biggest stuff

KP26 World Ledger — Global Uncertainty, Decisions and Forecasts.

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).

Keyur's correction (2026-12-28): it will not be only the biggest stuff. It
will be everything — a view of everything, each and every decision made or
taken. **Ranking may sort, never hide.** There is no top-N cut and no
biggest-only view anywhere in this system.

## What "everything" honestly means

Everything in the checked public record within the stated coverage. It is
not literal global completeness, and the app never claims that:

- Deep decision coverage in this example is India + Pakistan only; the other
  frame entries have no deep decision records checked yet, so their decision
  status is unknown, not quiet.
- Unchecked sources and gaps are listed in the audit, with status and note.
- Secret or unpublished decisions cannot be covered from the public record;
  they are labelled unknown, never invented.
- Rejected material is listed with its reason. Where the number rejected was
  not recorded, the audit says so instead of claiming a count.

## Decision ledger

Every loaded record carries `ledger_kind` (`decision`, `event`, `context`,
`gap`), `countries`, `continent` and `signal_type` (required for decisions).
The Everything view lists **all** loaded records by default — decisions,
events, context and gaps together, so nothing is silently dropped — with
filters by country, continent, sector, signal type, label, kind and year
range, plus sorting. Filters narrow the view only and always report
"showing X of Y loaded records (A of B decisions)".

## Completeness audit (`completeness_audit` in `data/records.json`)

- `principle`, `coverage_statement`, `checked_scope` (deep countries, frame
  size, period, fresh month).
- `sources_checked`: every registered source with its checked date.
- `counts`: records loaded; decisions found and loaded; events, context and
  gaps loaded; fresh items loaded; rejected counted; counts by label and by
  sector.
- `rejected`: description and reason for each rejection; `count` is a number
  only when it was actually recorded, otherwise `null` with a `count_note`.
- `unchecked_sources`: name, status and note for each unchecked source/gap.
- `ranking_rule`: sort and filter only; no top-N hiding.

## Validator rules (`tools/monthly_update.py`)

The monthly validator refuses the snapshot unless: every record has valid
ledger fields; `sources_checked` lists every registered source; all counts
reconcile with the loaded records (kinds, labels, sectors, fresh items);
`decisions_found = decisions_loaded + rejected_counted`; every rejection has
a reason (and a count note when uncounted); unchecked sources are listed;
and the coverage statement keeps the not-literal-global-completeness and
secret/unpublished-unknown labels. Tests assert every decision record
appears in the ledger and that no top-N/biggest-only framing returns.
