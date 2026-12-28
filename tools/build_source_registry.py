# KP26 World Ledger: build source registry JSON + Markdown.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer
# Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Seed registry of source families. Licence status is honest: 'verified'
only where terms were checked in DATA_CATALOGUE.md or official-terms search
evidence on 2026-12-28; everything else is 'to_verify' and must pass the
licence gate before any ingestion. No scraping is performed by this tool."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKED = "2026-12-28"

# id, name, category, scope, sectors, access, licence, licence_status, cadence, monthly role
E = [
 # UN system and global bodies
 ("un_news", "UN News / UN press releases", "un_global", "Global", ["diplomacy"], "RSS/web", "UN terms; link-and-summarise", "to_verify", "daily", "Fresh decisions and statements discovery"),
 ("unsc", "UN Security Council documents & sanctions lists", "un_global", "Global", ["security", "sanctions"], "web/bulk lists", "UN terms; facts link-and-summarise", "to_verify", "as issued", "Sanctions and security decisions"),
 ("unga", "UN General Assembly resolutions & votes", "un_global", "Global", ["diplomacy", "law"], "web/bulk", "UN terms", "to_verify", "session", "Votes and resolutions ledger"),
 ("un_treaty", "UN Treaty Collection", "law_treaties", "Global", ["law", "diplomacy"], "web", "UN terms", "to_verify", "as deposited", "Treaty actions: sign/ratify/withdraw"),
 ("un_stats_sdg", "UN Statistics Division / SDG Global Database", "un_global", "Global", ["development", "economy"], "API/bulk", "UN terms; free use with attribution reported", "to_verify", "annual/rolling", "Indicator backbone"),
 ("un_desa_wpp", "UN DESA World Population Prospects", "un_global", "Global", ["population"], "bulk", "CC BY 3.0 IGO reported", "verified", "biennial", "Population denominators"),
 ("undp_hdi", "UNDP Human Development data", "un_global", "Global", ["development"], "bulk/API", "CC BY 3.0 IGO reported", "verified", "annual", "Development indicators"),
 ("unhcr", "UNHCR Refugee Data Finder", "migration", "Global", ["migration"], "API/bulk", "CC BY 4.0 unless marked otherwise", "verified", "annual/rolling", "Displacement numbers"),
 ("iom", "IOM migration data / Missing Migrants", "migration", "Global", ["migration"], "web/bulk", "IOM terms", "to_verify", "rolling", "Migration routes and deaths"),
 ("who_gho", "WHO Global Health Observatory", "health_food", "Global", ["health"], "API", "CC BY 4.0 reported", "verified", "rolling", "Health indicators"),
 ("who_don", "WHO Disease Outbreak News", "health_food", "Global", ["health"], "RSS/web", "WHO terms; non-commercial reported", "to_verify", "as issued", "Fresh health signals"),
 ("fao_faostat", "FAO FAOSTAT", "health_food", "Global", ["food", "agriculture"], "bulk/API", "CC BY 4.0 for FAO data reported", "verified", "annual/rolling", "Food and agriculture numbers"),
 ("fao_prices", "FAO Food Price Index", "health_food", "Global", ["food", "prices"], "web/bulk", "CC BY 4.0 per EARLY-ACT audit; raw not redistributed there", "verified", "monthly", "Monthly food-price signal"),
 ("wfp_hdx", "WFP food prices via HDX", "health_food", "About 90 countries", ["food", "prices"], "bulk via HDX", "CC BY-IGO per EARLY-ACT audit", "verified", "monthly", "Market price early warning"),
 ("ilo_ilostat", "ILO ILOSTAT", "un_global", "Global", ["labour", "economy"], "API/bulk", "CC BY 4.0 (data since 2023-05-03 reported)", "verified", "rolling", "Jobs and labour indicators"),
 ("unesco_uis", "UNESCO Institute for Statistics", "un_global", "Global", ["education", "culture"], "API/bulk", "CC BY-SA 4.0 reported", "verified", "annual", "Education indicators; share-alike kept separate"),
 ("unicef_data", "UNICEF Data", "un_global", "Global", ["health", "education"], "API/bulk", "UNICEF terms", "to_verify", "rolling", "Child health/education indicators"),
 ("unep", "UNEP environment data", "energy_climate", "Global", ["environment"], "web/API", "UNEP terms", "to_verify", "rolling", "Environment signals"),
 ("unodc", "UNODC data", "un_global", "Global", ["law", "security"], "web/bulk", "May copy/distribute with citation reported", "verified", "annual", "Crime and prison indicators"),
 ("unctadstat", "UNCTADstat", "economy_trade", "Global", ["trade", "economy"], "API/bulk", "CC BY 3.0 IGO reported", "verified", "rolling", "Trade and maritime indicators"),
 ("un_comtrade", "UN Comtrade", "economy_trade", "Global", ["trade"], "API", "Licence agreement: raw redistribution restricted; transformed free reported", "verified", "monthly/annual", "Bilateral trade; transform, do not re-host raw"),
 ("iaea_pris", "IAEA PRIS reactor database", "energy_climate", "Global", ["energy", "security"], "web", "IAEA terms", "to_verify", "rolling", "Nuclear capacity signals"),
 ("icao", "ICAO aviation data", "un_global", "Global", ["transport"], "web/API", "ICAO terms", "to_verify", "rolling", "Aviation signals"),
 ("imo", "IMO maritime data", "un_global", "Global", ["transport", "trade"], "web", "IMO terms", "to_verify", "rolling", "Shipping signals"),
 ("itu_datahub", "ITU DataHub", "tech_space", "Global", ["technology"], "API/bulk", "ITU terms; via World Bank CC BY reported", "to_verify", "annual", "Connectivity indicators"),
 ("wmo", "WMO weather/climate data", "energy_climate", "Global", ["climate"], "API/bulk", "WMO data policy; per-centre terms", "to_verify", "daily/monthly", "Weather and climate signals"),
 ("ocha_reliefweb", "OCHA ReliefWeb", "humanitarian", "Global", ["humanitarian", "disasters"], "API (approved appname) / HDX CSV", "API terms + source IP; HDX disasters CSV CC BY reported", "verified", "daily", "Fresh humanitarian reports; link-and-summarise"),
 ("ocha_hdx", "OCHA Humanitarian Data Exchange (HDX)", "humanitarian", "Global", ["humanitarian"], "API/bulk (CKAN)", "Per-dataset licence on HDX", "verified", "daily", "Humanitarian datasets; licence gate per dataset"),
 ("gdacs", "GDACS disaster alerts", "humanitarian", "Global", ["disasters"], "RSS/API", "GDACS terms with attribution reported", "to_verify", "as issued", "Fresh disaster signals"),
 # Global groupings and finance
 ("g20", "G20 declarations and documents", "groupings", "G20 members", ["diplomacy", "economy"], "web (rotating presidency site)", "Presidency terms; link-and-summarise", "to_verify", "summit/ministerial", "Summit decisions ledger"),
 ("g7", "G7 declarations", "groupings", "G7 members", ["diplomacy", "security"], "web", "Presidency terms", "to_verify", "summit", "Summit decisions ledger"),
 ("g5_brics", "BRICS / G5-style groupings declarations", "groupings", "Members", ["diplomacy", "trade"], "web", "Presidency terms", "to_verify", "summit", "Grouping decisions ledger"),
 ("imf_data", "IMF Data (WEO, IFS, GFS)", "economy_trade", "Global", ["economy", "finance"], "API/bulk", "IMF data terms: reuse with attribution; commercial permission; no bulk automated download without permission", "verified", "monthly/quarterly", "Macro indicators via API within terms"),
 ("world_bank_wdi", "World Bank WDI and Data Catalog", "economy_trade", "Global", ["economy", "development"], "API/bulk", "CC BY 4.0 default; third-party series keep own terms", "verified", "rolling", "Indicator backbone; per-series check"),
 ("world_bank_projects", "World Bank Projects / IATI files", "economy_trade", "Global", ["development"], "API/bulk", "CC BY 4.0 reported for catalog data", "verified", "rolling", "Development project decisions"),
 ("wto_data", "WTO Data / trade monitoring", "economy_trade", "Members", ["trade"], "API/web", "WTO terms", "to_verify", "rolling", "Trade measures and disputes"),
 ("bis_stats", "BIS statistics", "economy_trade", "Global", ["finance"], "bulk/API", "Use/reproduce with source cited, BIS terms", "verified", "monthly/quarterly", "Central-bank and finance signals"),
 ("oecd_data", "OECD Data Explorer", "economy_trade", "Members/partners", ["economy"], "API/bulk", "OECD terms; reuse clause to re-read at gate", "to_verify", "rolling", "Economy indicators"),
 ("cepii_baci", "CEPII BACI trade", "economy_trade", "Global", ["trade"], "bulk", "Not stated in doc read; verify", "to_verify", "annual, lagged", "Trade structure history"),
 ("owid", "Our World in Data", "research", "Global", ["multi-sector"], "Grapher CSV/API", "CC BY for OWID-produced; third-party keep producer licence", "verified", "rolling", "Processed indicators; per-series check"),
 ("maddison", "Maddison Project Database", "research", "169 countries, year 1-2022", ["economy", "history"], "Dataverse bulk", "CC BY 4.0; cite original papers", "verified", "periodic", "Origins-to-modern economy layer"),
 # Regional bodies
 ("eu_data", "data.europa.eu / EU open data", "regional", "EU + EFTA/candidates", ["multi-sector"], "API/bulk catalogue", "Per-dataset; Commission reuse generally CC BY 4.0", "verified", "daily", "European datasets; licence gate per dataset"),
 ("eurostat", "Eurostat", "regional", "EU/EFTA/candidates", ["economy", "society"], "API/bulk SDMX", "CC BY 4.0 editorial; statistical reuse with source; exceptions listed", "verified", "rolling", "European indicators"),
 ("ecb_data", "ECB Data Portal", "regional", "Euro area", ["finance"], "API/bulk", "ECB terms", "to_verify", "daily/monthly", "Euro finance signals"),
 ("council_eu", "European Council / Council conclusions", "regional", "EU", ["diplomacy", "policy"], "web/RSS", "EU reuse policy; check per document", "to_verify", "as issued", "EU decisions ledger"),
 ("au", "African Union decisions/communiques", "regional", "Africa", ["diplomacy", "security"], "web", "AU terms; link-and-summarise", "to_verify", "as issued", "AU decisions ledger"),
 ("asean", "ASEAN statements/declarations", "regional", "Southeast Asia", ["diplomacy", "trade"], "web", "ASEAN terms", "to_verify", "as issued", "ASEAN decisions ledger"),
 ("gcc", "GCC statements", "regional", "Gulf", ["diplomacy", "energy"], "web", "GCC terms", "to_verify", "as issued", "GCC decisions ledger"),
 ("oas", "OAS resolutions/data", "regional", "Americas", ["diplomacy", "law"], "web", "OAS terms", "to_verify", "as issued", "OAS decisions ledger"),
 ("pacific_forum", "Pacific Islands Forum communiques", "regional", "Pacific", ["diplomacy", "climate"], "web", "Forum terms", "to_verify", "as issued", "Pacific decisions ledger"),
 ("arab_league", "Arab League statements", "regional", "Arab states", ["diplomacy"], "web", "League terms", "to_verify", "as issued", "Decisions ledger"),
 ("sco", "Shanghai Cooperation Organisation declarations", "regional", "Members", ["security", "diplomacy"], "web", "SCO terms", "to_verify", "summit", "Decisions ledger"),
 ("nato", "NATO statements/decisions", "regional", "Members", ["security"], "web/RSS", "NATO terms; link-and-summarise", "to_verify", "as issued", "Alliance decisions ledger"),
 ("osce", "OSCE decisions/reports", "regional", "Europe/Central Asia", ["security", "law"], "web", "OSCE terms", "to_verify", "as issued", "Decisions and monitoring"),
 # Conflict, security, governance research
 ("ucdp", "UCDP armed conflict + GED events", "conflict", "Global, 1946/1989-now", ["security"], "bulk/API (token reported)", "CC BY 4.0", "verified", "annual + candidate monthly", "Conflict backbone"),
 ("acled", "ACLED political violence events", "conflict", "Global", ["security"], "API with account/key", "EULA; commercial licence; redistribution restricted", "verified", "weekly", "Restricted: use only within EULA or exclude"),
 ("cow", "Correlates of War", "conflict", "Global, 1816-now", ["security", "history"], "bulk", "Non-commercial reported; verify per dataset", "verified", "periodic", "State-system history layer"),
 ("sipri", "SIPRI military expenditure / arms transfers", "conflict", "Global, 1949-now", ["security"], "bulk/web", "Reproduction subject to permission except fair use", "verified", "annual", "Cite/link only unless permission"),
 ("gdelt", "GDELT events/news discovery", "conflict", "Global, 1979-now", ["multi-sector"], "bulk/API", "Unrestricted with citation and link reported", "verified", "15-min/daily", "Discovery signal only; never fact alone"),
 ("vdem", "V-Dem democracy/governance", "research", "Global, 1789-now", ["governance"], "bulk", "CC BY-SA 4.0 reported; producer wording inconsistent in one audit", "verified", "annual", "Governance layer; share-alike separate; re-verify at gate"),
 ("ipu_parline", "IPU Parline parliaments", "research", "Global", ["governance"], "API/bulk", "CC BY-NC-SA 4.0 reported", "verified", "rolling", "Parliament composition; non-commercial"),
 ("transparency_cpi", "Transparency International CPI", "research", "Global", ["governance"], "bulk", "CC BY 4.0 reported", "verified", "annual", "Corruption perception indicator"),
 ("opensanctions", "OpenSanctions", "conflict", "Global", ["sanctions"], "bulk/API", "CC BY-NC 4.0 reported for bulk", "verified", "daily", "Sanctions discovery; non-commercial gate"),
 # Energy, climate, earth
 ("iea", "IEA energy data/reports", "energy_climate", "Global", ["energy"], "web/bulk", "IEA terms; many datasets restricted/paid", "to_verify", "monthly", "Energy signals within terms; link where restricted"),
 ("irena", "IRENA renewable statistics", "energy_climate", "Global", ["energy"], "bulk/web", "IRENA terms", "to_verify", "annual", "Renewables indicators"),
 ("ember", "Ember electricity data", "energy_climate", "Global", ["energy"], "bulk", "CC BY 4.0 reported", "verified", "monthly/annual", "Electricity mix signals"),
 ("eia", "US EIA energy data", "energy_climate", "US + international", ["energy"], "API/bulk", "Public domain (US government) reported", "verified", "daily/monthly", "Energy prices and stocks"),
 ("noaa", "NOAA climate/weather data", "energy_climate", "Global", ["climate"], "API/bulk", "Public domain (US government) reported", "verified", "daily/monthly", "Climate signals"),
 ("nasa_earthdata", "NASA Earthdata / POWER", "energy_climate", "Global", ["climate", "space"], "API/bulk", "Open data; per-collection terms", "to_verify", "daily", "Earth observation signals"),
 ("copernicus", "Copernicus (C3S/CAMS/Sentinel)", "energy_climate", "Global/Europe", ["climate"], "API/bulk", "Free, full and open with attribution (EU regulation/ECMWF terms)", "verified", "daily/monthly", "Climate and land signals"),
 ("chirps", "CHIRPS rainfall", "energy_climate", "60S-60N, 1981-now", ["climate", "food"], "bulk", "CC0 per EARLY-ACT audit", "verified", "monthly", "Rainfall early warning"),
 ("global_carbon", "Global Carbon Project", "energy_climate", "Global", ["climate"], "bulk", "Per-dataset terms", "to_verify", "annual", "Emissions indicators"),
 ("usgs", "USGS earthquake/geology data", "energy_climate", "Global", ["disasters"], "API/bulk", "Public domain reported; verify per product", "to_verify", "daily", "Earthquake signals"),
 ("openaq", "OpenAQ air quality", "energy_climate", "Global stations", ["environment", "health"], "API", "Per-source licences aggregated", "to_verify", "hourly/daily", "Air-quality signals; licence per station source"),
 # Law, courts, elections
 ("icj", "ICJ cases/judgments", "law_treaties", "Global", ["law"], "web", "ICJ terms; link-and-summarise", "to_verify", "as issued", "Court decisions ledger"),
 ("icc", "ICC cases/decisions", "law_treaties", "States parties", ["law"], "web", "ICC terms", "to_verify", "as issued", "Court decisions ledger"),
 ("wto_disputes", "WTO dispute settlement", "law_treaties", "Members", ["trade", "law"], "web", "WTO terms", "to_verify", "as issued", "Trade dispute decisions"),
 ("idea_elections", "International IDEA electoral data", "elections", "Global", ["governance"], "bulk/web", "IDEA terms", "to_verify", "rolling", "Election calendar/results context"),
 ("ifes_electionguide", "IFES ElectionGuide", "elections", "Global", ["governance"], "web", "IFES terms", "to_verify", "rolling", "Election dates discovery"),
 # Tech, AI, space, research infrastructure
 ("itu_ai", "ITU AI for Good / AI governance trackers", "tech_space", "Global", ["technology", "ai"], "web", "ITU terms", "to_verify", "rolling", "AI policy signals"),
 ("oecd_ai", "OECD AI Policy Observatory", "tech_space", "Global", ["ai", "policy"], "web/API", "OECD terms", "to_verify", "rolling", "AI policy decisions"),
 ("unesco_ai", "UNESCO AI ethics / readiness", "tech_space", "Global", ["ai", "policy"], "web", "UNESCO terms", "to_verify", "rolling", "AI policy signals"),
 ("esa", "ESA space data/missions", "tech_space", "Europe/global", ["space"], "API/web", "ESA terms per product", "to_verify", "rolling", "Space signals"),
 ("cneos", "NASA CNEOS / space objects", "tech_space", "Global", ["space"], "API", "NASA open data terms", "to_verify", "daily", "Near-Earth object signals"),
 ("openalex", "OpenAlex research graph", "research", "Global", ["research"], "API/bulk", "CC0 reported; verify at gate", "to_verify", "daily", "Research output signals"),
 ("crossref", "Crossref metadata", "research", "Global", ["research"], "API/bulk", "Metadata reuse terms", "to_verify", "daily", "Publication signals"),
 ("dataverse", "Harvard Dataverse / research repositories", "research", "Global", ["research"], "API/bulk", "Per-dataset licence", "to_verify", "rolling", "Research datasets; licence gate per dataset"),
 ("natural_earth", "Natural Earth geography", "research", "Global", ["geography"], "bulk", "Public domain reported", "verified", "periodic", "Map frame"),
 ("osm", "OpenStreetMap", "research", "Global", ["geography", "infrastructure"], "bulk/API", "ODbL; attribution and share-alike for derived databases", "to_verify", "daily", "Infrastructure geography; ODbL gate"),
 # Open data portals (catalogues of catalogues)
 ("ckan_portals", "National CKAN open-data portals (pattern)", "portals", "Per country", ["multi-sector"], "API (CKAN)", "Per-dataset licence in portal metadata", "to_verify", "daily", "Discovery of national datasets"),
 ("data_gov_pattern", "National open data portals, non-CKAN (pattern)", "portals", "Per country", ["multi-sector"], "API/web", "Per-dataset licence", "to_verify", "daily", "Discovery of national datasets"),
 ("iati", "IATI aid/development activity data", "portals", "Global", ["development"], "API/bulk", "Per-publisher licence", "to_verify", "daily", "Aid decisions and flows"),
 # Per-country official pattern (endpoints, counted in model below)
 ("nat_foreign_ministry", "Foreign ministry statements (per-country pattern)", "national_pattern", "249 frame entries", ["diplomacy"], "RSS/web; scrape only where terms/robots allow", "Per-country terms; link-and-summarise default", "to_verify", "daily/monthly check", "Each government's stated position"),
 ("nat_head_government", "Head of government / presidency (pattern)", "national_pattern", "249 frame entries", ["policy"], "RSS/web", "Per-country terms", "to_verify", "daily/monthly check", "Executive decisions"),
 ("nat_gazette", "Official gazette / legal journal (pattern)", "national_pattern", "249 frame entries", ["law", "policy"], "web/bulk where offered", "Per-country terms; law text rules vary", "to_verify", "daily/monthly check", "Laws and decrees as enacted"),
 ("nat_parliament", "Parliament bills/votes (pattern)", "national_pattern", "249 frame entries", ["law", "governance"], "API/web", "Per-parliament terms", "to_verify", "session/monthly", "Bills, votes, questions"),
 ("nat_statistics", "National statistics office (pattern)", "national_pattern", "249 frame entries", ["economy", "society"], "API/bulk/SDMX", "Per-office licence; many CC BY/OGL-like", "to_verify", "monthly", "National indicators"),
 ("nat_central_bank", "Central bank (pattern)", "national_pattern", "249 frame entries", ["finance"], "API/RSS/web", "Per-bank terms", "to_verify", "monthly", "Rates, reserves, decisions"),
 ("nat_finance_ministry", "Finance ministry / budget (pattern)", "national_pattern", "249 frame entries", ["economy", "budgets"], "web/bulk", "Per-country terms", "to_verify", "budget cycle/monthly", "Budgets and fiscal decisions"),
 ("nat_defence", "Defence ministry public statements (pattern)", "national_pattern", "249 frame entries", ["security"], "RSS/web", "Per-country terms; public policy level only", "to_verify", "monthly check", "Posture statements; no operational detail"),
 ("nat_health", "Health ministry / public health agency (pattern)", "national_pattern", "249 frame entries", ["health"], "API/RSS/web", "Per-country terms", "to_verify", "monthly", "Health decisions and outbreaks"),
 ("nat_education", "Education ministry (pattern)", "national_pattern", "249 frame entries", ["education"], "web/bulk", "Per-country terms", "to_verify", "termly/monthly", "Education policy decisions"),
 ("nat_energy", "Energy ministry/regulator (pattern)", "national_pattern", "249 frame entries", ["energy"], "API/web", "Per-country terms", "to_verify", "monthly", "Energy decisions and prices"),
 ("nat_environment", "Environment ministry/met office (pattern)", "national_pattern", "249 frame entries", ["climate", "environment"], "API/RSS/web", "Per-country terms", "to_verify", "monthly", "Climate/environment decisions and warnings"),
 ("nat_interior_migration", "Interior/migration authority (pattern)", "national_pattern", "249 frame entries", ["migration", "security"], "web/bulk", "Per-country terms", "to_verify", "monthly", "Migration/border decisions and counts"),
 ("nat_justice_courts", "Justice ministry / apex court (pattern)", "national_pattern", "249 frame entries", ["law"], "web", "Per-court terms", "to_verify", "monthly", "Major judgments"),
 ("nat_electoral", "Electoral commission (pattern)", "national_pattern", "249 frame entries", ["governance"], "web/bulk", "Per-commission terms", "to_verify", "election cycle", "Elections and results"),
 ("nat_open_data", "National open data portal (pattern)", "national_pattern", "249 frame entries", ["multi-sector"], "API", "Per-dataset licence", "to_verify", "daily/monthly", "Dataset discovery per country"),
]

