# Whole-world data snapshot (World Bank only)

Author: KEYUR SHAILESHKUMAR PATEL · Retrieved: 2026-12-28 · Status: local private, not published

One sealed data layer: every World Bank economy and aggregate, 1960–2024, 12 licence-gated series. Built by `tools/ingest_world_snapshot.py` from the official World Bank API only. Registry gate `world_bank_wdi` (verified, CC BY 4.0 default); per-series primary-source gate re-checked from live metadata on every run.

## Exact counts (measured from the API response)

- Entities: 296 (217 economies + 79 World Bank aggregates, flagged per entity)
- Series: 12 · Years per series: 65 (1960–2024)
- Possible cells: 230,880 · Values present: 120,593 · Missing: 110,287 (47.77%)
- Missing means the API returned no value. Missing is not zero and is never filled or interpolated.

| Series | Sector | Present | Missing % | Entities with any | Earliest | Latest year (entities) | API last updated |
|---|---|---:|---:|---:|---:|---|---:|
| NY.GDP.PCAP.CD — GDP per capita (current US$) | economy | 14,570 | 24.27% | 262 | 1960 | 2024 (248) | 2026-12-16 |
| NY.GDP.MKTP.KD.ZG — GDP growth (annual %) | economy | 14,154 | 26.43% | 262 | 1961 | 2024 (248) | 2026-12-16 |
| NY.GNP.PCAP.CD — GNI per capita, Atlas method (current US$) | economy | 12,980 | 32.54% | 255 | 1962 | 2024 (246) | 2026-12-16 |
| NE.TRD.GNFS.ZS — Trade (% of GDP) | trade | 10,997 | 42.84% | 239 | 1960 | 2024 (217) | 2026-12-16 |
| NE.EXP.GNFS.ZS — Exports of goods and services (% of GDP) | trade | 11,268 | 41.43% | 239 | 1960 | 2024 (219) | 2026-12-16 |
| NE.IMP.GNFS.ZS — Imports of goods and services (% of GDP) | trade | 11,338 | 41.07% | 240 | 1960 | 2024 (220) | 2026-12-16 |
| NV.AGR.TOTL.ZS — Agriculture, forestry, and fishing, value added (% of GDP) | sector_structure | 11,231 | 41.63% | 254 | 1960 | 2024 (236) | 2026-12-16 |
| NV.IND.MANF.ZS — Manufacturing, value added (% of GDP) | sector_structure | 9,872 | 48.69% | 251 | 1960 | 2024 (227) | 2026-12-16 |
| NV.SRV.TOTL.ZS — Services, value added (% of GDP) | sector_structure | 10,622 | 44.79% | 253 | 1960 | 2024 (238) | 2026-12-16 |
| EG.ELC.ACCS.ZS — Access to electricity (% of population) | energy_access | 8,122 | 57.79% | 264 | 1990 | 2024 (263) | 2026-12-16 |
| SI.POV.DDAY — Poverty headcount ratio at $3.00 a day (2021 PPP) (% of population) | poverty_inequality | 3,009 | 84.36% | 186 | 1963 | 2024 (41) | 2026-12-16 |
| SI.POV.GINI — Gini index | poverty_inequality | 2,430 | 87.37% | 171 | 1963 | 2024 (26) | 2026-12-16 |

Per-entity missingness for every entity is in `data/world_snapshot.json` under `missingness.per_entity`; per-series detail (API rows, null rows) under `missingness.per_series`. Values are compact `{series: {iso3: {year: value}}}` exactly as returned.

## Refused third-party series (not ingested)

These were checked by metadata only; their values were not fetched. The WDI CC BY 4.0 default does not cover third-party series whose own terms are not verified in the registry, so health, education, technology, environment, military and population sectors are honestly absent from this snapshot.

| Series | Category | Primary source (verbatim start) |
|---|---|---|
| SP.DYN.LE00.IN — Life expectancy at birth, total (years) | health (UN/WHO family) | World Population Prospects, United Nations (UN), uri: UN Population Division |
| SE.PRM.ENRR — School enrollment, primary (% gross) | education (UNESCO) | Data API, UN Educational, Scientific and Cultural Organization (UNESCO), uri: https://databrowser.uis.unesco.org/resources, note: The data a |
| IT.NET.USER.ZS — Individuals using the Internet (% of population) | technology (ITU) | World Telecommunication/ICT Indicators Database, International Telecommunication Union (ITU), uri: https://datahub.itu.int/ |
| EN.ATM.CO2E.PC — CO2 emissions (metric tons per capita) | environment (Climate Watch / WRI) | Emissions data are sourced from Climate Watch Historical GHG Emissions (1990-2020). 2023. Washington, DC: World Resources Institute. Availab |
| MS.MIL.XPND.GD.ZS — Military expenditure (% of GDP) | military (SIPRI) | SIPRI Military Expenditure Database, Stockholm International Peace Research Institute (SIPRI), uri: https://www.sipri.org/databases |
| SP.POP.TOTL — Population, total | population (UN) | World Population Prospects, United Nations (UN), uri: https://population.un.org/wpp/, publisher: UN Population Division |

## Sealing, shrink and restore (measured)

- `data/world_snapshot.json`: 2,729,886 bytes, SHA-256 `431170e62e20d67be6a5e99bc71a001e76baa8b3edd847157a7988dfa282f063`
- gzip-9: 1,076,337 bytes (×2.536) · brotli-11 payload: 781,930 bytes (×3.491)
- Sealed container `snapshots/world-2026-12-28/world_snapshot.json.kp26`: 782,704 bytes (×3.488 vs raw; header + brotli-11 payload, exact restore only)
- Chunks: 334 × 8,192 B, 334 unique, 0 duplicate, dedupe saves 0 bytes (0.0%)
- Merkle root (chunk digests): `a0e89d8a264e5d2446cba7bf00d002cc3749a730a8ee5a91a4823a65df3d74fa`
- Restore verification: PASS — restored bytes SHA-256 identical to sealed hash, Merkle root identical
- Verify any time: `python3 tools/ingest_world_snapshot.py --verify` (hash gate refuses on any mismatch).

## Honesty notes

- Values are exactly as returned by the World Bank API on retrieved_date; the World Bank revises series, so re-fetch before quoting any number as current.
- Missing means the API returned no value for that entity-series-year (null row or no row). Missing is not zero and is never filled, interpolated or estimated here.
- Aggregates (region id NA) are World Bank groupings, not countries; they are flagged per entity and counted separately from economies. Inclusion of any entity is not a sovereignty judgement.
- The nine national-accounts series name Country official statistics as primary source; their full sourceOrganization strings (recorded verbatim per series) also name National Accounts data files (OECD for some) and World Bank staff estimates as components. The gate checks the primary source; read the verbatim string before reuse.
- Access to electricity and the two poverty/inequality series name the World Bank itself as primary source; poverty and Gini are survey-based and sparse by construction, so high missingness there is expected, not a fetch failure.
- Third-party series (health, education, technology, environment, military, population) were refused and their values were not fetched; see refused_third_party_examples. This snapshot therefore does not cover those sectors.
- Five income-group aggregates (HIC, LIC, LMC, UMC, INX) are returned by the data endpoint with an empty countryiso3code; they are mapped to their country-list iso3 via country.id (iso2) and counted per series as api_rows_mapped_via_iso2, not dropped.
- No forecast, correlation or causal claim is made in this snapshot; it is a sealed data layer only.

Attribution: World Bank, World Development Indicators, CC BY 4.0 (per-series primary source recorded verbatim in the snapshot). No forecast or causal claim is made here; this is a data layer.
