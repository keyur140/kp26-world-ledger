# Reuse Audit — Already-Collected KP26 Project Data

KP26 World Ledger — Global Uncertainty, Decisions and Forecasts.
Author: KEYUR SHAILESHKUMAR PATEL · Checked 2026-12-28.
Full catalogue: `docs/DATA_CATALOGUE.md`. Rule: reuse source routes and
licences, download fresh from publishers with SHA-256 snapshots; never
copy locked, dated, live or results files from any KP26 repo.

| Project | What exists | Licence/provenance | Reuse decision |
|---|---|---|---|
| EARLY-ACT | WFP food prices ~90 countries, CHIRPS rainfall, UCDP events, FAO prices; practice snapshots 2005–2019 | Code MIT; derived CC BY 4.0; sources keep own licences (WFP CC BY-IGO, CHIRPS CC0, UCDP CC BY 4.0, FAO CC BY 4.0 raw not redistributed) | Routes reused; fresh publisher downloads only; raw snapshots and sealed/live forecasts NOT copied |
| MEWS | Migration corridors, monthly sealing/scoring discipline | Data-card/licence audit not yet done; live/prereg/study code locked | Method reused (sealing, baselines, scoring); no route data copied until data card read |
| Regional Opportunity Finder | BACI exports, SHRUG census, DGCI&S exports, ILOSTAT employment | BACI verify; SHRUG CC BY-NC-SA 4.0; DGCI&S copyright, no redistribution; ILOSTAT CC BY 4.0 | ILOSTAT/BACI route after re-check; SHRUG only under NC-SA; DGCI&S link only; sealed inputs/results untouched |
| Vidya Open | Language frame, glossary/lesson structure, Merkle provenance | Author native check Gujarati/Hindi/English only; other languages not native-validated | Language-layer design + chunk/Merkle mechanism reused; no lesson data copied; honesty labels kept |
| KP26 Method / Shrink / Audit / Discovery / Replication / Charter | Sealing, gates, exact packs, promise audit, disagreement, controls | Own lab methods | Method reuse by role, status labelled integrated/designed/candidate in `docs/KP26_TECH.md` |

Loaded now from fresh licence-verified fetch: World Bank WDI whole-world
snapshot (`data/world_snapshot.json`, CC BY 4.0 gate, third-party series
refused and listed). Next fresh-download candidates in order: UCDP
(CC BY 4.0, security), Maddison (CC BY 4.0, origins economy), CHIRPS
(CC0, climate), ILOSTAT (CC BY 4.0, jobs) — each with licence re-check
at download time and its own snapshot seal.