PER_COUNTRY_TYPES = [e[0] for e in E if e[2] == "national_pattern"]
FRAME = 249

def counting_model():
    core_types = len(PER_COUNTRY_TYPES)
    core = FRAME * core_types
    agencies_per_country = 30  # scenario assumption, labelled estimate
    agencies = FRAME * agencies_per_country
    cities = 10000  # scenario assumption
    universities = 5000  # scenario assumption
    subnational = 20000  # scenario assumption: states/provinces/municipalities feeds
    scenario_total = core + agencies + cities + universities + subnational
    return {
        "frame_entries": FRAME,
        "per_country_core_types": core_types,
        "per_country_core_type_ids": PER_COUNTRY_TYPES,
        "core_endpoints_estimate": core,
        "core_maths": f"{FRAME} frame entries x {core_types} core official source types = {core} endpoints (pattern estimate; not every entry has every institution)",
        "scenario_assumptions": {
            "extra_agencies_per_country": agencies_per_country,
            "extra_agencies_endpoints": agencies,
            "city_feeds": cities,
            "university_feeds": universities,
            "subnational_feeds": subnational,
        },
        "scenario_total_endpoints_estimate": scenario_total,
        "scenario_maths": f"{core} core + {agencies} agencies ({FRAME}x{agencies_per_country}) + {cities} cities + {universities} universities + {subnational} subnational = {scenario_total} endpoints (scenario estimate, assumptions labelled)",
        "hundred_k_maths": f"100,000 endpoints / {FRAME} frame entries = {100000/FRAME:.1f} endpoints per entry on average; reachable only counting pages/feeds/sub-agencies/cities, never as distinct global databases",
        "honesty": "Seed registry counts source families. Endpoints/feeds/pages are a different unit from organisations and datasets and must never be inflated into one another. No 10,000 or 100,000 verified-source claim is made.",
    }

