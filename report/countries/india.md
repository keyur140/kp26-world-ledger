# India (IN) - special focus

Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab. OSF preregistration: 10.17605/OSF.IO/EJZV4. Unknown means unknown, never zero.

- Continent: Asia; coverage tier 3; ISO3 IND
- Latest snapshot values: 12/12 series present: EG.ELC.ACCS.ZS 2024=99.9; NE.EXP.GNFS.ZS 2024=22.0777871635234; NE.IMP.GNFS.ZS 2024=23.8596921905198; NE.TRD.GNFS.ZS 2024=45.9374793540432; NV.AGR.TOTL.ZS 2024=17.5376363762046; NV.IND.MANF.ZS 2024=13.1600524772311; NV.SRV.TOTL.ZS 2024=47.9721152229115; NY.GDP.MKTP.KD.ZG 2024=7.19386279098725; NY.GDP.PCAP.CD 2024=2591.27580724352; NY.GNP.PCAP.CD 2024=2560; SI.POV.DDAY 2023=2.6; SI.POV.GINI 2023=23

## Decisions

- Early-modern layer not yet populated (c.1500-1815, unknown): Empires, trade and colonisation on this land belong in this layer, but no sourced record was ingested in the first example. Shown as a gap, not filled from memory. Unknowns: Needs sourced empire/trade/treaty records
- State-system layer not yet populated (1816-1945, unknown): Comparable state/war/alliance records start in 1816 in candidate datasets, but none were imported in v1. Unknowns: Needs Correlates of War licence check and import
- Partition and independence (Aug 1947, report): Pakistan and India became independent within a day of each other in August 1947, out of the Partition of British India, followed by war over Jammu and Kashmir. Unknowns: Displacement and casualty estimates disputed; none asserted here
- First Kashmir war ceasefire (1 Jan 1949, report): UN-brokered ceasefire ended the first war; territory remained divided along a ceasefire line. Unknowns: none recorded
- Indus Waters Treaty signed (19 Sep 1960, report): World Bank-brokered treaty dividing the Indus system: western rivers to Pakistan, eastern rivers to India. Unknowns: Treaty text not yet ingested
- Second war and Tashkent (1965-1966, report): Major hostilities from August 1965; UN ceasefire 22 September; Tashkent Declaration signed 10 January 1966. Unknowns: Causes and outcomes described differently by each government
- 1971 war; Bangladesh independent (Dec 1971, report): War during the East Pakistan crisis ended with surrender in Dhaka on 16 December 1971 and the independence of Bangladesh. Unknowns: none recorded
- Simla Agreement; Line of Control (1972, report): The 1949 ceasefire line was renamed the Line of Control under the Simla Agreement of 1972. Unknowns: Agreement text not yet ingested
- Lahore Declaration, then Kargil fighting (Feb-Jul 1999, report): Peace declaration in February 1999 was followed by fighting along the Line of Control in the Kargil sector, ending 26 July 1999. Unknowns: Origins of Kargil fighting described differently by each government
- Pulwama, Balakot and Article 370 (Feb-Aug 2019, report): Pulwama attack was followed by Indian air strikes at Balakot and an aerial clash; in August Pakistan downgraded ties after India's Article 370 changes. Unknowns: none recorded
- Kartarpur Corridor (2019, report): Listed among peace initiatives between the two countries in the checked timeline. Unknowns: Current operating status not verified in v1
- G20 Leaders' Summit, New Delhi (Sep 2023, report): Held under India's presidency; the African Union was admitted as a permanent member. Unknowns: Summit declaration text and effect chain not yet ingested
- Pahalgam attack and India's CCS measures (22-23 Apr 2025, official_claim): India MEA: attack killed 25 Indians and one Nepali citizen. CCS held the Indus Waters Treaty in abeyance, closed Attari, cancelled SAARC visa exemptions, expelled defence advisers, cut High Commissions 55 to 30. Unknowns: Responsibility disputed; Pakistan rejects blame without credible evidence
- May 2025 strikes and operations (6-10 May 2025, official_claim): India presents Operation Sindoor as strikes on terrorism infrastructure. Pakistan MOFA says India struck inside Pakistan and Azad Jammu and Kashmir on the night of 6-7 May and Pakistan launched Operation Bunyan-um-Marsoos on 10 May. Damage and loss claims are disputed and not asserted here. Unknowns: Independent battle-damage assessment not ingested
- Cessation of firing agreed (10 May 2025, fact): Both governments agree a cessation was agreed on 10 May 2025 and DGMOs stayed in contact. They disagree on whether third-party facilitation caused it. Unknowns: Mediation role disputed
- Pakistan position after ceasefire (13-16 May 2025, official_claim): Pakistan MOFA: committed to ceasefire and de-escalation; rejects Pahalgam blame; calls treaty abeyance illegal; supports Kashmir resolution under UN Security Council resolutions. Unknowns: none recorded
- India marks one year since Operation Sindoor (7 May 2026, official_claim): MEA page quotes PM on 7 May 2026 restating resolve to defeat terrorism and destroy its enabling ecosystem. Unknowns: none recorded
- Pakistan raises treaty dispute with the US (10 Dec 2026, official_claim): Pakistan MOFA: appreciation for facilitation of the May 2025 ceasefire; India's Indus Waters Treaty measures called unilateral and illegal. Latest primary statement checked for v1. Unknowns: Anything after 10 Dec 2026 not verified from primary sources in v1

## Data (bulk waves 1+2)

- Bulk index: 152 files, 224,872,684 bytes, sources: catalogues_eurostat_oecd_eu, chirps, cr_unsc, cyber_cisa_kev, cyber_eurepoc, dec2026_records, dec2026_records_nc, disasters_reliefweb, eia_intl, ember, fao_faostat, gap_a_checks, gdelt, ilo_ilostat, ipu_parline, nasa_power, natural_earth, noaa, opensanctions, owid, religion_cia_factbook, space_gcat, sport_olympic, ucdp, un_sdg, un_wpp, undp_hdi, unesco_uis, unga, unhcr, unsc, unsc_2830_nc, unsc_psdh, vdem, wfp_food_prices, who_gho, who_gho_female, world_bank. Per-country extraction from bulk files is via `tools/build_offline_packs.py` and the query API spec; values are not copied here without a join check.

## Promise vs evidence (labelled)

- Promises recorded for this country: 3: {'id': 'promise_iwt', 'promise': 'Indus Waters Treaty river allocation and dispute process', 'status': 'disputed', 'evidence': 'India: held in abeyance. Pakistan: illegal, rights preserved.', 'made': '1960'}; {'id': 'promise_ceasefire', 'promise': 'Cessation of firing and phased de-escalation', 'status': 'unknown', 'evidence': 'Both sides stated commitment in May 2025; no independent compliance series loaded in v1.', 'made': '2025-05-10'}; {'id': 'promise_bilateral', 'promise': 'Bilateral settlement of outstanding issues (India position)', 'status': 'disputed', 'evidence': 'India: bilateral only. Pakistan: UN resolutions and facilitation welcomed.', 'made': '1972 onward'}

## Early warning (labelled)

- No early-warning signal defined for this country yet; absence of a signal is not evidence of safety.

## Disagreement (labelled)

- No disagreement record checked yet for this country.

## What-if (labelled scenario, not a forecast)

- No what-if scenario run. Forecast: not issued (sealed 0, probabilities 0, readiness gate not passed).

## Unknowns

- Decisions, promises, disagreements and most sector values for this country until checked sources are joined; see `docs/SECTOR_COMPLETENESS.md` for exact sector gaps and `docs/REFUSALS.md` for link-only sources.
