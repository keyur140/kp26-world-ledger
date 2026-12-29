# Final Live-Data Exploratory Run — Results (till Dec 2026)

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent)
**Exploratory, not confirmatory.** Protocol sealed before analysis:
`f96e83b571e2f63d47372e2f123f4460c870e7ab4f5ace316053d0f920d082d8`. Run 2026-12-29, before OSF. Assistant: KP26 (Muse), not author.

## Simple reading
Everything inside the Ledger was checked in one final run: **152 files,
224,872,684 bytes, 38 sources, 24/24 sectors,
249 countries by name**. Forecasts sealed **0**, probabilities **0** —
the gate does not pass yet, so we say so instead of guessing.

## Coverage
| Licence bucket | Files | Bytes |
|---|---:|---:|
| bulk | 128 | 205,997,055 |
| bulk_sa | 5 | 18,685,897 |
| quarantine_nc | 19 | 189,732 |

Countries by continent: {'Asia': 52, 'Europe': 51, 'Africa': 58, 'North America': 41, 'Antarctica': 4, 'South America': 14, 'Oceania': 29}. Tiers: {'1': 247, '3': 2}.
Latest values joined 215, unknown 34 (never zero/imputed).
Decision records 20 (deep: ['India', 'Pakistan']),
fresh items 1, promises 3.

## Forecast gate (3/6/12/24/36/48/60 months)
NOT ISSUED at every horizon: no named outcome/falsifier/probability passes readiness gate yet; probabilities 0, honest null. Baseline bar: no-change; Run A no-change best 54/60 vs drift 5, log-drift 1 (honest null, the bar live forecasts must beat).
Scored outcomes 0. Live monthly forecasts start only after OSF + gate pass.

## Dec-2026 gaps (unknown, never filled)
- UNGA Oct-Dec 2026 votes missing/prohibited
- UCDP Dec 2026 not released
- Ember Dec 2026 absent (Nov partial)
- WDI zero 2026 observations
- company-level data unknown

Registry licence status: {'to_verify': 71, 'verified': 37}. Deviations: none.
Recompute: `python3 tools/run_final_exploratory.py`.
