# Roadmap — KP26 World Ledger

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent;
not an official Brunel University London project). Documents CC BY 4.0.
No dates are promises; each stage needs Keyur's exact approval before
anything public, submitted or released.

## Done (public, released)

- Code package + CLI, offline PWA UI, every country by name (249,
  India special), whole-world sealed snapshot (296 entities, 12
  series, 120,593 values), Run A till 2022 + Run B till 2026
  exploratory, benchmarks, sources/licences (108 families),
  data-quality scorecard, country profiles, forecast readiness gate.
- Public GitHub repo, Wiki (9 pages) and PWA live; v0.1.0 and
  v0.1.1 and v0.1.2 released (GitHub/PyPI/Zenodo); Zenodo
  v0.1.2 DOI 10.5281/zenodo.25774259;
  OSF preregistered 10.17605/OSF.IO/EJZV4; monthly schedule from
  1 Jan 2027; decision coverage 248/249 tiered, 1 unknown.
- Harvard Data Science Review article proposal submitted
  2026-12-30, HDSR-2026-333 (proposal only, not an accepted paper;
  full manuscript only if invited).
- v0.1.2 consistency sync released 2026-12-30.
- v0.1.3 released 2026-12-31: check and repair of the whole app, a
  browser test on every change, the monthly data run that starts by
  itself (first run 1 Jan 2027), the PyPI description; Zenodo v0.1.3
  DOI 10.5281/zenodo.25843718.

## Next gates (in order, each ask-first)

1. First January 2027 monthly run under OSF preregistration.
2. First real sealed forecast batch through the readiness gate
   (`src/world_ledger/readiness.py`): baseline stated, unknowns
   listed, no probability until the gate passes.
3. Licence verification sprint: 71 to-verify families, terms read
   and archived, then health/education/technology/environment/
   military/population sectors ingested sector by sector.
4. Deep-tier expansion: Tier 2 decision records for more countries,
   each with both-sides separation and completeness audit; never
   claim equal depth before it exists.
5. Second-source value audit + external reproduction invitation.
6. Profile/website/ORCID/LinkedIn sync, each exact-text approved.

## Standing rules

- Exploratory never relabelled confirmatory; misses/nulls stay
  visible; correlation never causation without its own chain.
- Missing/stale/disputed/secret = unknown. No retrospective
  forecasts. Missed month = published gap.
- Main branch: only Keyur merges; contributors branch + PR.
- No release/tag/PyPI/DOI without exact-version approval.
