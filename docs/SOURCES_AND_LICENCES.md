# Sources and licences — every source family, every gate

KP26 World Ledger — Global Uncertainty, Decisions and Forecasts.

Author: KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
Affiliations: (1) MSc Artificial Intelligence student, Department of Computer
Science, Brunel University London, UK; (2) Independent researcher.
Conducted independently; not an official Brunel University London project.

Checked: 2026-12-28. Private, unreleased. Generated from `data/source_registry.json`
by `python3 tools/build_sources_doc.py` — do not edit by hand; edit the
registry and regenerate. Refused-series metadata comes from `data/world_snapshot.json`.

## The rule in one line

No source is ingested until its licence is verified and archived with a
checked date. `to_verify` sources are link-and-summarise only. Third-party
data always keep their own terms; the project licences below never
re-license somebody else's data.

## Counts (reconciled from the registry)

| Measure | Count |
|---|---:|
| Source families (seed registry) | 108 |
| Licence-verified (`verified`) | 37 |
| To verify (`to_verify`, link-and-summarise only) | 71 |
| Categories | 15 |

Unit honesty: source families (organisations/dataset families/patterns), not endpoints. A source family is not an
endpoint, and an endpoint is not a distinct global database. The three
units are never inflated into one another.

## Counts by category

| Category | Source families | Licence-verified | To verify |
|---|---:|---:|---:|
| National pattern (per country) (`national_pattern`) | 16 | 0 | 16 |
| Energy and climate (`energy_climate`) | 14 | 5 | 9 |
| Regional bodies (`regional`) | 13 | 2 | 11 |
| UN / global bodies (`un_global`) | 12 | 5 | 7 |
| Research and reference (`research`) | 10 | 6 | 4 |
| Economy and trade (`economy_trade`) | 9 | 6 | 3 |
| Conflict and security (`conflict`) | 6 | 6 | 0 |
| Technology, AI and space (`tech_space`) | 6 | 0 | 6 |
| Health and food (`health_food`) | 5 | 4 | 1 |
| Law and treaties (`law_treaties`) | 4 | 0 | 4 |
| Global groupings (`groupings`) | 3 | 0 | 3 |
| Humanitarian (`humanitarian`) | 3 | 2 | 1 |
| Data portals (`portals`) | 3 | 0 | 3 |
| Elections (`elections`) | 2 | 0 | 2 |
| Migration (`migration`) | 2 | 1 | 1 |
| **Total** | **108** | **37** | **71** |

## Counting model (families are not endpoints)

- Core pattern estimate: 249 frame entries x 16 core official source types = **3,984 endpoints** (pattern estimate;
  not every entry has every institution). The 16 core types are the
  `national_pattern` rows in the table below.
- Wider scenario estimate: 3,984 core + 7,470 agencies (249 x 30) + 10,000 cities + 5,000 universities + 20,000 subnational = **46,454 endpoints** (scenario estimate,
  assumptions labelled; not a crawled census).
- 100,000 endpoints / 249 frame entries = 401.6 endpoints per entry on average; reachable only counting pages/feeds/sub-agencies/cities, never as distinct global databases.
- Seed registry counts source families. Endpoints/feeds/pages are a different unit from organisations and datasets and must never be inflated into one another. No 10,000 or 100,000 verified-source claim is made.

## Project licences (dual licence, same as AI AUDIT ACT KP26)

| Part | Licence | File |
|---|---|---|
| Code | GNU AGPL-3.0-only **or** a separate commercial licence from KP26 Research Lab | `../LICENSE`, `../COMMERCIAL.md` |
| Documents | Creative Commons Attribution 4.0 International (CC BY 4.0) | `../LICENSE-DOCS.md` |
| Third-party source data | Each source keeps its own licence/terms (table below) | `../NOTICE.md`, `../data/source_registry.json` |

Every code file carries `SPDX-License-Identifier: AGPL-3.0-only`.
Copyright (C) 2026 KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab.
No release or public distribution exists yet.

## Licence gate and attribution rules

