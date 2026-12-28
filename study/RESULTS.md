# KP26 World Ledger — Whole-World Exploratory Study Results

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent)
**Exploratory, not confirmatory.** Protocol sealed before analysis:
`a28f9d2e95b7c25618fe8d71e8b76206dab70b57f32cae5cef763dcd448d9ee5`. Snapshot manifest: `2074c482649d9a633198920829a44515b653fdcf984837b1c5df1a2a239f8199`.

## Coverage (Q1/Q2)
Entities 296 (217 economies + 79 aggregates),
12 series, 1960–2024, values present 120593
of 230880 cells
(missing 47.77%, never imputed).

| Continent (frame join) | Economies | Values | Coverage |
|---|---:|---:|---:|
| Africa | 54 | 26117 | 62.01% |
| Asia | 50 | 22800 | 58.46% |
| Europe | 46 | 19944 | 55.59% |
| North America | 34 | 13499 | 50.9% |
| Oceania | 19 | 6911 | 46.63% |
| South America | 12 | 7383 | 78.88% |
| Unjoined | 2 | 292 | 18.72% |

Sectors with whole-world data: economy, trade, energy (electricity access),
development (poverty, Gini — sparse). Refused/unknown sectors: health,
education, technology, environment, military, population (third-party WDI
series refused until own terms verified; see docs/WORLD_SNAPSHOT.md).

## Strongest 2024 cross-country correlations (Q3, exploratory)
Correlation, not causation. Aggregates excluded; n = countries.

| Series A | Series B | Pearson r | n |
|---|---|---:|---:|
| NY.GDP.PCAP.CD | NY.GNP.PCAP.CD | 0.9836 | 198 |
| NE.TRD.GNFS.ZS | NE.EXP.GNFS.ZS | 0.9575 | 174 |
| NE.TRD.GNFS.ZS | NE.IMP.GNFS.ZS | 0.9442 | 174 |
| NE.EXP.GNFS.ZS | NE.IMP.GNFS.ZS | 0.8091 | 174 |
| NV.AGR.TOTL.ZS | EG.ELC.ACCS.ZS | -0.685 | 187 |
| NV.AGR.TOTL.ZS | NV.SRV.TOTL.ZS | -0.6219 | 188 |
| NY.GDP.PCAP.CD | NE.EXP.GNFS.ZS | 0.5412 | 173 |
| NY.GDP.PCAP.CD | NV.SRV.TOTL.ZS | 0.5364 | 189 |
| NY.GNP.PCAP.CD | NV.SRV.TOTL.ZS | 0.5332 | 188 |
| NY.GNP.PCAP.CD | NV.AGR.TOTL.ZS | -0.5242 | 187 |

Full pairs (2024 and 2000–2024 means), change distributions 2000→2024,
ledger state and decade counts: `study/results.json` (recomputed by
`tools/run_study.py`, charts data included there).

## Nulls and deviations
- Sectors health/education/technology/environment/military/population: no whole-world series loaded (third-party WDI refused).
- Poverty/Gini sparse: see per-series missingness in docs/WORLD_SNAPSHOT.md.
- No forecast probability issued; scored outcomes = 0.
- Deviations from protocol: none.
- No forecast probability issued. Scored outcomes: 0.
