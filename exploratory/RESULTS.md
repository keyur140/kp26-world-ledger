# Exploratory run results — KP26 Global Uncertainty

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).
**Exploratory, not confirmatory.** Protocol sealed before running:
SHA-256 `a155b3c105bc44c367fe0f0a78cd969307100728e8e0b99bcc6426b13012d5bb` (`exploratory/PROTOCOL.md`). Machine-readable:
`exploratory/results.json`. Private local only; nothing published.

## Q1 Coverage (nulls shown, not hidden)
- Frame: 249 entries, 7 continents,
  tiers {1: 247, 3: 2} (deep pair only at Tier 3).
- Records loaded: 20; sources 11;
  registry 108 families {'to_verify': 71, 'verified': 37};
  unchecked sources listed: 12.
- Nulls: sectors with zero records ['technology_ai_space', 'health', 'education'];
  universes with zero records ['fresh_this_month', 'forecast_futures', 'counterfactual_what_if'];
  signal types with zero decisions
  ['sanctions_trade', 'budgets', 'central_bank_finance', 'energy_food_prices', 'climate_disasters', 'health', 'migration', 'technology_ai_space', 'elections_appointments', 'court_legal', 'infrastructure'];
  eras with zero records ['future'].

## Q2 Counts
Claim types {'fact': 1, 'official_claim': 5, 'report': 12, 'unknown': 2}; universes {'past_origins': 4, 'reality_now': 16};
eras {'dense_live': 10, 'early_modern': 1, 'modern_core': 6, 'origins': 2, 'state_system': 1}; ledger {'context': 2, 'decision': 11, 'event': 5, 'gap': 2};
signals {'None': 4, 'government_decisions': 6, 'military_posture': 4, 'summit_talks_announcements': 3, 'treaty_actions': 3}; fresh items 1.

## Q3 Open checker
16 claim lines, orphans [],
universes {'fresh_this_month': 1, 'reality_now': 15}, reasoning chains on all:
True.

## Q4 Storage / retrieval (re-measured, this machine)
- `data/records.json`: 103,123 B raw, gzip-9 x4.894, brotli-11 x6.196, restore hash match True
- `data/countries.json`: 115,099 B raw, gzip-9 x31.839, brotli-11 x40.902, restore hash match True
- `data/source_registry.json`: 56,449 B raw, gzip-9 x7.202, brotli-11 x8.68, restore hash match True
- `data/indicators.json`: 21,171 B raw, gzip-9 x3.987, brotli-11 x5.611, restore hash match True
- `app/data.js`: 248,012 B raw, gzip-9 x6.24, brotli-11 x7.917, restore hash match True
- `index.html`: 10,521 B raw, gzip-9 x3.08, brotli-11 x3.972, restore hash match True
- Country lookup median 0.15
  microseconds (local index; phone not tested).

## Q5 Forecast format dry run
Months [3, 6, 12, 24, 36, 48, 60]; probabilities issued
0 (none — format only); falsifier on all:
True; fast-effect months [3, 6].

## Q6 Known-answer gates
{'real_data_valid': True, 'registry_valid': True, 'indicators_valid': True, 'unlabelled_refused': True, 'unsourced_refused': True, 'demo_probability_refused': True, 'universe_mixing_refused': True, 'causal_correlation_label_refused': True, 'third_party_series_refused': True}
Failures: none.

## Q7 First ingestion batch (licence-verified only)
World Bank WDI via official API, retrieved
2026-12-28: series ['NY.GDP.PCAP.CD', 'NY.GDP.MKTP.KD.ZG', 'NE.TRD.GNFS.ZS', 'EG.ELC.ACCS.ZS'] x ['IND', 'PAK', 'WLD'],
300 values, 0 missing in range.
Correlations labelled correlation-not-causation with n/period in
`data/indicators.json` and section 16 of the prototype. Third-party WDI
series were refused by the per-series source check.

## Deviations
- First World Bank API fetch timed out once; tool gained polite retry (4 attempts, backoff) and succeeded. No data fabricated.
- Storage re-measurement here is gzip/brotli on current files; full storage.json regeneration is tools/measure_storage.py.

## What this does not show
No confirmatory evidence, no live feed, no scored forecast, no global
completeness. Deep coverage remains India + Pakistan; most of the frame
is Tier 1 unknown. Next confirmatory step needs its own preregistered
protocol sealed before its data are seen.
