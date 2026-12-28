# KP26 World Ledger — Exploratory Run A (till 2022) Results

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent)
**Exploratory, not confirmatory.** Protocol sealed before analysis: `503a3af13b27f584c80b52f7084475b886078ad90fcf04bb5afd2c283e54df4f`.
Pseudo-out-of-sample only: values retrieved in 2026 may be revised;
entity/series selection is the 2026 choice. No probability issued.

## Coverage till 2022
Economies 217 of 296 entities, 12 series, values 92951 of 164052 cells (missing 43.34%, never imputed).

| Continent | Economies | Coverage |
|---|---:|---:|
| North America | 34 | 50.4% |
| Asia | 50 | 57.77% |
| Africa | 54 | 61.49% |
| Europe | 46 | 54.75% |
| South America | 12 | 78.56% |
| Oceania | 19 | 46.12% |
| Unjoined | 2 | 17.66% |

## Strongest 2022 correlations (correlation, not causation)
| Series A | Series B | r | n |
|---|---|---:|---:|
| NY.GDP.PCAP.CD | NY.GNP.PCAP.CD | 0.9815 | 201 |
| NE.TRD.GNFS.ZS | NE.EXP.GNFS.ZS | 0.9587 | 183 |
| NE.TRD.GNFS.ZS | NE.IMP.GNFS.ZS | 0.946 | 183 |
| EG.ELC.ACCS.ZS | SI.POV.DDAY | -0.8617 | 72 |
| NE.EXP.GNFS.ZS | NE.IMP.GNFS.ZS | 0.8148 | 183 |

## Forecast-style pseudo-out-of-sample checks (2018-2022 targets)
Cells reported 60, insufficient 0. Best-by-MAE cell wins: {'no_change': 54, 'log_drift': 1, 'drift': 5}. Full per-series/horizon MAE, RMSE,
sMAPE and direction accuracy: `results.json`. Baselines only;
this tests pipeline/baseline behaviour, not live forecast skill.

## Nulls and deviations
- 0 series/horizon cells insufficient (n<30), reported not hidden.
- Health/education/technology/environment/military/population: no series loaded (third-party refused).
- Deviations from protocol: none.
