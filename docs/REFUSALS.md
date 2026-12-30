# Refused / link-only sources - waves 1+2 final (2026-12-29)

> **Historical record (2026-12-29, pre-release stage).** Numbers and
> OSF/public status below describe that stage; current state is
> public v0.1.2, OSF 10.17605/OSF.IO/EJZV4, Zenodo
> 10.5281/zenodo.25774259 — see README.md.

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
| FAO FAOSTAT GT + EM | REFUSED (wave2) | 67/69 domains streamed CC BY 4.0 and integrated; GT (emissions totals) and EM (emissions indicators) refused: PRIMAP-hist third-party content reported CC BY-NC-SA 4.0; per-domain metadata check still owed for all domains before frozen redistribution | https://bulks-faostat.fao.org/production/datasets_E.json |
| US EIA other bulk categories | PARTIAL (wave2) | INTL bulk integrated (public domain, annual values); other categories not downloaded, bulk listing HTTP 403, denominator not enumerated; no circumvention, no credential/UA spoofing | https://www.eia.gov/about/copyrights_reuse.php |
| Transparency Intl CPI | HELD ND | CC BY-ND 4.0: verbatim only, adapted series not allowed | https://www.transparency.org |
| OWID compilations | REFUSED as OWID-only | Energy/CO2 compilations are third-party (Energy Institute, Ember, Smil et al.); deleted in staging, codebook kept as refusal evidence in `data/bulk/owid/` | https://ourworldindata.org |
| EU Council votes | DEAD BULK | Dataset discontinued; bulk zip HTTP 404 | https://data.consilium.europa.eu |
| CHIRPS full grid | SAMPLED ONLY (wave2) | v2.0 CC0 sampled-row country-year aggregate integrated (172/242 countries, 50S-50N); full-resolution grid not frozen; ERDDAP failed, direct TIFF range sampling used | https://www.chc.ucsb.edu/data/chirps |
| Copernicus ERA5 | ACCOUNT-GATED | CC BY 4.0 CDS but account + licence acceptance required; none created | https://cds.climate.copernicus.eu/ |
| IOM DTM | REFUSED | Non-commercial / no redistribution / no derivatives without written permission | https://dtm.iom.int/terms-and-conditions |
| ReliefWeb API | REFUSED | Pre-approved appname + partner-owned content | https://reliefweb.int |
| World Bank joint series | REFUSED (28) | Joint/third-party primaries mentioning World Bank (JME 15, JMP 6, WUP 5, IGME 1) + 1 CC BY-NC SDG7; gate bug fixed 2026-12-29 in `tools/ingest_world_snapshot.py` | `data/bulk/world_bank/refused_series.json.gz` |

NC sources that ARE stored, quarantined non-commercial only:
UNGA, UNSC, IPU Parline, OpenSanctions, EuRepoC cyber incidents,
Dec-2026 UNGA/UNSC aggregates - `data/quarantine_nc/NC_NOTICE.md`.
SA sources stored separately: V-Dem, UNESCO UIS (both-sex 20,
wave2C replacement) - `data/bulk_sa/SA_NOTICE.md`.

Wave-2 additions (2026-12-29): GDELT event population is a 48-day
sample aggregate only (1.095% of 2015-2026 days, no extrapolation;
licence text not re-read wave 2, primary page HTTP 403). WFP prices
are monitored-country aggregate only, not the 249 frame.

Final integration (2026-12-29): wave2A religion/sport/disasters/
space/cyber, wave2C WHO/UNESCO reselected + ILO missing-4 and
wave2D Dec-2026/licence-clearance are integrated licence-segregated
(144 files, 224,473,051 bytes, 24/24 sectors non-empty; EuRepoC in
NC quarantine, never clear bulk). Additional refusals from wave2A:
Pew Research religion datasets (no CC/open licence, gated EULA),
ARDA (per-dataset agreements, no blanket redistribution licence),
EM-DAT (registration, non-commercial, no redistribution/derivative
databases; archive CC BY-NC-ND), UNOOSA Online Index (personal
non-commercial only, no redistribute/derivative works). WHO
female-only headline indicators (maternal mortality, adolescent
birth, skilled births) are excluded by the both-sex rule and remain
a named gap. Dec-2026 gaps: UNGA/UNSC Oct-Dec 2026 votes, UCDP
December, Ember December month - see `docs/WAVE3_AND_FREEZE_GATE.md`.
OSF HELD - not submitted.
