# Adversarial audit - wave 1 (2026-12-29)

Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab. OSF HELD.
Attacking our own claims before anyone else has to:

- **"All data / every country / to Dec 2026" is FALSE today.** UNGA
  votes stop 17 Sep 2026, UNSC 29 Sep 2026, UCDP 2026 is preliminary
  Jan-Nov, WDI has zero 2026 observations, V-Dem/HDI end 2025, FAO
  (69 domains) and EIA are absent, IMF/ACLED/SIPRI/Treaty/ICJ/ICC/
  WTO/IDEA are link-only. Sector matrix gaps are the honest record.
- **Licence risk remains:** UN SDG custodian terms, WHO third-party
  credits and WB tier-2 sub-dataset labels are conditional flags, not
  cleared for frozen/commercial redistribution. NC quarantine must
  never leak into a commercial release; SA layer must stay SA.
- **Selection bias:** WHO 18/3,099 and UNESCO 13/5,556 indicators are
  keyword picks (UNESCO skewed male/parity variants); UN SDG is
  first-series-per-indicator with 12 truncated series; ILO lost
  indicators in a gzip tail. Headline rates must not be read off
  proxy/availability indicators.
- **Join risk:** entity frames differ (249 frame vs 296 WB entities
  vs 202 V-Dem vs 242 Natural Earth 50m vs 173 NASA sample points).
  No per-country bulk join is claimed until a mapping pass is tested.
  NASA POWER is one bbox-centre point, not a national mean. WPP
  2024-2026 are projections, not observations.
- **Inference risk:** GDELT norm counts are not events; correlations
  are never causation; Run A drift lost to no-change (54/5/1);
  sealed forecasts 0, probabilities 0. Early-warning and what-if
  sections are labelled templates, not validated systems.
- **Ask risk:** grounded Ask answers only from retrieved inside data
  with citation+hash or explicit unknown; it cannot verify upstream
  truth, only provenance inside this repo.
- **Reproducibility risk:** staging lived in /tmp; manifest copies +
  hashes are stored per source, but re-download may yield revised
  upstream vintages. Dockerfile pins the runtime, not upstream data.
