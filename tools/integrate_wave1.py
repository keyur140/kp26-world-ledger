# KP26 World Ledger: all-data integration wave 1 (2026-12-29).
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
"""Integrate staging waves A-F (/tmp/wl-wave-*/manifest.json, all read)
into licence-sorted buckets. Private, local only: no push, no OSF.

Buckets: data/bulk/<source>/ licence-clear processed data;
data/bulk_sa/<source>/ ShareAlike (V-Dem, UNESCO UIS) kept separate;
data/quarantine_nc/<source>/ non-commercial (UNGA, UNSC, IPU,
OpenSanctions) NOT for commercial redistribution. Refused/link-only
sources are documented in docs/REFUSALS.md, never stored.
Raw duplicates are excluded where a processed file exists. Every
stored file must be <50 MB. Output: data/bulk_index.json provenance
graph (value file -> source, licence, hash, retrieved date).
Re-running overwrites the same destinations deterministically
(converted gzip uses mtime=0); staging paths are recorded, not needed
after integration.
"""
import gzip
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 50_000_000
RETRIEVED = "2026-12-29"

# source, bucket, licence, sectors, coverage, denominator, gap, files
# files: (staging path, destination name, rows_or_None, note)
# Destination ending .gz from a non-.gz staging file = gzip-convert.
SOURCES = [
    ("world_bank", "bulk",
     "CC BY 4.0 (World Bank default; per-series primary-source gate; "
     "tier-2 sub-dataset labels not individually re-verified)",
     ["economy", "trade", "energy", "education", "budgets",
      "infrastructure", "demographics", "law"],
     "492 accepted series (286 tier1 + 206 tier2) of 1,498 catalogue; "
     "2,578,510 values; 266 entity rows/series; years 1960-2025 "
     "(0 series with 2026; vintage 2026-12-16); WB Projects 22,525 "
     "unique of 22,729 returned",
     "1,498 WDI catalogue series x 296 entities x 67 requested years "
     "= 9,757,344 cells; present 2,578,510 (missing 73.57%)",
     "978 third-party + 28 joint/NC series refused, values never "
     "fetched; no 2026 observations; projects licence label not "
     "directly read; IATI file not fetched",
     [("/tmp/wl-wave-a/processed/wdi_values.json.gz", "wdi_values.json.gz", 2578510, "values"),
      ("/tmp/wl-wave-a/processed/wdi_indicator_catalogue.json.gz", "wdi_indicator_catalogue.json.gz", 1498, "catalogue series"),
      ("/tmp/wl-wave-a/processed/refused_series.json.gz", "refused_series.json.gz", 1006, "refused series metadata"),
      ("/tmp/wl-wave-a/processed/wb_projects.json.gz", "wb_projects.json.gz", 22525, "unique projects"),
      ("/tmp/wl-wave-a/manifest.json", "manifest_wave_a.json.gz", None, "staging manifest copy")]),
    ("un_sdg", "bulk",
     "UNdata terms (cite UNdata); per-series custodian terms retained "
     "- conditional, check custodian before frozen redistribution",
     ["economy", "health", "education", "energy", "climate", "food",
      "water", "technology", "migration", "law", "infrastructure",
      "demographics"],
     "235 first-series-per-indicator of 713 series / 251 indicators; "
     "1,571,646 rows; 336 geo codes; years 1963-2026; release 2026.Q4.G.01",
     "713 series / 251 indicators / 460 geo areas",
     "Other series per indicator not downloaded; 12 series truncated "
     "at 8 MB in staging (listed in manifest); custodian terms per "
     "series must be checked before frozen redistribution",
     [("/tmp/wl-wave-b/processed/un_sdg.csv.gz", "un_sdg.csv.gz", 1571646, "rows"),
      ("/tmp/wl-wave-b/manifest.json", "manifest_wave_b.json.gz", None, "staging manifest copy")]),
    ("who_gho", "bulk",
     "CC BY 4.0 unless otherwise indicated + WHO additional terms; "
     "third-party-credited datasets excluded - per-indicator check owed",
     ["health", "water"],
     "18 indicators with COUNTRY rows of 26 chosen / 3,099 catalogue; "
     "176,466 rows; 230 countries; years 1931-2025",
     "3,099 GHO indicators",
     "Full catalogue not downloaded; 8 chosen indicators returned 0 "
     "COUNTRY rows; some matches are availability/legislation proxies, "
     "not headline rates; no 2026 rows",
     [("/tmp/wl-wave-b/processed/who_gho.csv.gz", "who_gho.csv.gz", 176466, "rows"),
      ("/tmp/wl-wave-b/manifest.json", "manifest_wave_b.json.gz", None, "staging manifest copy")]),
    ("ilo_ilostat", "bulk",
     "CC BY 4.0 for databases/datasets published as of 3 May 2023 "
     "(excludes restricted microdata)",
     ["economy", "demographics"],
     "11 indicator codes salvaged of 15 chosen; 2,291,828 rows; "
     "321 geo codes; years 1946-2026",
     "ILOSTAT TOC indicator ids (full catalogue not downloaded)",
     "PARTIAL: 2 indicators lost in gzip tail, 1 partial/absent, 1 not "
     "downloaded; full ILOSTAT not downloaded; modelled vs reported "
     "labelling per series required",
     [("/tmp/wl-wave-b/processed/ilo_ilostat.csv.gz", "ilo_ilostat.csv.gz", 2291828, "rows"),
      ("/tmp/wl-wave-b/raw/ilo_ilostat_toc.csv.gz", "ilo_ilostat_toc.csv.gz", None, "catalogue TOC (no processed equivalent)"),
      ("/tmp/wl-wave-b/manifest.json", "manifest_wave_b.json.gz", None, "staging manifest copy")]),
    ("unesco_uis", "bulk_sa",
     "CC BY-SA 4.0 (ShareAlike - separate SA layer, see SA_NOTICE.md)",
     ["education", "technology"],
     "13 indicators of 5,556 catalogue; 102,739 rows; 466 geo units; "
     "years 1970-2026",
     "5,556 UIS indicators",
     "Full catalogue/BDDS not downloaded; keyword selection skewed "
     "male/disability-parity variants, not both-sex totals - reselect "
     "before freeze",
     [("/tmp/wl-wave-b/processed/unesco_uis.csv.gz", "unesco_uis.csv.gz", 102739, "rows"),
      ("/tmp/wl-wave-b/manifest.json", "manifest_wave_b.json.gz", None, "staging manifest copy")]),
    ("ucdp", "bulk",
     "CC BY 4.0 (cite per-dataset publications, e.g. GED: Sundberg & "
     "Melander 2013; Davies, Pettersson & Oberg 2026)",
     ["conflict", "military"],
     "GED 26.1: 417,968 events, 126 countries, years 1989-2025, "
     "deaths_best total 4,257,891; country-year-type aggregate 3,999 "
     "rows; preliminary Candidate 2026 Jan-Nov union 21,230 unique ids "
     "(Dec 2026 not released); 8 companion datasets",
     "All UCDP GED events 1989-2025 + preliminary 2026 candidates",
     "2026 only preliminary candidate events, may be revised/dropped; "
     "Dec 2026 absent; candidate files overlap - never sum file rows",
     [("/tmp/wl-wave-c/ucdp/ged261_country_year_type.csv.gz", "ged261_country_year_type.csv.gz", 3999, "aggregate rows"),
      ("/tmp/wl-wave-c/ucdp/ged261-csv.zip", "ged261-csv.zip", 417968, "GED events (no processed event-level equivalent)"),
      ("/tmp/wl-wave-c/ucdp/candidate-2026-01-09.csv", "candidate-2026-01-09.csv.gz", 16633, "preliminary 2026 events Jan-Sep"),
      ("/tmp/wl-wave-c/ucdp/candidate-2026-10.csv", "candidate-2026-10.csv.gz", 2418, "preliminary events to Oct"),
      ("/tmp/wl-wave-c/ucdp/candidate-2026-11.csv", "candidate-2026-11.csv.gz", 2211, "preliminary events to Nov"),
      ("/tmp/wl-wave-c/ucdp/organizedviolencecy-261-csv.zip", "organizedviolencecy-261-csv.zip", 7132, "rows"),
      ("/tmp/wl-wave-c/ucdp/ucdp-actor-261-csv.zip", "ucdp-actor-261-csv.zip", 1987, "rows"),
      ("/tmp/wl-wave-c/ucdp/ucdp-brd-conf-261-csv.zip", "ucdp-brd-conf-261-csv.zip", 1650, "rows"),
      ("/tmp/wl-wave-c/ucdp/ucdp-brd-dyadic-261-csv.zip", "ucdp-brd-dyadic-261-csv.zip", 2081, "rows"),
      ("/tmp/wl-wave-c/ucdp/ucdp-dyadic-261-csv.zip", "ucdp-dyadic-261-csv.zip", 3518, "rows"),
      ("/tmp/wl-wave-c/ucdp/ucdp-nonstate-261-csv.zip", "ucdp-nonstate-261-csv.zip", 1821, "rows"),
      ("/tmp/wl-wave-c/ucdp/ucdp-onesided-261-csv.zip", "ucdp-onesided-261-csv.zip", 1408, "rows"),
      ("/tmp/wl-wave-c/ucdp/ucdp-prio-acd-261-csv.zip", "ucdp-prio-acd-261-csv.zip", None, "PRIO ACD companion"),
      ("/tmp/wl-wave-c/manifest.json", "manifest_wave_c.json.gz", None, "staging manifest copy")]),
    ("gdelt", "bulk",
     "Unrestricted with citation (GDELT terms)",
     ["conflict", "culture", "technology"],
     "Official norm aggregates only: yearly 49 rows, yearly-country "
     "12,152 rows, monthly-country (see file); years 1979-2026 plus "
     "anomalous 1920 rows; no header row in source files",
     "Norm-file counts only - NOT the full GDELT event population",
     "Event-code sample aborted (42/48 quarterly days, 5,272,697 "
     "events, aggregate not retained; 20250701 file HTTP 404); must "
     "re-run with checkpointing; no extrapolation from norm counts",
     [("/tmp/wl-wave-c/gdelt/norm_yearly.csv", "norm_yearly.csv.gz", 49, "rows, no header"),
      ("/tmp/wl-wave-c/gdelt/norm_yearly_country.csv.gz", "norm_yearly_country.csv.gz", 12152, "rows, no header"),
      ("/tmp/wl-wave-c/gdelt/norm_monthly_country.csv.gz", "norm_monthly_country.csv.gz", None, "rows, no header"),
      ("/tmp/wl-wave-c/manifest.json", "manifest_wave_c.json.gz", None, "staging manifest copy")]),
    ("vdem", "bulk_sa",
     "CC BY-SA 4.0 (ShareAlike - separate SA layer, see SA_NOTICE.md); "
     "Country-Year Core v16, DOI 10.23696/vdemds26",
     ["law", "elections", "culture"],
     "28,092 country-years; 202 entities; 1,908 columns; years "
     "1789-2025; 0 rows for 2026",
     "202 country_text_id entities (not the 249 frame)",
     "No 2026 values (next release expected Mar 2027); Full+Others "
     "deliberately not taken (62 other-source indicators)",
     [("/tmp/wl-wave-d/vdem/V-Dem-CY-Core-v16_csv.zip", "V-Dem-CY-Core-v16_csv.zip", 28092, "country-years"),
      ("/tmp/wl-wave-d/manifest.json", "manifest_wave_d.json.gz", None, "staging manifest copy")]),
    ("owid", "bulk",
     "CC BY 4.0 for OWID-produced data only; third-party compilations "
     "refused (energy/co2 deleted in staging, codebook kept as evidence)",
     ["demographics"],
     "OWID-produced continents/regions only: 272 rows, year 2023",
     "272 region rows (2023)",
     "No OWID time series to 2026 staged under strict rule; "
     "per-indicator licence audit needed before any compilation enters",
     [("/tmp/wl-wave-d/owid/continents-according-to-our-world-in-data.csv", "continents.csv.gz", 272, "rows"),
      ("/tmp/wl-wave-d/owid/owid_energy.codebook.csv", "owid_energy_codebook_REFUSAL_EVIDENCE.csv.gz", None, "refusal evidence, not values"),
      ("/tmp/wl-wave-d/owid/owid_energy.sources.csv", "owid_energy_sources_REFUSAL_EVIDENCE.csv.gz", None, "refusal evidence, not values"),
      ("/tmp/wl-wave-d/manifest.json", "manifest_wave_d.json.gz", None, "staging manifest copy")]),
    ("unhcr", "bulk",
     "CC BY 4.0 (UNHCR Terms of Use for Datasets; third-party "
     "IDMC/UNRWA series excluded - population endpoint only)",
     ["migration"],
     "By asylum 7,980 records / 196 entities; by origin 7,824 / 216; "
     "years 1951-2026 (2026 rows: 178 asylum, 206 origin, provisional)",
     "196 asylum / 216 origin entities",
     "2026 rows provisional/revisable; entity sets differ; stateless/"
     "IDP fields as published",
     [("/tmp/wl-wave-d/unhcr/population_by_asylum_1951-2026.json", "population_by_asylum_1951-2026.json.gz", 7980, "records"),
      ("/tmp/wl-wave-d/unhcr/population_by_origin_1951-2026.json", "population_by_origin_1951-2026.json.gz", 7824, "records"),
      ("/tmp/wl-wave-d/manifest.json", "manifest_wave_d.json.gz", None, "staging manifest copy")]),
    ("undp_hdi", "bulk",
     "CC BY 3.0 IGO (HDR26 composite indices)",
     ["health", "education", "economy", "demographics"],
     "206 rows x 1,184 columns; years 1990-2025; HDI non-empty 204 "
     "in 2025, 156 in 1990",
     "206 entities",
     "No 2026 HDI; whole series recalculated each report - never "
     "splice vintages",
     [("/tmp/wl-wave-d/undp/HDR26_Composite_indices_complete_time_series.csv", "HDR26_Composite_indices_complete_time_series.csv.gz", 206, "rows"),
      ("/tmp/wl-wave-d/undp/HDR26_Composite_indices_metadata.xlsx", "HDR26_Composite_indices_metadata.xlsx", None, "metadata workbook"),
      ("/tmp/wl-wave-d/manifest.json", "manifest_wave_d.json.gz", None, "staging manifest copy")]),
    ("un_wpp", "bulk",
     "CC BY 3.0 IGO (UN DESA WPP2024)",
     ["demographics", "migration", "health"],
     "84,360 rows; 553 locations (237 country/area); 67 columns; "
     "years 1950-2101 in file (estimates 1950-2023; 2024-2026 are "
     "medium-variant PROJECTIONS, never observed; >2026 also "
     "projections, labelled, not ledger observations)",
     "553 locations all types / 237 country-area",
     "Jan 2026 interim Togo correction not in file; WPP2027 due 2027",
     [("/tmp/wl-wave-d/wpp/WPP2024_Demographic_Indicators_Medium.csv.gz", "WPP2024_Demographic_Indicators_Medium.csv.gz", 84360, "rows"),
      ("/tmp/wl-wave-d/manifest.json", "manifest_wave_d.json.gz", None, "staging manifest copy")]),
    ("ember", "bulk",
     "CC BY 4.0 (Ember electricity data)",
     ["energy", "climate"],
     "Yearly 104,169 rows, 224 areas (209 ISO3), 1985-2025; monthly "
     "188,817 rows, 99 areas, 1998-12 to 2026-11",
     "224 yearly areas incl. regions/aggregates",
     "Yearly every-country only to 2025; 2026 monthly subset (99 "
     "areas) only, latest period may be partial; sub-national/price "
     "files not taken. Wave-D raw CSV duplicates excluded.",
     [("/tmp/wl-wave-f/raw/ember_yearly_global.csv.gz", "ember_yearly_global.csv.gz", 104169, "rows"),
      ("/tmp/wl-wave-f/raw/ember_monthly_global.csv.gz", "ember_monthly_global.csv.gz", 188817, "rows"),
      ("/tmp/wl-wave-f/manifest.json", "manifest_wave_f.json.gz", None, "staging manifest copy")]),
    ("noaa", "bulk",
     "Public domain (US government) / CC0-1.0 waiver for NOAA-produced "
     "data; attribution requested",
     ["climate"],
     "Global CO2 monthly 1979-01..2026-09 (573), Mauna Loa CO2 (825), "
     "global CH4 1983-07..2026-08 (518), NCEI global temp anomaly "
     "1850-2025 (176 values); GHCN station inventory 133,041 stations, "
     "218 inventory country codes, span 1763-2026 (inventory only)",
     "Global series + GHCN inventory; country denominator N/A",
     "Daily observations (>100 GB) and GSOM/GSOY values NOT frozen; "
     "inventory proves series existence, not values",
     [("/tmp/wl-wave-d/noaa/co2_mm_gl.csv", "co2_mm_gl.csv.gz", 573, "months"),
      ("/tmp/wl-wave-d/noaa/co2_mm_mlo.csv", "co2_mm_mlo.csv.gz", 825, "months"),
      ("/tmp/wl-wave-d/noaa/ch4_mm_gl.csv", "ch4_mm_gl.csv.gz", 518, "months"),
      ("/tmp/wl-wave-d/noaa/ncei_global_land_ocean_1850-2026.csv", "ncei_global_land_ocean_1850-2026.csv.gz", 176, "years"),
      ("/tmp/wl-wave-f/raw/noaa_ghcnd_stations.txt.gz", "noaa_ghcnd_stations.txt.gz", 133041, "stations"),
      ("/tmp/wl-wave-f/raw/noaa_ghcnd_countries.txt.gz", "noaa_ghcnd_countries.txt.gz", 219, "lines"),
      ("/tmp/wl-wave-f/aggregates/noaa_ghcnd_inventory_by_country_element.csv", "noaa_ghcnd_inventory_by_country_element.csv.gz", 219, "lines incl header"),
      ("/tmp/wl-wave-d/manifest.json", "manifest_wave_d.json.gz", None, "staging manifest copy"),
      ("/tmp/wl-wave-f/manifest.json", "manifest_wave_f.json.gz", None, "staging manifest copy")]),
    ("natural_earth", "bulk",
     "Public domain (Natural Earth, no permission/credit required)",
     ["infrastructure", "demographics"],
     "Admin-0 countries v5.1.1: 110m 177 features, 50m 242 features",
     "242 features at 50m (not the 249 frame)",
     "Boundaries de facto; 110m omits small states; neither scale "
     "reaches 249 - mapping pass still owed",
     [("/tmp/wl-wave-d/naturalearth/ne_110m_admin_0_countries.zip", "ne_110m_admin_0_countries.zip", 177, "features"),
      ("/tmp/wl-wave-d/naturalearth/ne_50m_admin_0_countries.zip", "ne_50m_admin_0_countries.zip", 242, "features"),
      ("/tmp/wl-wave-d/manifest.json", "manifest_wave_d.json.gz", None, "staging manifest copy")]),
    ("nasa_power", "bulk",
     "CC BY 4.0 as treated in staging (NASA open data CC0 / POWER "
     "CC BY 4.0 listings; attribution NASA Langley POWER)",
     ["climate", "energy", "food", "water"],
     "488,520 monthly rows; 173 countries sampled; 1981-01..2026-12; "
     "5 parameters; 7,788 fill/missing values (<= -900)",
     "177 Natural Earth 110m polygons; 173 sampled",
     "ONE bbox-centre point per country - NOT capital/area/population-"
     "weighted national mean; small islands absent; Dec 2026 may be fill",
     [("/tmp/wl-wave-f/aggregates/nasa_power_monthly_country_sample_points_1981_2026.csv.gz", "nasa_power_monthly_country_sample_points_1981_2026.csv.gz", 488520, "rows"),
      ("/tmp/wl-wave-f/aggregates/country_sampling_points_naturalearth110m.csv", "country_sampling_points_naturalearth110m.csv.gz", None, "sampling points"),
      ("/tmp/wl-wave-f/manifest.json", "manifest_wave_f.json.gz", None, "staging manifest copy")]),
    ("wfp_food_prices", "bulk",
     "CC BY-IGO 3.0 (HDX verified)",
     ["food", "economy"],
     "Reference files only: 1,218 commodities, 128 currencies; yearly "
     "price aggregate NOT completed (stream killed at 2005)",
     "WFP-monitored countries/markets only",
     "1990-2026 price aggregate absent; markets reference not fetched; "
     "rerun streaming to finish - food prices are a gap, not data",
     [("/tmp/wl-wave-f/raw/wfp_Global_WFP_commodities.csv.gz", "wfp_commodities.csv.gz", 1218, "rows"),
      ("/tmp/wl-wave-f/raw/wfp_Global_WFP_currencies.csv.gz", "wfp_currencies.csv.gz", 128, "rows"),
      ("/tmp/wl-wave-f/manifest.json", "manifest_wave_f.json.gz", None, "staging manifest copy")]),
    ("cr_unsc", "bulk",
     "CC0 1.0 (CR-UNSC meta supplement; third-party derived from UN "
     "Digital Library)",
     ["law", "conflict"],
     "2,815 UNSC resolutions metadata, res 1-2815, to Aug 2026",
     "2,815 resolutions",
     "Metadata only, to Aug 2026; official votes are NC quarantine "
     "(see quarantine_nc/unsc)",
     [("/tmp/wl-wave-e/raw/cr_unsc_all_csv_meta.zip", "cr_unsc_all_csv_meta.zip", 2815, "resolutions"),
      ("/tmp/wl-wave-e/processed/cr_unsc_meta_counts.json", "cr_unsc_meta_counts.json.gz", None, "counts"),
      ("/tmp/wl-wave-e/manifest.json", "manifest_wave_e.json.gz", None, "staging manifest copy")]),
    ("catalogues_eurostat_oecd_eu", "bulk",
     "Catalogue counts only. Eurostat: CC BY 4.0 editorial, data reuse "
     "with exceptions (non-EU/EFTA/candidate commercial bar etc). "
     "OECD: data terms allow commercial with credit, per-dataset "
     "third-party check owed. EU Council: reuse with acknowledgement.",
     ["economy", "trade", "budgets"],
     "Eurostat TOC 12,602 lines (9,069 datasets); OECD 1,576 "
     "dataflows / 52 agencies; EU Council votes dataset discontinued, "
     "bulk zip HTTP 404",
     "Catalogues only - zero values downloaded",
     "No Eurostat/OECD values this wave; EU Council votes absent; "
     "per-dataset exception checks owed before any value ingest",
     [("/tmp/wl-wave-e/processed/eurostat_catalogue_counts.json", "eurostat_catalogue_counts.json.gz", 12602, "TOC lines"),
      ("/tmp/wl-wave-e/processed/oecd_catalogue_counts.json", "oecd_catalogue_counts.json.gz", 1576, "dataflows"),
      ("/tmp/wl-wave-e/processed/eu_council_counts.json", "eu_council_counts.json.gz", 1, "catalogue result"),
      ("/tmp/wl-wave-e/manifest.json", "manifest_wave_e.json.gz", None, "staging manifest copy")]),
    ("unga", "quarantine_nc",
     "Copyright United Nations; NON-COMMERCIAL use with attribution "
     "only - NOT for commercial redistribution (see NC_NOTICE.md)",
     ["law", "treaties"],
     "954,382 vote entries, resolutions 1 (1946-12-11) to 81/1 "
     "(2026-09-17), stream-counted; country/year aggregate retained; "
     "raw 367 MB not retained (re-downloadable, hash in manifest)",
     "954,382 recorded vote entries; 20,513 resolutions metadata "
     "claimed to Sep 2025 (not downloaded)",
     "Oct-Dec 2026 GA votes missing; consensus/non-recorded "
     "resolutions have no vote rows; resolutions-metadata CSV absent",
     [("/tmp/wl-wave-e/processed/unga_votes_by_country_year.csv", "unga_votes_by_country_year.csv.gz", None, "country/year aggregate"),
      ("/tmp/wl-wave-e/processed/unga_votes_counts.json", "unga_votes_counts.json.gz", 954382, "vote entries counted"),
      ("/tmp/wl-wave-e/manifest.json", "manifest_wave_e.json.gz", None, "staging manifest copy")]),
    ("unsc", "quarantine_nc",
     "Copyright United Nations; NON-COMMERCIAL use with attribution "
     "only - NOT for commercial redistribution (see NC_NOTICE.md)",
     ["law", "conflict", "military"],
     "41,559 vote rows, 2,829 resolutions, 139 country codes, "
     "1946-01-25..2026-09-29, stream-counted; country/year aggregate "
     "retained; raw not retained (hash in manifest)",
     "2,829 resolutions with recorded votes",
     "Oct-Dec 2026 UNSC resolutions missing; failed/vetoed drafts "
     "excluded from official voting dataset",
     [("/tmp/wl-wave-e/processed/unsc_votes_by_country_year.csv", "unsc_votes_by_country_year.csv.gz", None, "country/year aggregate"),
      ("/tmp/wl-wave-e/processed/unsc_votes_counts.json", "unsc_votes_counts.json.gz", 41559, "vote rows counted"),
      ("/tmp/wl-wave-e/manifest.json", "manifest_wave_e.json.gz", None, "staging manifest copy")]),
    ("ipu_parline", "quarantine_nc",
     "CC BY-NC-SA 4.0 - NON-COMMERCIAL + ShareAlike, NOT for "
     "commercial redistribution (see NC_NOTICE.md)",
     ["elections", "law"],
     "Dec 2026 snapshot: 286 chamber rows, 278 election rows, 193 "
     "country codes each",
     "193 parliaments frame",
     "Current snapshot only; historical election series not pulled; "
     "non-member/no-parliament countries absent by design",
     [("/tmp/wl-wave-e/raw/ipu_chambers_2026-12.json", "ipu_chambers_2026-12.json.gz", 286, "chambers"),
      ("/tmp/wl-wave-e/raw/ipu_elections_2026-12.json", "ipu_elections_2026-12.json.gz", 278, "elections"),
      ("/tmp/wl-wave-e/manifest.json", "manifest_wave_e.json.gz", None, "staging manifest copy")]),
    ("opensanctions", "quarantine_nc",
     "CC BY-NC 4.0 bulk - NON-COMMERCIAL only, NOT for commercial "
     "redistribution (see NC_NOTICE.md); index metadata only",
     ["law", "trade", "economy"],
     "Index metadata snapshot 2026-12-29: default 3,969,023 entities / "
     "1,260,316 targets / 524 datasets; sanctions 317,417 entities / "
     "74,998 targets / 97 datasets; full entity bulk deliberately "
     "not retained (personal data, GB-scale)",
     "524 default / 97 sanctions datasets in index",
     "Current snapshot only; no historical designation events by "
     "country/year; counts by country require a follow-up stream",
     [("/tmp/wl-wave-e/raw/opensanctions_default_index.json", "opensanctions_default_index.json.gz", 3969023, "entities in index"),
      ("/tmp/wl-wave-e/raw/opensanctions_sanctions_index.json", "opensanctions_sanctions_index.json.gz", 317417, "entities in index"),
      ("/tmp/wl-wave-e/manifest.json", "manifest_wave_e.json.gz", None, "staging manifest copy")]),
]

