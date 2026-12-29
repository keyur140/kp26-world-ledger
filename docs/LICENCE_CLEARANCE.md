# Wave2D licence clearance — conditional verdicts (checked 2026-12-29)

Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent).
Integrated 2026-12-29 (final wave2D integration). No push, no OSF. This is a terms-reading
record, not legal advice. Verdicts are for the frozen/commercial
redistribution question in `docs/ADVERSARIAL_AUDIT.md` of the World
Ledger repo: "UN SDG custodian terms, WHO third-party credits and WB
tier-2 sub-dataset labels are conditional flags, not cleared for
frozen/commercial redistribution."

## Summary verdicts

| Source | Verdict | One-line reason |
|---|---|---|
| UN SDG Global Database (`un_sdg`, 235 series stored) | **CONDITIONAL — not cleared wholesale** | UNdata terms allow free copying/distribution with citation and are silent on commercial use; they do not speak for custodian agencies, and stored rows name many custodians with their own terms |
| World Bank WDI tier-2 (206 of 492 accepted series) | **CONDITIONAL — mostly cleared, sample-verified, not series-by-series** | WB default CC BY 4.0 + DataBank glossary samples show CC BY-4.0 for 13/16 tier-2 programmes; 3 programmes' sample pages yielded no licence field in extraction; joint/third-party components inside some accepted series remain a flag |
| WHO GHO (`who_gho`, 32 both-sex headline indicators stored after wave2C replacement; verdict unchanged) | **CONDITIONAL — CC BY 4.0 default, third-party credit check still owed per indicator** | WHO terms: CC BY 4.0 unless indicated otherwise, but datasets credited to another source are NOT covered and permission is the user's responsibility; several stored indicators are joint-custodian products |

None of the three flips to unconditional `licence_verified` for
frozen/commercial redistribution on this evidence. All three remain
usable in the private/non-commercial staging sense already recorded,
with attribution, until the per-series/per-indicator checks below are
done and recorded.

## 1. UN SDG / UNdata

Evidence:
- UNdata terms (read live 2026-12-29):
  https://data.un.org/Host.aspx?Content=UNdataUse — "All data and
  metadata provided on UN data's website are available free of charge
  and may be copied freely, duplicated and further distributed
  provided that UN data is cited as the reference." No commercial-use
  clause either way in the current text; quality/limitations are
  referred to "the organization responsible for the source database".
- SDG 6 Data Portal terms summary (custodian model made explicit):
  https://www.sdg6data.org/en/node/346 — data providers "retain
  ownership and control"; use "is governed by the specific terms and
  conditions of each data provider"; UNSD row repeats the UNdata
  wording above.
- Stored-file audit (this wave, read-only): `un_sdg.csv.gz` carries a
  per-row `source` column with **11,100 distinct source strings**
  across 235 series. Largest custodians by rows include IRENA/WPP
  (89,600), WESR/Global Material Flows (79,728), UNAIDS (66,300),
  WHO/UNICEF JMP (44,774), Eurostat (44,297), WHO e-SPAR (42,201),
  FAO (37,849), OECD+IRENA (36,200), OECD (29,969), ITC/UNCTAD/WTO
  (23,329), UNESCO UIS (23,052), UN IGME (22,100), ILO (22,073),
  World Bank (19,067), WHO (18,658), BirdLife/IUCN/UNEP-WCMC
  Protected Planet (15,678), UNICEF/WHO/World Bank JME (15,525),
  UNODC GLOTIP (15,202), UNDRR (13,346). 22,133 rows have source
  `NA` (custodian not recorded in the row — cannot be cleared).

Verdict reasoning: UNdata's grant covers UNdata's presentation; it
does not grant rights in custodian-owned values (SDG6 portal states
the general model). Some custodians are CC BY (e.g. World Bank,
UNDP CC BY 3.0 IGO per SDG6 table), others are restrictive or
unverified here (Protected Planet/WDPA terms, Eurostat exceptions,
OECD, UNAIDS, ITC/WTO). Commercial use is neither granted nor
refused by the UNdata text read — silence is not clearance for a
dual-licence commercial release.