- `verified` means terms evidence was checked (`DATA_CATALOGUE.md` audit
  or official-terms search evidence, 2026-12-28). The terms text in the
  table is the registry's recorded summary; re-read the source's own
  terms at ingestion time and archive a snapshot with the checked date.
- `to_verify` means link-and-summarise only: no values, text or files
  are copied in until the terms are read, archived and the gate flips
  to `licence_verified` in the registry.
- Per-dataset and per-series gates stay per-dataset and per-series: a
  verified portal (HDX, data.europa.eu, World Bank, Our World in Data,
  Dataverse, IATI, national portals) never clears the third-party
  datasets inside it. Each one is checked on its own terms.
- Attribution travels with the data: source name, licence, link and
  checked/retrieved date are recorded per source and shown where the
  data is used. CC BY material is credited with a licence link and a
  note of any changes. World Bank snapshot attribution: "World Bank,
  World Development Indicators, CC BY 4.0" with the per-series primary
  source recorded verbatim in `data/world_snapshot.json`.
- Share-alike stays separate: CC BY-SA / ODbL sources (for example
  UNESCO UIS, V-Dem, OpenStreetMap) are never merged into a CC BY
  composite in a way that would break their terms.
- Non-commercial stays non-commercial: CC BY-NC / CC BY-NC-SA and
  EULA-restricted sources (for example IPU Parline, OpenSanctions,
  ACLED, SIPRI) are used only inside their terms, cited/linked, or
  excluded. Restricted raw data is never redistributed (for example
  UN Comtrade raw, FAO price raw file).
- Government statements are linked and summarised only, each government's
  side kept separate; restricted text is never republished wholesale.
- Fetch politely and lawfully: official APIs, bulk downloads and RSS
  first; scraping only where robots and terms allow, rate-limited,
  identified agent; no paywall or access-control circumvention; no
  personal data; security sources at public policy level only.
- Project documents reused under CC BY 4.0 must credit "KP26 World
  Ledger, KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab", link the
  licence and indicate changes (see `../LICENSE-DOCS.md`).

## Refused third-party series (checked by metadata, never ingested)

The World Bank WDI CC BY 4.0 default covers World Bank data; it does not
cover third-party series whose own terms are not verified in the registry.
These were checked by metadata only and their values were not fetched, so
health, education, technology, environment, military and population are
honestly absent from the whole-world snapshot (`WORLD_SNAPSHOT.md`).

| Series | Category | Primary source (recorded) | Gate |
|---|---|---|---|
| SP.DYN.LE00.IN — Life expectancy at birth, total (years) | health (UN/WHO family) | World Population Prospects, United Nations (UN), uri: UN Population Division | refused: own terms not verified; values not fetched |
| SE.PRM.ENRR — School enrollment, primary (% gross) | education (UNESCO) | Data API, UN Educational, Scientific and Cultural Organization (UNESCO), uri: https://databrowser.uis.unesco.org/resources, note: The data are obtained through the UIS API. Detailed documentation is available at: https://api.uis.unesco.org/api/public/documentation/, publisher: UNESCO Institute for Statistics (UIS), type: Bulk file (csv), date accessed: 2026-11-19, date published: 2026-11 | refused: own terms not verified; values not fetched |
| IT.NET.USER.ZS — Individuals using the Internet (% of population) | technology (ITU) | World Telecommunication/ICT Indicators Database, International Telecommunication Union (ITU), uri: https://datahub.itu.int/ | refused: own terms not verified; values not fetched |
| EN.ATM.CO2E.PC — CO2 emissions (metric tons per capita) | environment (Climate Watch / WRI) | Emissions data are sourced from Climate Watch Historical GHG Emissions (1990-2020). 2023. Washington, DC: World Resources Institute. Available online at: https://www.climatewatchdata.org/ghg-emissions | refused: own terms not verified; values not fetched |
| MS.MIL.XPND.GD.ZS — Military expenditure (% of GDP) | military (SIPRI) | SIPRI Military Expenditure Database, Stockholm International Peace Research Institute (SIPRI), uri: https://www.sipri.org/databases | refused: own terms not verified; values not fetched |
| SP.POP.TOTL — Population, total | population (UN) | World Population Prospects, United Nations (UN), uri: https://population.un.org/wpp/, publisher: UN Population Division | refused: own terms not verified; values not fetched |