NC_NOTICE = """# NON-COMMERCIAL QUARANTINE - NOT FOR COMMERCIAL REDISTRIBUTION

Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent).

Everything under `data/quarantine_nc/` (UNGA votes, UNSC votes, IPU
Parline CC BY-NC-SA 4.0, OpenSanctions CC BY-NC 4.0 index metadata)
is held for private non-commercial research only, with attribution
as recorded per source in `data/bulk_index.json`. It is NOT covered
by this project's dual licence (code AGPL-3.0-only or commercial;
documents CC BY 4.0), must never be sold, sublicensed or included in
a commercial release, and must be removed before any commercial
redistribution. ShareAlike also applies to IPU derivatives.
OSF: HELD - nothing here is submitted.
"""

SA_NOTICE = """# SHAREALIKE LAYER - CC BY-SA 4.0

Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent).

Everything under `data/bulk_sa/` (V-Dem Country-Year Core v16,
UNESCO UIS) is CC BY-SA 4.0. Adaptations of this layer must be
redistributed under CC BY-SA 4.0 with attribution; this layer is
kept separate and is NOT relicensed under this project's document
CC BY 4.0 or commercial terms. Per-source detail:
`data/bulk_index.json`. OSF: HELD - nothing here is submitted.
"""


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    entries, totals = [], {}
    for source, bucket, licence, sectors, coverage, denom, gap, files in SOURCES:
        dest_dir = ROOT / "data" / bucket / source
        dest_dir.mkdir(parents=True, exist_ok=True)
        for staging, name, rows, note in files:
            src, dest = Path(staging), dest_dir / name
            if not src.is_file():
                raise SystemExit(f"MISSING staging file: {staging}")
            if name.endswith(".gz") and not staging.endswith(".gz"):
                dest.write_bytes(gzip.compress(src.read_bytes(), 9, mtime=0))
            else:
                shutil.copyfile(src, dest)
            size = dest.stat().st_size
            if size >= MAX_BYTES:
                raise SystemExit(f"FILE >=50MB, split required: {dest} {size}")
            entries.append({
                "path": str(dest.relative_to(ROOT)), "source": source,
                "bucket": bucket, "licence": licence, "sectors": sectors,
                "coverage": coverage, "denominator": denom, "gap": gap,
                "rows": rows, "note": note, "bytes": size,
                "sha256": sha256(dest), "retrieved": RETRIEVED,
                "staging_origin": staging,
                "commercial_redistribution": bucket == "bulk",
            })
            t = totals.setdefault(bucket, {"files": 0, "bytes": 0})
            t["files"] += 1
            t["bytes"] += size
    (ROOT / "data/quarantine_nc/NC_NOTICE.md").write_text(NC_NOTICE)
    (ROOT / "data/bulk_sa/SA_NOTICE.md").write_text(SA_NOTICE)
    index = {
        "author": "KEYUR SHAILESHKUMAR PATEL",
        "label": "KP26 World Ledger bulk provenance graph, wave 1 "
                 "(value file -> source, licence, hash, retrieved)",
        "integrated": RETRIEVED, "osf": "preregistered 10.17605/OSF.IO/EJZV4",
        "buckets": {
            "bulk": "licence-clear processed data",
            "bulk_sa": "CC BY-SA 4.0 ShareAlike, separate layer",
            "quarantine_nc": "non-commercial only, NOT for commercial "
                             "redistribution"},
        "totals_by_bucket": totals,
        "total_files": len(entries),
        "total_bytes": sum(e["bytes"] for e in entries),
        "sources": sorted({e["source"] for e in entries}),
        "entries": entries,
        "honesty": "Coverage/gap text is from the six staging manifests "
                   "(/tmp/wl-wave-{a..f}/manifest.json, copies stored per "
                   "source). Conditional licences (UN SDG custodian terms, "
                   "WHO third-party credits, WB tier-2 labels) are flagged "
                   "in each entry and must be rechecked before any frozen "
                   "or commercial redistribution. Refused sources are "
                   "link-only in docs/REFUSALS.md.",
    }
    out = ROOT / "data/bulk_index.json"
    out.write_text(json.dumps(index, indent=1, ensure_ascii=False) + "\n")
    print(f"bulk_index entries={len(entries)} bytes={index['total_bytes']} "
          f"totals={totals}")


if __name__ == "__main__":
    main()
