# Gap B — conditional licence clearance (staging only, 2026-12-29)

Author context: KP26 World Ledger. No repo edits, no push, no OSF. Terms-reading record, not legal advice.
Question: frozen/commercial redistribution (dual-licence commercial side), not private/non-commercial use.
Verdicts: clear = commercial redistribution allowed with stated attribution/additional terms; conditional = do not claim until named check/segregation done; refuse = NC/no-redistribution/permission-required on current evidence, quarantine from commercial/frozen bundle.

## Exact counts
- World Bank WDI tier-2: 206 series. Official bulk WDI_CSV.zip WDISeries.csv License Type read per series 2026-12-29: **CC BY-4.0 on 206/206**. Verdict {'clear': 192, 'conditional': 14} — 14 conditional only because Source note names a third-party component (IMF/OECD/UNESCO/etc.) despite CC BY label; list in wb_tier2_206_clearance.csv. This closes the prior sample-only gap (13/16 programmes) at label level for all 206, incl. ICP/PPI/Changing Wealth programmes.
- UN SDG: 235 series, 1,571,646 stored rows, classified per-row by stored source/custodian string (11,100 distinct) against custodian_terms.csv. Series verdict = worst row: {'conditional': 132, 'refuse': 61, 'clear': 42}. Rows: clear 289,322, conditional 892,124, refuse 390,200. A series with any refuse row is refuse as a whole series; row-level segregation can salvage its clear rows.
- WHO GHO: 32 indicators {'clear': 9, 'refuse': 13, 'conditional': 10}. Clear = WHO-primary only. Refuse = joint UNICEF/IGME/WUENIC/JMP/JME (13 incl. UNAIDS/UNODC) — WHO CC BY 4.0 expressly excludes datasets credited to another source, and UNICEF/UNAIDS side is CC BY-NC-SA 3.0 IGO. Conditional = UHC (WB joint), PM2.5 multi-source, NCD-RisC (3), country-reported WHO-compiled (5): record data.who.int credit line per indicator before claiming.

## Cannot clear all — segregation recommendation
1. Commercial/frozen bundle may include now: WB tier-2 192 clear (+14 conditional after third-party component check or with WB label + source attribution retained and risk accepted by owner — recommend check first); SDG 42 clear series / 289,322 clear rows; WHO 9 clear indicators. Attribution/additional terms travel (WB/WHO dispute clauses, prescribed citations, no endorsement/emblem).
2. Quarantine NC bucket (non-commercial only, never in commercial bundle, SA where NC-SA): SDG refuse rows/series, WHO 13 refuse. Keep physically separate like existing quarantine_nc; do not let dual licence claim cover them.
3. Conditional bucket: SDG 132 series (892,124 rows) — biggest blocks Eurostat non-EU rows, OECD dataset verification, IRENA third-party, FAO AQUASTAT-vs-CCBY conflict, UNESCO SA segregation, UNSD commercial silence, NA-source 22,133 rows, unknown families. Resolve by row-level geo/source filter where rule allows (Eurostat EU/EFTA/candidate only), else obtain/record dataset terms or permission (IMF).
4. ShareAlike segregation: UNESCO UIS CC BY-SA rows must stay in SA bucket, not merged into CC BY/commercial-proprietary claim.
5. Do not flip bulk_index commercial_redistribution wholesale for un_sdg/who_gho; flip only per-series/per-indicator lists in this staging folder. WB tier-2 label evidence is strong enough to record licence_verified per series for 192, conditional flag for 14.

## Files
wb_tier2_206_clearance.csv/.json, sdg_235_clearance.csv/.json, who_32_clearance.csv/.json, custodian_terms.csv, build_clearance.py (reproducible; WB step re-downloads 284MB official zip in memory, not retained).
Limits: SDG classification is source-string family mapping, not 235 individual custodian legal opinions; unknown families default conditional. WHO credit lines not exposed by GHO API — tier-based, data.who.int per-indicator credit still owed for conditional 10. Terms checked 2026-12-29 via official pages/search evidence cited in custodian_terms.csv.