def main():
    entries = []
    for (sid, name, cat, scope, sectors, access, licence, status, cadence, role) in E:
        entries.append({
            "id": sid, "name": name, "category": cat, "scope": scope,
            "sectors": sectors, "access_type": access, "licence": licence,
            "licence_status": status, "cadence": cadence,
            "monthly_role": role, "checked_date": CHECKED,
            "ingestion_gate": "licence_verified" if status == "verified" else "licence_to_verify_before_ingestion",
        })
    by_status = {}
    by_category = {}
    for e in entries:
        by_status[e["licence_status"]] = by_status.get(e["licence_status"], 0) + 1
        by_category[e["category"]] = by_category.get(e["category"], 0) + 1
    registry = {
        "checked_date": CHECKED,
        "unit": "source families (organisations/dataset families/patterns), not endpoints",
        "seed_count": len(entries),
        "counts_by_licence_status": by_status,
        "counts_by_category": by_category,
        "counting_model": counting_model(),
        "pipeline": [
            "1 Watchlist: registry entries with cadence and licence gate status",
            "2 Fetch: official API/bulk/RSS first; scrape only where robots and terms allow, rate-limited, identified agent",
            "3 Licence gate: verified terms archived with date; to_verify sources are link-and-summarise only until cleared",
            "4 Change detection: hash new items; dedupe by source id + date + title hash",
            "5 Claim labelling: fact/official_claim/report/inference/forecast/unknown with claim IDs",
            "6 Fresh panel: this month's decisions with sector and effect chain",
            "7 Forecast scoring: due 3m/6m/1-5y forecasts scored against baselines",
            "8 Snapshot seal: SHA-256 manifest; precomputed monthly view + fresh deltas for instant clear view",
        ],
        "scraping_rules": [
            "Official APIs, bulk downloads and RSS before any scraping",
            "Respect robots.txt, terms of use and rate limits; identify the agent; cache politely",
            "Link-and-summarise where reuse is restricted; never republish restricted text wholesale",
            "No paywall or access-control circumvention; no personal data; public policy level only for security sources",
            "Archive licence/terms snapshot and checked date for every ingested source",
        ],
        "entries": entries,
    }
    out = ROOT / "data" / "source_registry.json"
    out.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    cm = registry["counting_model"]
    lines = [
        "# Source registry — double-checked seed and counting model", "",
        "Author: KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X",
        "Affiliations: (1) MSc Artificial Intelligence student, Department of Computer",
        "Science, Brunel University London, UK; (2) Independent researcher.",
        "Conducted independently; not an official Brunel University London project.", "",
        f"Checked: {CHECKED}. Private prototype. Registry data: `data/source_registry.json`",
        "(regenerate with `python3 tools/build_source_registry.py`).", "",
        "## Counting honesty first", "",
        f"- **Verified seed: {len(entries)} source families** "
        f"({by_status.get('verified',0)} licence-verified, {by_status.get('to_verify',0)} to-verify).",
        "- A source family is not an endpoint. Organisations, datasets and",
        "  endpoints/feeds/pages are three different units; never inflate one into another.",
        f"- Core pattern estimate: {cm['core_maths']}.",
        f"- Wider scenario estimate: {cm['scenario_maths']}.",
        f"- {cm['hundred_k_maths']}.",
        "- Distinct global databases are far fewer than endpoints. No 10,000 or",
        "  100,000 verified-source claim is made anywhere in this project.", "",
        "## Licence gate", "",
        "`verified` means terms evidence was checked (DATA_CATALOGUE.md audit or",
        "official-terms search evidence, 2026-12-28). `to_verify` sources may be",
        "linked and summarised only until their terms are read and archived.",
        "MIT/CC/public terms apply only as each source actually grants them.", "",
        "## Monthly living-architecture pipeline", "",
    ]
    lines += [f"- {s}" for s in registry["pipeline"]]
    lines += ["", "Scraping rules:", ""]
    lines += [f"- {s}" for s in registry["scraping_rules"]]
    lines += ["", "## Seed registry", "",
              "| Source family | Category | Scope | Access | Licence | Status | Cadence | Monthly role |",
              "|---|---|---|---|---|---|---|---|"]
    for e in entries:
        lines.append("| {name} | {category} | {scope} | {access_type} | {licence} | {licence_status} | {cadence} | {monthly_role} |".format(**e))
    lines.append("")
    (ROOT / "docs" / "SOURCE_REGISTRY.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"registry seed={len(entries)} verified={by_status.get('verified',0)} "
          f"to_verify={by_status.get('to_verify',0)} core_endpoints_est={cm['core_endpoints_estimate']} "
          f"scenario_endpoints_est={cm['scenario_total_endpoints_estimate']}")

if __name__ == "__main__":
    main()
