# KP26 World Ledger — benchmarks (measured, honest)

Author: KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
Documents: CC BY 4.0. Code: AGPL-3.0-only or commercial.

Measured 2026-12-29T15:44:50.426335+00:00 on Linux-7.0.0-58-generic-x86_64-with-glibc2.39, Python 3.12.3, 4 logical CPUs. Recompute: `python3 tools/run_benchmarks.py` (writes `benchmarks/results.json` and this file).

**Method.** Median of repeated runs on this machine only; repeat counts recorded per row. Warm filesystem cache (files already read in this session). No competitor system was run on matched inputs, so no comparative claim is made.

## Headline table

| Benchmark | Measured result | Repeats |
|---|---|---|
| Validator wall time | median 0.677793 s (min 0.66844, max 0.697579) | 5 |
| Test cases discovered | 136 | — |
| Country search (249 entries) | India: 61.0 µs/2 hits, Pakistan: 60.0 µs/1 hits, United: 60.0 µs/2 hits, IN: 59.0 µs/35 hits, germany: 60.0 µs/1 hits, zz-no-match: 59.0 µs/0 hits | 200 each |
| Find India | 61.0 µs | 200 |
| Snapshot load (2,729,886 B, 296 entities, 12 series) | median 0.066941 s | 5 |
| Chunk store | 42 chunks, 42 unique, 0 duplicates in file, 0 new on identical re-put, restore hash match: True | 1 |
| UI data payload | 1,042,219 B (gzip 136,414 B) | — |
| Coverage | 120,593 values of 230,880 cells, 47.77% missing; 215/249 entries with latest values, 34 unknown | — |

## Storage ratios (exact files, restore hash gated)

| File | Bytes | gzip ratio | brotli ratio | Restore hash |
|---|---:|---:|---:|---|
| data/world_snapshot.json | 2,729,886 | ×1.902 | ×2.618 | True |
| data/records.json | 103,178 | ×3.641 | ×4.592 | True |
| data/country_index.json | 372,791 | ×8.648 | ×12.111 | True |
| app/data.js | 1,042,219 | ×5.723 | ×8.767 | True |

Ratios are original ÷ packed-envelope bytes for these exact files. Real records compress only as far as their entropy allows; no extreme ratio is claimed for real data.

## Forecast scoring vs baselines (Run A, exploratory)

60 series-horizon cells, origins [2017, 2021], horizons [1, 5] years, probabilities issued 0. Means below are unweighted across cells (each cell counts once, regardless of its n).

| Method | Cells present | Cells best by MAE | Mean sMAPE % | Mean direction accuracy |
|---|---:|---:|---:|---:|
| no_change | 60 | 54 | 23.67 | None |
| drift | 60 | 5 | 30.141 | 0.5182 |
| log_drift | 20 | 1 | 10.333 | 0.6235 |

**Honest read.** No-change baseline best in most cells; naive drift does not beat it here. Live sealed forecasts must beat this bar to claim skill. Method means cover different cell sets (log_drift only where defined), so means are not directly comparable across methods.

## Limits

- Single machine, single run day; timings will differ elsewhere.
- Phone/browser rendering and PWA install not measured here.
- Forecast rows are Run A exploratory baseline checks, not live skill.
- Compression ratios are for these exact files; real records compress only as far as their entropy allows.
- Validator output at measurement: `VALID records=20 countries=249 sources=11 signals=15 fresh=1 claims=16 decisions=11 registry_families=108 licence_verified=37 to_verify=71 storage_files=12 avg_decision_bytes=752.45 indicators=4 correlations=9 country_index=249 special_focus=India`.