To clear: per-series custodian mapping (235 series → custodian →
terms URL → verdict), drop or quarantine series whose custodian
terms refuse commercial redistribution, and resolve the `NA`-source
rows. Until then: **conditional, cite UNdata + custodian per row,
no commercial/frozen claim.**

## 2. World Bank tier-2

Evidence:
- WB Terms of Use for Datasets:
  https://www.worldbank.org/ext/en/legal/terms-conditions/datasets —
  CC BY 4.0 "unless specifically labeled otherwise", mandatory
  dispute-resolution addition, attribution "The World Bank: Dataset
  name: Data source (if known)"; "Some datasets and indicators are
  provided by third parties, and may not be redistributed or reused
  without the consent of the original data provider, or may be
  subject to terms and conditions that are different… included in
  the dataset or indicator metadata."
- Data Catalog licensing page:
  https://datacatalog.worldbank.org/public-licenses — CC BY 4.0 is
  "the default license for all Datasets produced by the World Bank
  itself"; other licences (ODbL, Microdata Research, external,
  custom) are labelled per dataset.
- Summary terms: https://data.worldbank.org/summary-terms-of-use —
  same default + third-party caveat.
- Tier-2 sample check (this wave): one accepted series per named
  tier-2 programme fetched from DataBank metadataglossary
  (`https://databank.worldbank.org/metadataglossary/world-development-indicators/series/{code}`).
  **CC BY-4.0 licence type extracted for:** B-READY (43 series
  matching keyword, sample IC.BRE.BE.OS), Enterprise Surveys (31,
  IC.CUS.DURS.EX; also IC.FRM.CORR.ZS glossary CC BY-4.0), ASPIRE
  (27, per_allsp.adq_pop_tot), CPIA (21, IQ.CPA.BREG.XQ), WGI (12,
  GOV_WGI_CC_EST; WGI dataset licence CC BY 4.0 also at
  https://ddh-openapi.worldbank.org/datasets/0038026/history?version=6
  and reproducibility record
  https://reproducibility.worldbank.org/catalog/490), Human Capital
  (12, HD_HCIP_EDUC_FE), Global Findex (9, FX.OWN.TOTL.40.ZS), LPI
  (9, LP.EXP.DURS.MD), SPI (6, IQ.SPI.OVRL), Women Business and the
  Law (3, GD_WBL_OVL_ENF; CC BY 4.0 also in
  https://reproducibility.worldbank.org/catalog/459),
  Entrepreneurship (2, IC.BUS.NDNS.ZS), Remittance Prices (2,
  SI.RMT.COST.IB.ZS), PEFA (1, GF.XPD.BUDG.ZS).
  Full sample table: `aggregates/wb_tier2_databank_glossary_sample.csv`
  (keyword match counts overlap; they do not sum to 206).
- **No licence field extracted** from the sample glossary pages for
  ICP (sample NE.CON.PCAP.PP.CD), PPI (IE.PPI.ENGY.CD) and Changing
  Wealth (NY.ADJ.DCO2.CD). This is an extraction absence, not a
  refusal: PA.NUS.PPP (ICP PPP conversion factor) glossary does show
  CC BY-4.0, and its data.worldbank.org indicator page labels
  "License: CC BY-4.0" while naming Eurostat-OECD PPP Programme as
  co-source (https://data.worldbank.org/indicator/PA.NUS.PRVT.PP?end=1985&locations=GB&start=1984).
  ICP values for Eurostat-OECD countries originate in that joint
  programme, so the third-party caveat still applies in principle.
- Residual flag inside accepted set (catalogue audit): some accepted
  series name third-party components in `sourceOrganization` —
  e.g. IMF Direction of Trade (24 series with WB staff estimates),
  UNESCO UIS (9), ILOSTAT (3), OECD national accounts, UN Comtrade,
  WTO/WITS. WB's indicator-level CC BY-4.0 label is evidence WB
  believes it can license them, but the dataset terms put the
  third-party check on the metadata, so these stay conditional
  until each such series' glossary licence is recorded.

Verdict reasoning: tier-2 is much closer to cleared than SDG/WHO —
WB-produced programmes under a labelled CC BY 4.0 default, sample-
verified per programme. It is not series-by-series cleared (206
series), 3 programmes lack a directly extracted label, and joint-
component series exist. To clear: fetch glossary licence for all
206 tier-2 codes (scriptable, polite rate), record per-series, and
quarantine any non-CC-BY or unlabelled series. Until then:
**conditional — commercial use defensible for sample-verified
programmes with WB attribution format, not claimed for all 206.**

Note: Enterprise Surveys microdata (firm-level) is a different
product with its own terms
(https://login.enterprisesurveys.org/content/sites/financeandprivatesector/en/terms.html,
reported not-redistributable in a WB reproducibility package,
https://reproducibility.worldbank.org/catalog/389); the WDI
aggregate indicators sampled here are labelled CC BY-4.0. Do not
conflate the two.

## 3. WHO GHO

Evidence:
- WHO dataset terms (read live 2026-12-29):
  https://data.who.int/about/data/terms-and-conditions — "Unless
  specifically indicated otherwise, these Datasets are provided to
  you under a Creative Commons Attribution 4.0 International License
  (CC BY 4.0)" plus mandatory conciliation/UNCITRAL arbitration
  addition; **"If any datasets are credited to a source other than
  WHO, then those materials are not covered by these Terms and
  Conditions, and permission should be sought from the source
  provided. You are responsible for determining if this is the
  case…"**; citation format prescribed; no endorsement, no WHO
  name/emblem without written approval; no de-anonymisation or
  misrepresentation.
- Stored set: 18 indicators, 176,466 rows (wave-B). Joint/third-
  party-custodian products among them by name/nature: MCV2
  (WUENIC — WHO/UNICEF), MDG_0000000007 under-five mortality and
  WHOSIS_000014 stillbirth (UN IGME family), MDG_0000000026 maternal
  mortality (MMEIG family), WSH_WATER_SAFELY_MANAGED /
  WSH_SANITATION_SAFELY_MANAGED (WHO/UNICEF JMP), SDGPM25 (modelled
  PM2.5, multi-source), VIOLENCE_HOMICIDENUM, MDG_0000000003
  adolescent birth rate. GHO OData API indicator metadata returns
  only code/name/language (checked WHOSIS_000001 via
  https://ghoapi.azureedge.net/api/Indicator) — no credit/licence
  field to clear from the API alone.
- Example indicator page showing CC BY 4.0 copyright field:
  https://data.who.int/indicators/i/E3CAF2B/A4C49D3?m49=020
  (neonatal mortality; not one of the stored 18 — format evidence
  only).

Verdict reasoning: WHO-credited indicators are CC BY 4.0 with the
additional terms — cleared with prescribed citation. Joint-custodian
indicators are exactly the "credited to a source other than WHO"
case the terms exclude, and the stored file carries no per-indicator
credit column, so clearance cannot be read off the staging file.
To clear: record data.who.int copyright/credit field for each of
the 18 indicators; for joint products, record the custodian terms
(JMP/IGME/WUENIC/MMEIG) or quarantine. Until then: **conditional —
CC BY 4.0 + WHO additional terms where WHO is the credit, per-
indicator check owed, no blanket frozen/commercial claim.**

## Cross-cutting conditions (all three)

- Attribution travels: UNdata + custodian (SDG); "The World Bank:
  {Dataset}: {Data source}" + pass the requirement to sub-licensees
  (WB); WHO prescribed citation, no endorsement/emblem (WHO).
- WB and WHO CC BY 4.0 both carry mandatory dispute-resolution
  additions (mediation/arbitration) — downstream licence text must
  not present them as plain CC BY 4.0 without those terms.
- Nothing here clears NC quarantine material (UNGA/UNSC votes) or
  SA material; those buckets stay separate.
