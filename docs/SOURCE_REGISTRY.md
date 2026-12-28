# Source registry — double-checked seed and counting model

KP26 World Ledger — Global Uncertainty, Decisions and Forecasts.

Author: KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
Affiliations: (1) MSc Artificial Intelligence student, Department of Computer
Science, Brunel University London, UK; (2) Independent researcher.
Conducted independently; not an official Brunel University London project.

Checked: 2026-12-28. Private prototype. Registry data: `data/source_registry.json`
(regenerate with `python3 tools/build_source_registry.py`).

## Counting honesty first

- **Verified seed: 108 source families** (37 licence-verified, 71 to-verify).
- A source family is not an endpoint. Organisations, datasets and
  endpoints/feeds/pages are three different units; never inflate one into another.
- Core pattern estimate: 249 frame entries x 16 core official source types = 3984 endpoints (pattern estimate; not every entry has every institution).
- Wider scenario estimate: 3984 core + 7470 agencies (249x30) + 10000 cities + 5000 universities + 20000 subnational = 46454 endpoints (scenario estimate, assumptions labelled).
- 100,000 endpoints / 249 frame entries = 401.6 endpoints per entry on average; reachable only counting pages/feeds/sub-agencies/cities, never as distinct global databases.
- Distinct global databases are far fewer than endpoints. No 10,000 or
  100,000 verified-source claim is made anywhere in this project.

## Licence gate

`verified` means terms evidence was checked (DATA_CATALOGUE.md audit or
official-terms search evidence, 2026-12-28). `to_verify` sources may be
linked and summarised only until their terms are read and archived.
MIT/CC/public terms apply only as each source actually grants them.

## Monthly living-architecture pipeline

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

## Seed registry

