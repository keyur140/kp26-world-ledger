# Monthly update

KP26 World Ledger — Global Uncertainty, Decisions and Forecasts.

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).
Status since 31 December 2026: the data part runs by itself every month
(`.github/workflows/monthly-update.yml`). Nothing it makes reaches the public
app before Keyur merges it. The checked decision records are still added by
hand, and no forecast is issued before a method passes the readiness gate.

## What happens in a month

| Day | What | By |
|---|---|---|
| 1 to 3, 05:17 UTC | Read the World Bank, compare with the month before, renew the app data, write the seal `snapshots/YYYY-MM-fetch`, run every test. The first day that succeeds ends the step. | workflow |
| after that | A branch `monthly/YYYY-MM-fetch` and an issue with a link are ready. Merging puts the data into the live app. | Keyur |
| 4 to 9 | New decision records, each with source, label and date. Day 9: due forecasts are scored; new ones only if they pass the readiness gate. | by hand |
| 10, 05:17 UTC | Completeness with numerator and denominator (H1), checker lines (H3), exact restore (H4), report `report/monthly/YYYY-MM.md`, chained seal. Branch and issue as above. | workflow |

The dates are those of the registered schedule (OSF 10.17605/OSF.IO/EJZV4).
GitHub may start a scheduled job later than its minute.

**What is read.** The 12 country-page measures from 1960 to this year, the 480
other World Bank measures of the app for the last ten years, and the World Bank
projects with a board date since 1 January 2025. The World Bank states a
licence for each measure; the run reads it every month and refuses a measure
that is no longer CC BY 4.0. Older revisions of the 480 measures (before the
ten years) are not looked for. The other 37 sources are not read by itself.

**What is kept.** `data/monthly/YYYY-MM/` holds an exact pack of everything
that was read and a summary with the counts of new, revised and withdrawn
values. `app/monthly/additions.json` is what the app shows on top of its
country files. Projects of a region or of a code outside the 249 entries
(Kosovo, "World", "Western and Central Africa") are kept in the pack and
named in the summary; no country page shows them. Sealed files of earlier months are never changed.

**Two seals in a month.** The read changes files that the newest seal names
(the offline worker and the storage pages), so it writes a seal of its own,
`snapshots/YYYY-MM-fetch`. The seal of day 10, `snapshots/YYYY-MM`, follows it
in the chain. `snapshots/LATEST` names the newest one, and
`world-ledger snapshot` checks that one.

**GitHub starts schedules late.** In December 2026 the daily jobs of this
account started about eight hours after their time. The step follows the
schedule that fired, not the day of the start: a read that starts after day 3
reads nothing and says so, and is never taken for the seal.

**Merge the data before day 10.** If the branch of days 1 to 3 is still
unmerged on day 10, the seal stops with an error instead of recording a gap;
merge the data and start the seal by hand.

**When something fails.** A red step writes nothing, and GitHub sends a
message. If the projects cannot be read, the rest of the month stands and the
gap is stated. A month without data is published as a gap and never filled in
later: the tool has no option for another month than the present one.

```bash
python3 tools/monthly_run.py status    # what this month has so far
python3 tools/monthly_run.py verify    # restore every month and compare
```

By hand: Actions, monthly-update, Run workflow, choose fetch or seal. To let
the workflow write to main without a merge, set the repository variable
`MONTHLY_PUBLISH` to `main`; it is not set.

## The full cycle, KP26 way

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

## Checks of the checked records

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

Automatic downloads from the other sources, source-page archiving, a monthly
correlation run, and a forecast method. Each is a separate approved step.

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
