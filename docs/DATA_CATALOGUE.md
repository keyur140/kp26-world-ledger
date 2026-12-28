# Data catalogue and reuse audit

KP26 World Ledger — Global Uncertainty, Decisions and Forecasts.

Author: KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
Affiliations: (1) MSc Artificial Intelligence student, Department of Computer
Science, Brunel University London, UK; (2) Independent researcher.
Conducted independently; not an official Brunel University London project.

Checked: 2026-12-28. Private first example. "Verified" below means the page or
file named was opened in this build. Anything else is marked unverified.
Public to read does not mean free to reuse.

## Loaded in v1

| Source | Coverage | Licence / reuse | Access | Verdict |
|---|---|---|---|---|
| ISO 3166 alpha-2 table (system copy) | 249 country/territory frame entries | Public domain per file header | Local file | Loaded as frame only; inclusion is not a sovereignty judgement |
| India MEA statements (CCS 23 Apr 2025; Parliament answer 25 Jul 2025; Operation Sindoor page incl. 7 May 2026) | India official position | Reuse terms not verified | Web pages opened via search results | Link and summarise only; do not republish text wholesale |
| Pakistan MOFA statements (13/16 May 2025; South Asia page; US consultations 10 Dec 2026) | Pakistan official position | Reuse terms not verified | Web pages opened via search results | Link and summarise only |
| Secondary timelines (Indus Compass; DailyLife.pk; UPSC Notes groupings, updated 28 Dec 2026) | Origins to 2026 outline; groupings | Not verified | Web pages opened via search results | Link and summarise only; replace with primary sources as records deepen |

Latest primary statement checked: Pakistan MOFA, 10 Dec 2026. December 2026
claims seen only in social-media or news summaries were **not** loaded.

## Earlier KP26 project data: reuse audit

Read-only audit. No locked, dated, live or results file in any existing repo
was touched. Local shallow clones of two public repos were read as plain text
only; nothing from them was run, copied into this project, or modified.

### EARLY-ACT (`keyur140/early-act-kp26`, data card read 2026-12-28)

- Code MIT; documents/figures/derived data CC BY 4.0; source data keep their
  own licences (repo README, via search result).
- Sources in its data card: WFP food prices via HDX (about 90 countries,
  1990s-now; CC BY-IGO, checked by that project 2026-11-08); CHIRPS v3.0
  rainfall (1981-now, 60S-60N; CC0); NASA POWER backup (1981-now; free);
  UCDP GED/candidate events (1989-now; CC BY 4.0); FAO cereal price index
  (1990-now; CC BY 4.0, raw file not redistributed).
- Practice downloads in that repo: East Africa and India market snapshots,
  months 2005-01 to 2019-12. Raw files are not republished by that project;
  its code downloads from original publishers.
- **Reuse verdict:** reuse the *source routes and licences*, download fresh
  from publishers with SHA-256 snapshots. Do not copy its raw snapshots or
  its sealed/live forecast files. Food, climate and conflict sectors here can
  plug into WFP/CHIRPS/UCDP/FAO exactly as catalogued there, after re-checking
  each licence at download time.

### Regional Opportunity Finder (`keyur140/regional-opportunity-finder-kp26`, data sources doc read 2026-12-28)

- CEPII BACI country exports (HS92 from 1995; releases lag 1-2 years, latest
  usually 2023/2024). Licence not stated in the doc read: **verify before use**.
- India Economic Census via SHRUG (rounds 1990/1998/2005/2013):
  CC BY-NC-SA 4.0. Non-commercial and share-alike follow any derived table.
- Indian state exports (DGCI&S, from 2017-18): copyright retained; small
  parts with credit, non-commercial only; that repo does not publish the table.
- ILOSTAT country employment by industry: CC BY 4.0, with documented data
  breaks (Iran pre-2013 codes; Slovakia fill rule) recorded in that project.
- **Reuse verdict:** BACI and ILOSTAT are the trade/jobs route for this
  project after licence re-check. SHRUG only under CC BY-NC-SA terms.
  DGCI&S: link/download-from-source only, never redistribute. Never touch its
  sealed-run inputs or registered results.

### MEWS (`keyur140/MEWS`, identified via search result; repo not cloned in this build)

- From lab memory and search results: migration early warning on real public
  data (UK Home Office, Frontex, US CBP, IOM Missing Migrants, weather,
  conflict, asylum, food-price and World Bank data); routes are specific
  corridors, not India-Pakistan. Study 2 global groundwork exists; live
  monthly sealing/scoring discipline is the reusable part.
- **Reuse verdict:** reuse method (monthly sealing, scoring, baselines,
  future-data guard), not route data for this pair. MEWS data-card/licence
  audit is **not done yet** and must be read from the repo before any data
  reuse. Its `live/`, `prereg/` and study code are locked: never touch.

### Other KP26 tools

- KP26 Method/kp26kit: sealing, hashes, gates, honest scoring. Method reuse
  only in v1 (own SHA-256 manifest); kp26kit integration not tested here.
- AI AUDIT ACT KP26: promise-versus-evidence audit style for the promise
  tracker. No data reuse.
- Discovery Horizon / Replication-Oracle: disagreement and rerun checks as
  design rules. No data reuse.
- Vidya Open: plain-language layering. No data reuse.
- KP26 Shrink: only if sealed evidence packs need compact preservation.
  Not used in v1.

## Candidate public sources (not yet loaded)

| Source | Coverage | Licence (as checked) | Access | Verdict |
|---|---|---|---|---|
| World Bank WDI | Many series from 1960; broad country indicators | CC BY 4.0 default for World Bank-produced data; third-party series keep own terms (terms page opened via search) | API/bulk | First batch loaded 2026-12-28: 4 series x IND/PAK/WLD 2000-2024 (data/indicators.json); per-series licence check, third-party refused |
| UCDP/PRIO Armed Conflict | State-based conflict 1946-now; GED events 1989-now | CC BY 4.0 (via EARLY-ACT data card and search results) | Downloads | Load next for security sector |
| Correlates of War | States/wars/alliances from 1816 | Not verified in this build | Downloads | Verify licence first |
| Maddison Project Database 2023 | GDP/population estimates, year 1-2022, 169 countries | CC BY 4.0 (publisher page via search); original papers must be cited for graphs/small subsets | Dataverse DOI 10.34894/INZBF2 | Load for origins/economy layer, sparse early data labelled |
| V-Dem | Governance/democracy from 1789 | CC BY-SA 4.0 (via search results) | Downloads | Share-alike: keep separate from CC BY composites |
| GDELT | Machine-coded events from 1979 | Unrestricted with citation (via search results; primary terms not opened) | Downloads/BigQuery | Verify primary terms; treat as report signal, never fact alone |
| SIPRI military expenditure | 1949-2025 series | Reproduction subject to permission except fair use; World Bank mirror keeps SIPRI terms (via search results) | Downloads | Do not redistribute; cite/link only unless permission |
| Our World in Data | Processed series | CC BY for OWID-produced data; third-party keep producer licence | Grapher CSV | Per-series check |
| UN / treaty texts / summit declarations | Decisions and duties | Varies by body; not verified | Web | Primary-source route for decision records; check each |
| Official government statements | Decisions and stated reasons | Varies; not verified | Web | Link and summarise; archive hash of page at capture in monthly pipeline |
| News | Discovery only | Copyrighted | Web | Never the record; trace to primary source |

## Freshness rule

Every record carries `checked_date` and `freshness`. A monthly snapshot that
cannot re-verify a source must downgrade its freshness label, not silently
keep "live".