| Source family | Category | Scope | Access | Licence | Status | Cadence | Monthly role |
|---|---|---|---|---|---|---|---|
| UN News / UN press releases | un_global | Global | RSS/web | UN terms; link-and-summarise | to_verify | daily | Fresh decisions and statements discovery |
| UN Security Council documents & sanctions lists | un_global | Global | web/bulk lists | UN terms; facts link-and-summarise | to_verify | as issued | Sanctions and security decisions |
| UN General Assembly resolutions & votes | un_global | Global | web/bulk | UN terms | to_verify | session | Votes and resolutions ledger |
| UN Treaty Collection | law_treaties | Global | web | UN terms | to_verify | as deposited | Treaty actions: sign/ratify/withdraw |
| UN Statistics Division / SDG Global Database | un_global | Global | API/bulk | UN terms; free use with attribution reported | to_verify | annual/rolling | Indicator backbone |
| UN DESA World Population Prospects | un_global | Global | bulk | CC BY 3.0 IGO reported | verified | biennial | Population denominators |
| UNDP Human Development data | un_global | Global | bulk/API | CC BY 3.0 IGO reported | verified | annual | Development indicators |
| UNHCR Refugee Data Finder | migration | Global | API/bulk | CC BY 4.0 unless marked otherwise | verified | annual/rolling | Displacement numbers |
| IOM migration data / Missing Migrants | migration | Global | web/bulk | IOM terms | to_verify | rolling | Migration routes and deaths |
| WHO Global Health Observatory | health_food | Global | API | CC BY 4.0 reported | verified | rolling | Health indicators |
| WHO Disease Outbreak News | health_food | Global | RSS/web | WHO terms; non-commercial reported | to_verify | as issued | Fresh health signals |
| FAO FAOSTAT | health_food | Global | bulk/API | CC BY 4.0 for FAO data reported | verified | annual/rolling | Food and agriculture numbers |
| FAO Food Price Index | health_food | Global | web/bulk | CC BY 4.0 per EARLY-ACT audit; raw not redistributed there | verified | monthly | Monthly food-price signal |
| WFP food prices via HDX | health_food | About 90 countries | bulk via HDX | CC BY-IGO per EARLY-ACT audit | verified | monthly | Market price early warning |
| ILO ILOSTAT | un_global | Global | API/bulk | CC BY 4.0 (data since 2023-05-03 reported) | verified | rolling | Jobs and labour indicators |
| UNESCO Institute for Statistics | un_global | Global | API/bulk | CC BY-SA 4.0 reported | verified | annual | Education indicators; share-alike kept separate |
| UNICEF Data | un_global | Global | API/bulk | UNICEF terms | to_verify | rolling | Child health/education indicators |
| UNEP environment data | energy_climate | Global | web/API | UNEP terms | to_verify | rolling | Environment signals |
| UNODC data | un_global | Global | web/bulk | May copy/distribute with citation reported | verified | annual | Crime and prison indicators |
| UNCTADstat | economy_trade | Global | API/bulk | CC BY 3.0 IGO reported | verified | rolling | Trade and maritime indicators |
| UN Comtrade | economy_trade | Global | API | Licence agreement: raw redistribution restricted; transformed free reported | verified | monthly/annual | Bilateral trade; transform, do not re-host raw |
| IAEA PRIS reactor database | energy_climate | Global | web | IAEA terms | to_verify | rolling | Nuclear capacity signals |
| ICAO aviation data | un_global | Global | web/API | ICAO terms | to_verify | rolling | Aviation signals |
| IMO maritime data | un_global | Global | web | IMO terms | to_verify | rolling | Shipping signals |
| ITU DataHub | tech_space | Global | API/bulk | ITU terms; via World Bank CC BY reported | to_verify | annual | Connectivity indicators |
| WMO weather/climate data | energy_climate | Global | API/bulk | WMO data policy; per-centre terms | to_verify | daily/monthly | Weather and climate signals |
| OCHA ReliefWeb | humanitarian | Global | API (approved appname) / HDX CSV | API terms + source IP; HDX disasters CSV CC BY reported | verified | daily | Fresh humanitarian reports; link-and-summarise |
| OCHA Humanitarian Data Exchange (HDX) | humanitarian | Global | API/bulk (CKAN) | Per-dataset licence on HDX | verified | daily | Humanitarian datasets; licence gate per dataset |
| GDACS disaster alerts | humanitarian | Global | RSS/API | GDACS terms with attribution reported | to_verify | as issued | Fresh disaster signals |
| G20 declarations and documents | groupings | G20 members | web (rotating presidency site) | Presidency terms; link-and-summarise | to_verify | summit/ministerial | Summit decisions ledger |
| G7 declarations | groupings | G7 members | web | Presidency terms | to_verify | summit | Summit decisions ledger |
| BRICS / G5-style groupings declarations | groupings | Members | web | Presidency terms | to_verify | summit | Grouping decisions ledger |
| IMF Data (WEO, IFS, GFS) | economy_trade | Global | API/bulk | IMF data terms: reuse with attribution; commercial permission; no bulk automated download without permission | verified | monthly/quarterly | Macro indicators via API within terms |
| World Bank WDI and Data Catalog | economy_trade | Global | API/bulk | CC BY 4.0 default; third-party series keep own terms | verified | rolling | Indicator backbone; per-series check |
| World Bank Projects / IATI files | economy_trade | Global | API/bulk | CC BY 4.0 reported for catalog data | verified | rolling | Development project decisions |
| WTO Data / trade monitoring | economy_trade | Members | API/web | WTO terms | to_verify | rolling | Trade measures and disputes |
| BIS statistics | economy_trade | Global | bulk/API | Use/reproduce with source cited, BIS terms | verified | monthly/quarterly | Central-bank and finance signals |
| OECD Data Explorer | economy_trade | Members/partners | API/bulk | OECD terms; reuse clause to re-read at gate | to_verify | rolling | Economy indicators |
| CEPII BACI trade | economy_trade | Global | bulk | Not stated in doc read; verify | to_verify | annual, lagged | Trade structure history |
| Our World in Data | research | Global | Grapher CSV/API | CC BY for OWID-produced; third-party keep producer licence | verified | rolling | Processed indicators; per-series check |
| Maddison Project Database | research | 169 countries, year 1-2022 | Dataverse bulk | CC BY 4.0; cite original papers | verified | periodic | Origins-to-modern economy layer |
| data.europa.eu / EU open data | regional | EU + EFTA/candidates | API/bulk catalogue | Per-dataset; Commission reuse generally CC BY 4.0 | verified | daily | European datasets; licence gate per dataset |
| Eurostat | regional | EU/EFTA/candidates | API/bulk SDMX | CC BY 4.0 editorial; statistical reuse with source; exceptions listed | verified | rolling | European indicators |
| ECB Data Portal | regional | Euro area | API/bulk | ECB terms | to_verify | daily/monthly | Euro finance signals |
| European Council / Council conclusions | regional | EU | web/RSS | EU reuse policy; check per document | to_verify | as issued | EU decisions ledger |
| African Union decisions/communiques | regional | Africa | web | AU terms; link-and-summarise | to_verify | as issued | AU decisions ledger |
| ASEAN statements/declarations | regional | Southeast Asia | web | ASEAN terms | to_verify | as issued | ASEAN decisions ledger |
| GCC statements | regional | Gulf | web | GCC terms | to_verify | as issued | GCC decisions ledger |
| OAS resolutions/data | regional | Americas | web | OAS terms | to_verify | as issued | OAS decisions ledger |
| Pacific Islands Forum communiques | regional | Pacific | web | Forum terms | to_verify | as issued | Pacific decisions ledger |
| Arab League statements | regional | Arab states | web | League terms | to_verify | as issued | Decisions ledger |
| Shanghai Cooperation Organisation declarations | regional | Members | web | SCO terms | to_verify | summit | Decisions ledger |
| NATO statements/decisions | regional | Members | web/RSS | NATO terms; link-and-summarise | to_verify | as issued | Alliance decisions ledger |
| OSCE decisions/reports | regional | Europe/Central Asia | web | OSCE terms | to_verify | as issued | Decisions and monitoring |
| UCDP armed conflict + GED events | conflict | Global, 1946/1989-now | bulk/API (token reported) | CC BY 4.0 | verified | annual + candidate monthly | Conflict backbone |
| ACLED political violence events | conflict | Global | API with account/key | EULA; commercial licence; redistribution restricted | verified | weekly | Restricted: use only within EULA or exclude |
| Correlates of War | conflict | Global, 1816-now | bulk | Non-commercial reported; verify per dataset | verified | periodic | State-system history layer |
| SIPRI military expenditure / arms transfers | conflict | Global, 1949-now | bulk/web | Reproduction subject to permission except fair use | verified | annual | Cite/link only unless permission |
| GDELT events/news discovery | conflict | Global, 1979-now | bulk/API | Unrestricted with citation and link reported | verified | 15-min/daily | Discovery signal only; never fact alone |
| V-Dem democracy/governance | research | Global, 1789-now | bulk | CC BY-SA 4.0 reported; producer wording inconsistent in one audit | verified | annual | Governance layer; share-alike separate; re-verify at gate |
| IPU Parline parliaments | research | Global | API/bulk | CC BY-NC-SA 4.0 reported | verified | rolling | Parliament composition; non-commercial |
| Transparency International CPI | research | Global | bulk | CC BY 4.0 reported | verified | annual | Corruption perception indicator |
| OpenSanctions | conflict | Global | bulk/API | CC BY-NC 4.0 reported for bulk | verified | daily | Sanctions discovery; non-commercial gate |
| IEA energy data/reports | energy_climate | Global | web/bulk | IEA terms; many datasets restricted/paid | to_verify | monthly | Energy signals within terms; link where restricted |
| IRENA renewable statistics | energy_climate | Global | bulk/web | IRENA terms | to_verify | annual | Renewables indicators |
| Ember electricity data | energy_climate | Global | bulk | CC BY 4.0 reported | verified | monthly/annual | Electricity mix signals |
| US EIA energy data | energy_climate | US + international | API/bulk | Public domain (US government) reported | verified | daily/monthly | Energy prices and stocks |
| NOAA climate/weather data | energy_climate | Global | API/bulk | Public domain (US government) reported | verified | daily/monthly | Climate signals |
| NASA Earthdata / POWER | energy_climate | Global | API/bulk | Open data; per-collection terms | to_verify | daily | Earth observation signals |
| Copernicus (C3S/CAMS/Sentinel) | energy_climate | Global/Europe | API/bulk | Free, full and open with attribution (EU regulation/ECMWF terms) | verified | daily/monthly | Climate and land signals |
| CHIRPS rainfall | energy_climate | 60S-60N, 1981-now | bulk | CC0 per EARLY-ACT audit | verified | monthly | Rainfall early warning |
| Global Carbon Project | energy_climate | Global | bulk | Per-dataset terms | to_verify | annual | Emissions indicators |
| USGS earthquake/geology data | energy_climate | Global | API/bulk | Public domain reported; verify per product | to_verify | daily | Earthquake signals |
| OpenAQ air quality | energy_climate | Global stations | API | Per-source licences aggregated | to_verify | hourly/daily | Air-quality signals; licence per station source |
| ICJ cases/judgments | law_treaties | Global | web | ICJ terms; link-and-summarise | to_verify | as issued | Court decisions ledger |
| ICC cases/decisions | law_treaties | States parties | web | ICC terms | to_verify | as issued | Court decisions ledger |
| WTO dispute settlement | law_treaties | Members | web | WTO terms | to_verify | as issued | Trade dispute decisions |
| International IDEA electoral data | elections | Global | bulk/web | IDEA terms | to_verify | rolling | Election calendar/results context |
| IFES ElectionGuide | elections | Global | web | IFES terms | to_verify | rolling | Election dates discovery |
| ITU AI for Good / AI governance trackers | tech_space | Global | web | ITU terms | to_verify | rolling | AI policy signals |
| OECD AI Policy Observatory | tech_space | Global | web/API | OECD terms | to_verify | rolling | AI policy decisions |
| UNESCO AI ethics / readiness | tech_space | Global | web | UNESCO terms | to_verify | rolling | AI policy signals |
| ESA space data/missions | tech_space | Europe/global | API/web | ESA terms per product | to_verify | rolling | Space signals |
| NASA CNEOS / space objects | tech_space | Global | API | NASA open data terms | to_verify | daily | Near-Earth object signals |
| OpenAlex research graph | research | Global | API/bulk | CC0 reported; verify at gate | to_verify | daily | Research output signals |
| Crossref metadata | research | Global | API/bulk | Metadata reuse terms | to_verify | daily | Publication signals |
| Harvard Dataverse / research repositories | research | Global | API/bulk | Per-dataset licence | to_verify | rolling | Research datasets; licence gate per dataset |
| Natural Earth geography | research | Global | bulk | Public domain reported | verified | periodic | Map frame |
| OpenStreetMap | research | Global | bulk/API | ODbL; attribution and share-alike for derived databases | to_verify | daily | Infrastructure geography; ODbL gate |
| National CKAN open-data portals (pattern) | portals | Per country | API (CKAN) | Per-dataset licence in portal metadata | to_verify | daily | Discovery of national datasets |
| National open data portals, non-CKAN (pattern) | portals | Per country | API/web | Per-dataset licence | to_verify | daily | Discovery of national datasets |
| IATI aid/development activity data | portals | Global | API/bulk | Per-publisher licence | to_verify | daily | Aid decisions and flows |
| Foreign ministry statements (per-country pattern) | national_pattern | 249 frame entries | RSS/web; scrape only where terms/robots allow | Per-country terms; link-and-summarise default | to_verify | daily/monthly check | Each government's stated position |
| Head of government / presidency (pattern) | national_pattern | 249 frame entries | RSS/web | Per-country terms | to_verify | daily/monthly check | Executive decisions |
| Official gazette / legal journal (pattern) | national_pattern | 249 frame entries | web/bulk where offered | Per-country terms; law text rules vary | to_verify | daily/monthly check | Laws and decrees as enacted |
| Parliament bills/votes (pattern) | national_pattern | 249 frame entries | API/web | Per-parliament terms | to_verify | session/monthly | Bills, votes, questions |
| National statistics office (pattern) | national_pattern | 249 frame entries | API/bulk/SDMX | Per-office licence; many CC BY/OGL-like | to_verify | monthly | National indicators |
| Central bank (pattern) | national_pattern | 249 frame entries | API/RSS/web | Per-bank terms | to_verify | monthly | Rates, reserves, decisions |
| Finance ministry / budget (pattern) | national_pattern | 249 frame entries | web/bulk | Per-country terms | to_verify | budget cycle/monthly | Budgets and fiscal decisions |
| Defence ministry public statements (pattern) | national_pattern | 249 frame entries | RSS/web | Per-country terms; public policy level only | to_verify | monthly check | Posture statements; no operational detail |
| Health ministry / public health agency (pattern) | national_pattern | 249 frame entries | API/RSS/web | Per-country terms | to_verify | monthly | Health decisions and outbreaks |
| Education ministry (pattern) | national_pattern | 249 frame entries | web/bulk | Per-country terms | to_verify | termly/monthly | Education policy decisions |
| Energy ministry/regulator (pattern) | national_pattern | 249 frame entries | API/web | Per-country terms | to_verify | monthly | Energy decisions and prices |
| Environment ministry/met office (pattern) | national_pattern | 249 frame entries | API/RSS/web | Per-country terms | to_verify | monthly | Climate/environment decisions and warnings |
| Interior/migration authority (pattern) | national_pattern | 249 frame entries | web/bulk | Per-country terms | to_verify | monthly | Migration/border decisions and counts |
| Justice ministry / apex court (pattern) | national_pattern | 249 frame entries | web | Per-court terms | to_verify | monthly | Major judgments |
| Electoral commission (pattern) | national_pattern | 249 frame entries | web/bulk | Per-commission terms | to_verify | election cycle | Elections and results |
| National open data portal (pattern) | national_pattern | 249 frame entries | API | Per-dataset licence | to_verify | daily/monthly | Dataset discovery per country |
