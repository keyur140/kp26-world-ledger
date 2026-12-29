# Monthly update pipeline (design + local skeleton)

KP26 World Ledger — Global Uncertainty, Decisions and Forecasts.

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).
Status: local design and runnable skeleton only. No cron, no online
automation, no public schedule is switched on. Switching any of that on
needs Keyur's separate yes.

## Monthly cycle, KP26 way

1. **Collect** — download only catalogued sources whose licence was re-checked
   that month. Record URL, download date, vintage and SHA-256 of every raw
   file. Government statement pages: store link, date and page hash; summarise,
   do not republish wholesale where reuse is unverified.
2. **Fresh panel** — this month's summit/talks/government/global-body
   announcements go into `fresh_this_month`, newest first, each dated,
   labelled fact/official_claim/report, sourced, checked, with signal type
   from the 15-type taxonomy (`docs/SIGNALS.md`) and fast-effect flag where
   harsh. Coverage is labelled honestly: unchecked countries are unknown,
   never silently quiet. At month end fresh items expire from the panel and
   remain in the timeline; the new month starts empty (`rollover_fresh`).
3. **Label** — every new record gets claim type, era, entity type, sectors,
   source, checked date, freshness, tier, quality and unknowns. Unlabelled or
   unsourced records are refused, not repaired silently.
4. **Reconcile** — disagreements between governments/sources are kept side by
   side. Revised series keep their vintage; history is never quietly rewritten.
5. **Forecast** — only pre-registered outcomes with falsifiers and baselines.
   Seal before the outcome window. Score due forecasts (3- and 6-month horizons monthly); misses stay visible. Harsh decisions get a fast-effect flag creating 3- and 6-month checks.
6. **Validate and seal** — run the validator, rebuild app data, seal a monthly
   SHA-256 manifest. A red check stops the month; it is never weakened to pass.
7. **Completeness audit** — everything, not only the biggest stuff: update
   `completeness_audit` (sources checked, decisions found/loaded, rejected
   with reasons, unchecked sources/gaps) so counts reconcile. Ranking may
   sort, never hide; no top-N ledger. See `docs/COMPLETENESS.md`.
8. **Report** — what changed, what is stale, what is unknown, what was not
   tested. Keyur approves before anything public changes.

## Runnable skeleton

```bash
python3 tools/build_countries.py      # rebuild all-country frame
python3 tools/monthly_update.py --validate
python3 tools/build_app_data.py       # rebuild offline app data
python3 tools/monthly_update.py --seal 2026-12
python3 -m unittest discover -s tests -v
```

`--seal YYYY-MM` writes `snapshots/YYYY-MM/MANIFEST.json` with SHA-256 of the
canonical data/docs and a manifest hash. It refuses to seal invalid records.

## Not built yet

Automatic downloaders, source-page archiving, indicator ingestion, correlation
computation, forecast issuance/scoring runs, and any scheduling. Each is a
separate approved step.
## Live-run PDF rule (2026-12-29, author instruction)

Every live-run PDF is **code-generated from inside data with full detail** — all 249 countries by name grouped by continent, all sectors, all sources, all checked decisions, forecast horizons and gaps, colourful charts/tables, simple + standard reading. Never a hand-written summary PDF. Generator: `tools/build_final_pdf.py`; verify page count and that extracted text contains all 249 country names before reporting done.

## Six-month auto release (2026-12-29, author instruction)

`.github/workflows/auto-release.yml` runs 1 Jan and 1 Jul: tests gate,
patch bump (`tools/auto_release_bump.py`), new chained seal, SHA256SUMS
renewed last, tests gate again, commit to main, tag, GitHub release
(Zenodo archives it), then dispatches `publish.yml` for PyPI. A scheduled
run skips itself when the latest release is under 150 days old. The new
Zenodo DOI is connected in the repo after archiving; until then the
previous DOI stays labelled with its own version.