## All 108 source families

Every registry entry, in registry order. `Terms` is the registry's
recorded licence summary, not a substitute for the source's own terms.
`Gate` is the ingestion gate enforced before any fetch.

| # | Source family (id) | Category | Scope | Access | Licence status | Terms (recorded) | Cadence | Gate |
|---:|---|---|---|---|---|---|---|---|
| 1 | UN News / UN press releases (`un_news`) | UN / global bodies | Global | RSS/web | to_verify | UN terms; link-and-summarise | daily | `licence_to_verify_before_ingestion` |
| 2 | UN Security Council documents & sanctions lists (`unsc`) | UN / global bodies | Global | web/bulk lists | to_verify | UN terms; facts link-and-summarise | as issued | `licence_to_verify_before_ingestion` |
| 3 | UN General Assembly resolutions & votes (`unga`) | UN / global bodies | Global | web/bulk | to_verify | UN terms | session | `licence_to_verify_before_ingestion` |
| 4 | UN Treaty Collection (`un_treaty`) | Law and treaties | Global | web | to_verify | UN terms | as deposited | `licence_to_verify_before_ingestion` |
| 5 | UN Statistics Division / SDG Global Database (`un_stats_sdg`) | UN / global bodies | Global | API/bulk | to_verify | UN terms; free use with attribution reported | annual/rolling | `licence_to_verify_before_ingestion` |
| 6 | UN DESA World Population Prospects (`un_desa_wpp`) | UN / global bodies | Global | bulk | verified | CC BY 3.0 IGO reported | biennial | `licence_verified` |
| 7 | UNDP Human Development data (`undp_hdi`) | UN / global bodies | Global | bulk/API | verified | CC BY 3.0 IGO reported | annual | `licence_verified` |
| 8 | UNHCR Refugee Data Finder (`unhcr`) | Migration | Global | API/bulk | verified | CC BY 4.0 unless marked otherwise | annual/rolling | `licence_verified` |
| 9 | IOM migration data / Missing Migrants (`iom`) | Migration | Global | web/bulk | to_verify | IOM terms | rolling | `licence_to_verify_before_ingestion` |
| 10 | WHO Global Health Observatory (`who_gho`) | Health and food | Global | API | verified | CC BY 4.0 reported | rolling | `licence_verified` |
| 11 | WHO Disease Outbreak News (`who_don`) | Health and food | Global | RSS/web | to_verify | WHO terms; non-commercial reported | as issued | `licence_to_verify_before_ingestion` |
| 12 | FAO FAOSTAT (`fao_faostat`) | Health and food | Global | bulk/API | verified | CC BY 4.0 for FAO data reported | annual/rolling | `licence_verified` |
| 13 | FAO Food Price Index (`fao_prices`) | Health and food | Global | web/bulk | verified | CC BY 4.0 per EARLY-ACT audit; raw not redistributed there | monthly | `licence_verified` |
| 14 | WFP food prices via HDX (`wfp_hdx`) | Health and food | About 90 countries | bulk via HDX | verified | CC BY-IGO per EARLY-ACT audit | monthly | `licence_verified` |
| 15 | ILO ILOSTAT (`ilo_ilostat`) | UN / global bodies | Global | API/bulk | verified | CC BY 4.0 (data since 2023-05-03 reported) | rolling | `licence_verified` |
| 16 | UNESCO Institute for Statistics (`unesco_uis`) | UN / global bodies | Global | API/bulk | verified | CC BY-SA 4.0 reported | annual | `licence_verified` |
| 17 | UNICEF Data (`unicef_data`) | UN / global bodies | Global | API/bulk | to_verify | UNICEF terms | rolling | `licence_to_verify_before_ingestion` |
| 18 | UNEP environment data (`unep`) | Energy and climate | Global | web/API | to_verify | UNEP terms | rolling | `licence_to_verify_before_ingestion` |
| 19 | UNODC data (`unodc`) | UN / global bodies | Global | web/bulk | verified | May copy/distribute with citation reported | annual | `licence_verified` |
| 20 | UNCTADstat (`unctadstat`) | Economy and trade | Global | API/bulk | verified | CC BY 3.0 IGO reported | rolling | `licence_verified` |
| 21 | UN Comtrade (`un_comtrade`) | Economy and trade | Global | API | verified | Licence agreement: raw redistribution restricted; transformed free reported | monthly/annual | `licence_verified` |
| 22 | IAEA PRIS reactor database (`iaea_pris`) | Energy and climate | Global | web | to_verify | IAEA terms | rolling | `licence_to_verify_before_ingestion` |
| 23 | ICAO aviation data (`icao`) | UN / global bodies | Global | web/API | to_verify | ICAO terms | rolling | `licence_to_verify_before_ingestion` |
| 24 | IMO maritime data (`imo`) | UN / global bodies | Global | web | to_verify | IMO terms | rolling | `licence_to_verify_before_ingestion` |
| 25 | ITU DataHub (`itu_datahub`) | Technology, AI and space | Global | API/bulk | to_verify | ITU terms; via World Bank CC BY reported | annual | `licence_to_verify_before_ingestion` |
| 26 | WMO weather/climate data (`wmo`) | Energy and climate | Global | API/bulk | to_verify | WMO data policy; per-centre terms | daily/monthly | `licence_to_verify_before_ingestion` |
| 27 | OCHA ReliefWeb (`ocha_reliefweb`) | Humanitarian | Global | API (approved appname) / HDX CSV | verified | API terms + source IP; HDX disasters CSV CC BY reported | daily | `licence_verified` |
| 28 | OCHA Humanitarian Data Exchange (HDX) (`ocha_hdx`) | Humanitarian | Global | API/bulk (CKAN) | verified | Per-dataset licence on HDX | daily | `licence_verified` |
| 29 | GDACS disaster alerts (`gdacs`) | Humanitarian | Global | RSS/API | to_verify | GDACS terms with attribution reported | as issued | `licence_to_verify_before_ingestion` |
| 30 | G20 declarations and documents (`g20`) | Global groupings | G20 members | web (rotating presidency site) | to_verify | Presidency terms; link-and-summarise | summit/ministerial | `licence_to_verify_before_ingestion` |
| 31 | G7 declarations (`g7`) | Global groupings | G7 members | web | to_verify | Presidency terms | summit | `licence_to_verify_before_ingestion` |
| 32 | BRICS / G5-style groupings declarations (`g5_brics`) | Global groupings | Members | web | to_verify | Presidency terms | summit | `licence_to_verify_before_ingestion` |
| 33 | IMF Data (WEO, IFS, GFS) (`imf_data`) | Economy and trade | Global | API/bulk | verified | IMF data terms: reuse with attribution; commercial permission; no bulk automated download without permission | monthly/quarterly | `licence_verified` |
| 34 | World Bank WDI and Data Catalog (`world_bank_wdi`) | Economy and trade | Global | API/bulk | verified | CC BY 4.0 default; third-party series keep own terms | rolling | `licence_verified` |
| 35 | World Bank Projects / IATI files (`world_bank_projects`) | Economy and trade | Global | API/bulk | verified | CC BY 4.0 reported for catalog data | rolling | `licence_verified` |
| 36 | WTO Data / trade monitoring (`wto_data`) | Economy and trade | Members | API/web | to_verify | WTO terms | rolling | `licence_to_verify_before_ingestion` |
| 37 | BIS statistics (`bis_stats`) | Economy and trade | Global | bulk/API | verified | Use/reproduce with source cited, BIS terms | monthly/quarterly | `licence_verified` |
| 38 | OECD Data Explorer (`oecd_data`) | Economy and trade | Members/partners | API/bulk | to_verify | OECD terms; reuse clause to re-read at gate | rolling | `licence_to_verify_before_ingestion` |
| 39 | CEPII BACI trade (`cepii_baci`) | Economy and trade | Global | bulk | to_verify | Not stated in doc read; verify | annual, lagged | `licence_to_verify_before_ingestion` |
| 40 | Our World in Data (`owid`) | Research and reference | Global | Grapher CSV/API | verified | CC BY for OWID-produced; third-party keep producer licence | rolling | `licence_verified` |
| 41 | Maddison Project Database (`maddison`) | Research and reference | 169 countries, year 1-2022 | Dataverse bulk | verified | CC BY 4.0; cite original papers | periodic | `licence_verified` |
| 42 | data.europa.eu / EU open data (`eu_data`) | Regional bodies | EU + EFTA/candidates | API/bulk catalogue | verified | Per-dataset; Commission reuse generally CC BY 4.0 | daily | `licence_verified` |
| 43 | Eurostat (`eurostat`) | Regional bodies | EU/EFTA/candidates | API/bulk SDMX | verified | CC BY 4.0 editorial; statistical reuse with source; exceptions listed | rolling | `licence_verified` |
| 44 | ECB Data Portal (`ecb_data`) | Regional bodies | Euro area | API/bulk | to_verify | ECB terms | daily/monthly | `licence_to_verify_before_ingestion` |
| 45 | European Council / Council conclusions (`council_eu`) | Regional bodies | EU | web/RSS | to_verify | EU reuse policy; check per document | as issued | `licence_to_verify_before_ingestion` |
| 46 | African Union decisions/communiques (`au`) | Regional bodies | Africa | web | to_verify | AU terms; link-and-summarise | as issued | `licence_to_verify_before_ingestion` |
| 47 | ASEAN statements/declarations (`asean`) | Regional bodies | Southeast Asia | web | to_verify | ASEAN terms | as issued | `licence_to_verify_before_ingestion` |
| 48 | GCC statements (`gcc`) | Regional bodies | Gulf | web | to_verify | GCC terms | as issued | `licence_to_verify_before_ingestion` |
| 49 | OAS resolutions/data (`oas`) | Regional bodies | Americas | web | to_verify | OAS terms | as issued | `licence_to_verify_before_ingestion` |
| 50 | Pacific Islands Forum communiques (`pacific_forum`) | Regional bodies | Pacific | web | to_verify | Forum terms | as issued | `licence_to_verify_before_ingestion` |
| 51 | Arab League statements (`arab_league`) | Regional bodies | Arab states | web | to_verify | League terms | as issued | `licence_to_verify_before_ingestion` |
| 52 | Shanghai Cooperation Organisation declarations (`sco`) | Regional bodies | Members | web | to_verify | SCO terms | summit | `licence_to_verify_before_ingestion` |
| 53 | NATO statements/decisions (`nato`) | Regional bodies | Members | web/RSS | to_verify | NATO terms; link-and-summarise | as issued | `licence_to_verify_before_ingestion` |
| 54 | OSCE decisions/reports (`osce`) | Regional bodies | Europe/Central Asia | web | to_verify | OSCE terms | as issued | `licence_to_verify_before_ingestion` |
| 55 | UCDP armed conflict + GED events (`ucdp`) | Conflict and security | Global, 1946/1989-now | bulk/API (token reported) | verified | CC BY 4.0 | annual + candidate monthly | `licence_verified` |
| 56 | ACLED political violence events (`acled`) | Conflict and security | Global | API with account/key | verified | EULA; commercial licence; redistribution restricted | weekly | `licence_verified` |
| 57 | Correlates of War (`cow`) | Conflict and security | Global, 1816-now | bulk | verified | Non-commercial reported; verify per dataset | periodic | `licence_verified` |
| 58 | SIPRI military expenditure / arms transfers (`sipri`) | Conflict and security | Global, 1949-now | bulk/web | verified | Reproduction subject to permission except fair use | annual | `licence_verified` |
| 59 | GDELT events/news discovery (`gdelt`) | Conflict and security | Global, 1979-now | bulk/API | verified | Unrestricted with citation and link reported | 15-min/daily | `licence_verified` |
| 60 | V-Dem democracy/governance (`vdem`) | Research and reference | Global, 1789-now | bulk | verified | CC BY-SA 4.0 reported; producer wording inconsistent in one audit | annual | `licence_verified` |
| 61 | IPU Parline parliaments (`ipu_parline`) | Research and reference | Global | API/bulk | verified | CC BY-NC-SA 4.0 reported | rolling | `licence_verified` |
| 62 | Transparency International CPI (`transparency_cpi`) | Research and reference | Global | bulk | verified | CC BY 4.0 reported | annual | `licence_verified` |
| 63 | OpenSanctions (`opensanctions`) | Conflict and security | Global | bulk/API | verified | CC BY-NC 4.0 reported for bulk | daily | `licence_verified` |
| 64 | IEA energy data/reports (`iea`) | Energy and climate | Global | web/bulk | to_verify | IEA terms; many datasets restricted/paid | monthly | `licence_to_verify_before_ingestion` |
| 65 | IRENA renewable statistics (`irena`) | Energy and climate | Global | bulk/web | to_verify | IRENA terms | annual | `licence_to_verify_before_ingestion` |
| 66 | Ember electricity data (`ember`) | Energy and climate | Global | bulk | verified | CC BY 4.0 reported | monthly/annual | `licence_verified` |
| 67 | US EIA energy data (`eia`) | Energy and climate | US + international | API/bulk | verified | Public domain (US government) reported | daily/monthly | `licence_verified` |
| 68 | NOAA climate/weather data (`noaa`) | Energy and climate | Global | API/bulk | verified | Public domain (US government) reported | daily/monthly | `licence_verified` |
| 69 | NASA Earthdata / POWER (`nasa_earthdata`) | Energy and climate | Global | API/bulk | to_verify | Open data; per-collection terms | daily | `licence_to_verify_before_ingestion` |
| 70 | Copernicus (C3S/CAMS/Sentinel) (`copernicus`) | Energy and climate | Global/Europe | API/bulk | verified | Free, full and open with attribution (EU regulation/ECMWF terms) | daily/monthly | `licence_verified` |
| 71 | CHIRPS rainfall (`chirps`) | Energy and climate | 60S-60N, 1981-now | bulk | verified | CC0 per EARLY-ACT audit | monthly | `licence_verified` |
| 72 | Global Carbon Project (`global_carbon`) | Energy and climate | Global | bulk | to_verify | Per-dataset terms | annual | `licence_to_verify_before_ingestion` |
| 73 | USGS earthquake/geology data (`usgs`) | Energy and climate | Global | API/bulk | to_verify | Public domain reported; verify per product | daily | `licence_to_verify_before_ingestion` |
| 74 | OpenAQ air quality (`openaq`) | Energy and climate | Global stations | API | to_verify | Per-source licences aggregated | hourly/daily | `licence_to_verify_before_ingestion` |
| 75 | ICJ cases/judgments (`icj`) | Law and treaties | Global | web | to_verify | ICJ terms; link-and-summarise | as issued | `licence_to_verify_before_ingestion` |
| 76 | ICC cases/decisions (`icc`) | Law and treaties | States parties | web | to_verify | ICC terms | as issued | `licence_to_verify_before_ingestion` |
| 77 | WTO dispute settlement (`wto_disputes`) | Law and treaties | Members | web | to_verify | WTO terms | as issued | `licence_to_verify_before_ingestion` |
| 78 | International IDEA electoral data (`idea_elections`) | Elections | Global | bulk/web | to_verify | IDEA terms | rolling | `licence_to_verify_before_ingestion` |
| 79 | IFES ElectionGuide (`ifes_electionguide`) | Elections | Global | web | to_verify | IFES terms | rolling | `licence_to_verify_before_ingestion` |
| 80 | ITU AI for Good / AI governance trackers (`itu_ai`) | Technology, AI and space | Global | web | to_verify | ITU terms | rolling | `licence_to_verify_before_ingestion` |
| 81 | OECD AI Policy Observatory (`oecd_ai`) | Technology, AI and space | Global | web/API | to_verify | OECD terms | rolling | `licence_to_verify_before_ingestion` |
| 82 | UNESCO AI ethics / readiness (`unesco_ai`) | Technology, AI and space | Global | web | to_verify | UNESCO terms | rolling | `licence_to_verify_before_ingestion` |
| 83 | ESA space data/missions (`esa`) | Technology, AI and space | Europe/global | API/web | to_verify | ESA terms per product | rolling | `licence_to_verify_before_ingestion` |
| 84 | NASA CNEOS / space objects (`cneos`) | Technology, AI and space | Global | API | to_verify | NASA open data terms | daily | `licence_to_verify_before_ingestion` |
| 85 | OpenAlex research graph (`openalex`) | Research and reference | Global | API/bulk | to_verify | CC0 reported; verify at gate | daily | `licence_to_verify_before_ingestion` |
| 86 | Crossref metadata (`crossref`) | Research and reference | Global | API/bulk | to_verify | Metadata reuse terms | daily | `licence_to_verify_before_ingestion` |
| 87 | Harvard Dataverse / research repositories (`dataverse`) | Research and reference | Global | API/bulk | to_verify | Per-dataset licence | rolling | `licence_to_verify_before_ingestion` |
| 88 | Natural Earth geography (`natural_earth`) | Research and reference | Global | bulk | verified | Public domain reported | periodic | `licence_verified` |
| 89 | OpenStreetMap (`osm`) | Research and reference | Global | bulk/API | to_verify | ODbL; attribution and share-alike for derived databases | daily | `licence_to_verify_before_ingestion` |
| 90 | National CKAN open-data portals (pattern) (`ckan_portals`) | Data portals | Per country | API (CKAN) | to_verify | Per-dataset licence in portal metadata | daily | `licence_to_verify_before_ingestion` |
| 91 | National open data portals, non-CKAN (pattern) (`data_gov_pattern`) | Data portals | Per country | API/web | to_verify | Per-dataset licence | daily | `licence_to_verify_before_ingestion` |
| 92 | IATI aid/development activity data (`iati`) | Data portals | Global | API/bulk | to_verify | Per-publisher licence | daily | `licence_to_verify_before_ingestion` |
| 93 | Foreign ministry statements (per-country pattern) (`nat_foreign_ministry`) | National pattern (per country) | 249 frame entries | RSS/web; scrape only where terms/robots allow | to_verify | Per-country terms; link-and-summarise default | daily/monthly check | `licence_to_verify_before_ingestion` |
| 94 | Head of government / presidency (pattern) (`nat_head_government`) | National pattern (per country) | 249 frame entries | RSS/web | to_verify | Per-country terms | daily/monthly check | `licence_to_verify_before_ingestion` |
| 95 | Official gazette / legal journal (pattern) (`nat_gazette`) | National pattern (per country) | 249 frame entries | web/bulk where offered | to_verify | Per-country terms; law text rules vary | daily/monthly check | `licence_to_verify_before_ingestion` |
| 96 | Parliament bills/votes (pattern) (`nat_parliament`) | National pattern (per country) | 249 frame entries | API/web | to_verify | Per-parliament terms | session/monthly | `licence_to_verify_before_ingestion` |
| 97 | National statistics office (pattern) (`nat_statistics`) | National pattern (per country) | 249 frame entries | API/bulk/SDMX | to_verify | Per-office licence; many CC BY/OGL-like | monthly | `licence_to_verify_before_ingestion` |
| 98 | Central bank (pattern) (`nat_central_bank`) | National pattern (per country) | 249 frame entries | API/RSS/web | to_verify | Per-bank terms | monthly | `licence_to_verify_before_ingestion` |
| 99 | Finance ministry / budget (pattern) (`nat_finance_ministry`) | National pattern (per country) | 249 frame entries | web/bulk | to_verify | Per-country terms | budget cycle/monthly | `licence_to_verify_before_ingestion` |
| 100 | Defence ministry public statements (pattern) (`nat_defence`) | National pattern (per country) | 249 frame entries | RSS/web | to_verify | Per-country terms; public policy level only | monthly check | `licence_to_verify_before_ingestion` |
| 101 | Health ministry / public health agency (pattern) (`nat_health`) | National pattern (per country) | 249 frame entries | API/RSS/web | to_verify | Per-country terms | monthly | `licence_to_verify_before_ingestion` |
| 102 | Education ministry (pattern) (`nat_education`) | National pattern (per country) | 249 frame entries | web/bulk | to_verify | Per-country terms | termly/monthly | `licence_to_verify_before_ingestion` |
| 103 | Energy ministry/regulator (pattern) (`nat_energy`) | National pattern (per country) | 249 frame entries | API/web | to_verify | Per-country terms | monthly | `licence_to_verify_before_ingestion` |
| 104 | Environment ministry/met office (pattern) (`nat_environment`) | National pattern (per country) | 249 frame entries | API/RSS/web | to_verify | Per-country terms | monthly | `licence_to_verify_before_ingestion` |
| 105 | Interior/migration authority (pattern) (`nat_interior_migration`) | National pattern (per country) | 249 frame entries | web/bulk | to_verify | Per-country terms | monthly | `licence_to_verify_before_ingestion` |
| 106 | Justice ministry / apex court (pattern) (`nat_justice_courts`) | National pattern (per country) | 249 frame entries | web | to_verify | Per-court terms | monthly | `licence_to_verify_before_ingestion` |
| 107 | Electoral commission (pattern) (`nat_electoral`) | National pattern (per country) | 249 frame entries | web/bulk | to_verify | Per-commission terms | election cycle | `licence_to_verify_before_ingestion` |
| 108 | National open data portal (pattern) (`nat_open_data`) | National pattern (per country) | 249 frame entries | API | to_verify | Per-dataset licence | daily/monthly | `licence_to_verify_before_ingestion` |

