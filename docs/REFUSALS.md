# Refused / link-only sources - wave 1 (2026-12-29)

Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent).
OSF: **HELD - not submitted.** These sources are NOT stored in this
repo. Link-only means: cite and link, never bulk-copy, until written
permission or a licence change is verified and recorded.

| Source | Verdict | Reason (staging evidence) | Link |
|---|---|---|---|
| IMF | REFUSED bulk | Bulk automated download + commercial reuse need explicit IMF permission, not obtained | https://data.imf.org · https://www.imf.org/en/about/copyright-and-terms |
| ACLED | REFUSED raw | Raw redistribution prohibited; non-commercial transformative-only EULA | https://acleddata.com/terms-and-conditions · https://acleddata.com/eula |
| SIPRI | REFUSED >10% | Whole-dataset staging exceeds 10% cap; commercial use needs paid licence. WDI SIPRI-sourced series carry SIPRI terms | https://www.sipri.org/about/terms-and-conditions · https://www.sipri.org/databases/milex |
| UN Treaty Collection | LINK-ONLY | Personal non-commercial, no redistribute/derivative; no bulk licence. 500+ instruments, 60,000+ texts denominator | https://treaties.un.org/Pages/overview.aspx?path=overview/definition/page1_en.xml |
| ICJ | LINK-ONLY | No bulk licence found; cases by country/year absent | https://www.icj-cij.org |
| ICC | LINK-ONLY | Personal non-commercial, all rights reserved; cases absent | https://www.icc-cpi.int |
| WTO disputes | LINK-ONLY conditional | Other material NC + attribution + inform WTO; commercial needs written permission; WTO not informed | https://www.wto.org |
| International IDEA | LINK-ONLY | NC + IP-transfer terms; data CC flag unclear; elections absent from IDEA | https://www.idea.int |
| FAO FAOSTAT | NOT DOWNLOADED | CC BY 4.0 verified but download stopped; all 69 domains remain | https://bulks-faostat.fao.org/production/datasets_E.json |
| US EIA | BLOCKED | Public domain but bulk endpoints HTTP 403 / API key; no circumvention | https://www.eia.gov/about/copyrights_reuse.php |
| Transparency Intl CPI | HELD ND | CC BY-ND 4.0: verbatim only, adapted series not allowed | https://www.transparency.org |
| OWID compilations | REFUSED as OWID-only | Energy/CO2 compilations are third-party (Energy Institute, Ember, Smil et al.); deleted in staging, codebook kept as refusal evidence in `data/bulk/owid/` | https://ourworldindata.org |
| EU Council votes | DEAD BULK | Dataset discontinued; bulk zip HTTP 404 | https://data.consilium.europa.eu |
| CHIRPS | FAILED | CC0 but ERDDAP request failed; no values frozen | https://www.chc.ucsb.edu/data/chirps |
| Copernicus ERA5 | ACCOUNT-GATED | CC BY 4.0 CDS but account + licence acceptance required; none created | https://cds.climate.copernicus.eu/ |
| IOM DTM | REFUSED | Non-commercial / no redistribution / no derivatives without written permission | https://dtm.iom.int/terms-and-conditions |
| ReliefWeb API | REFUSED | Pre-approved appname + partner-owned content | https://reliefweb.int |
| World Bank joint series | REFUSED (28) | Joint/third-party primaries mentioning World Bank (JME 15, JMP 6, WUP 5, IGME 1) + 1 CC BY-NC SDG7; gate bug fixed 2026-12-29 in `tools/ingest_world_snapshot.py` | `data/bulk/world_bank/refused_series.json.gz` |

NC sources that ARE stored, quarantined non-commercial only:
UNGA, UNSC, IPU Parline, OpenSanctions - `data/quarantine_nc/NC_NOTICE.md`.
SA sources stored separately: V-Dem, UNESCO UIS - `data/bulk_sa/SA_NOTICE.md`.
