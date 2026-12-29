# KP26 World Ledger — Decision-Coverage Run, Origins to Dec 2026 (Protocol)
Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent) · ORCID 0009-0008-5261-043X
Date: 2026-12-29 · EXPLORATORY, sealed before analysis · Assistant: KP26 (Muse), only assistant, not author
OSF preregistration 10.17605/OSF.IO/EJZV4 · Zenodo v0.1.0 10.5281/zenodo.25768573
Purpose (Keyur): before live monthly from 1 Jan 2027, log what decision history is
actually inside for every one of 249 frame entries, origins to Dec 2026, so history
need not be re-dug monthly. No invented decisions.
## Fixed inputs (already inside, no new fetch)
data/country_index.json (249 frame), data/records.json (deep checked records),
data/quarantine_nc/unga/unga_votes_by_country_year.csv.gz (UNGA vote rows, NC),
data/quarantine_nc/unsc/unsc_votes_by_country_year.csv.gz (UNSC vote rows, NC),
data/bulk/unsc_psdh/unsc_psdh_2026q4_member_votes_long.csv.gz (UNSC Q4 2026 member votes),
data/bulk/world_bank/wb_projects.json.gz (World Bank project approvals, CC BY),
data/quarantine_nc/ipu_parline/ipu_elections_2026-12.json.gz (IPU elections, NC-SA),
data/bulk/cr_unsc/cr_unsc_all_csv_meta.zip (CR-UNSC resolutions metadata, CC0; global count).
## Counting rules fixed before analysis
Decision-like = vote rows, project approvals, election records, resolutions.
NOT decisions: indicators, events (UCDP/GDELT), disasters, observations — excluded.
Per country: UNGA votes, UNSC votes (+Q4 2026 PSDH separately, not double-added),
WB projects (alpha-2 code; multi-country project counts once per listed country;
no-country/regional codes unmapped, reported), IPU elections (alpha-2).
Deep checked records (India/Pakistan) reported separately, never merged into bulk counts.
Zero in a category = "none inside this source", labelled unknown for real-world
decisions — never "no decisions happened". Licence buckets stay separate; NC counts
are coverage evidence only, not commercial redistribution. Years as in source; >2026 excluded.
Outputs: results.json, RESULTS.md, docs/DECISION_COVERAGE_2026-12-29.md + full PDF
(all 249 names, verified by extraction), README Results row. Runner refuses on seal mismatch.