## Monthly pipeline (where the gate sits)

- 1 Watchlist: registry entries with cadence and licence gate status
- 2 Fetch: official API/bulk/RSS first; scrape only where robots and terms allow, rate-limited, identified agent
- 3 Licence gate: verified terms archived with date; to_verify sources are link-and-summarise only until cleared
- 4 Change detection: hash new items; dedupe by source id + date + title hash
- 5 Claim labelling: fact/official_claim/report/inference/forecast/unknown with claim IDs
- 6 Fresh panel: this month's decisions with sector and effect chain
- 7 Forecast scoring: due 3m/6m/1-5y forecasts scored against baselines
- 8 Snapshot seal: SHA-256 manifest; precomputed monthly view + fresh deltas for instant clear view

Scraping rules:

- Official APIs, bulk downloads and RSS before any scraping
- Respect robots.txt, terms of use and rate limits; identify the agent; cache politely
- Link-and-summarise where reuse is restricted; never republish restricted text wholesale
- No paywall or access-control circumvention; no personal data; public policy level only for security sources
- Archive licence/terms snapshot and checked date for every ingested source

## Not yet done, said plainly

- 71 of 108 families still need their terms read and
  archived before ingestion; until then they are link-and-summarise only.
- Endpoint counts are pattern/scenario estimates, not a crawled census.
- No scraping run has happened yet; the first licence-gated ingestion
  was the World Bank batch and whole-world snapshot.

See also: `SOURCE_REGISTRY.md` (seed registry summary), `DATA_CATALOGUE.md`
(reuse audit), `WORLD_SNAPSHOT.md` (snapshot and refused series),
`../NOTICE.md`, `../LICENSE`, `../COMMERCIAL.md`, `../LICENSE-DOCS.md`.
