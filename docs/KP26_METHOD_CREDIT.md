# Built with the KP26 Method — credit and reference

Author: KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
KP26 Research Lab (independent; not an official Brunel University London project).
Documents: CC BY 4.0 (`../LICENSE-DOCS.md`).

## Credit

KP26 World Ledger was built with, and is a working application and
proof-of-use of, the **KP26 Method** by KEYUR SHAILESHKUMAR PATEL,
KP26 Research Lab:

- Method repository: https://github.com/keyur140/kp26-method
- Method package: `kp26kit` 1.2.6 on PyPI —
  https://pypi.org/project/kp26kit/ (`pip install kp26kit==1.2.6`)

The Method came first. World Ledger exists because the Method's way of
working — seal before you run, gate before you claim, score against a
baseline, publish the null — was applied to a whole new domain: global
decisions, uncertainty and forecasts. If World Ledger is checkable,
that checkability is the Method working in public-record form.

## Method principles used here

| KP26 Method principle | How World Ledger implements it |
|---|---|
| Seal before analysis | Exploratory, Run A (till 2022) and Run B (till 2026) protocols were SHA-256 sealed before analysis; monthly snapshots carry a SHA-256 manifest and Merkle root. |
| Known-answer / readiness gates | Validator refuses unlabelled, unsourced or mixed-universe records; forecast readiness gate (`src/world_ledger/readiness.py`) refuses demo, null-probability, retrospective and unverified-licence forecasts. |
| Baseline before skill claim | Run A scored drift against the no-change baseline in all 60 cells; no-change won 54/60 — published as an honest null and kept as the bar live forecasts must beat. |
| Null results reported | Empty sectors, null universes, 47.77% snapshot missingness and 34 unknown country joins are listed, never hidden or imputed. |
| Label every claim | Fact / official claim / independent report / inference / forecast / unknown, each with source, date and snapshot hash in the open checker. |
| Licence and provenance gate | Ingestion only from licence-verified sources (37 of 108 families verified; 71 to-verify stay link-and-summarise); third-party series refused until terms are verified. |
| Exact restore, hash-verified | Sealed snapshot containers restore byte-identically under SHA-256 gate; restore failure halts publication. |

## Honest status of the integration

- **Principles implemented:** yes — the table above is running code and
  sealed records in this repository, tested 102/102.
- **`kp26kit` code imported:** not yet. Sealing here is a local SHA-256
  manifest implemented in this project; the `kp26kit` 1.2.6 package
  itself has not been imported or run inside World Ledger. That
  integration (import kp26kit, seal/verify the 2026-12 snapshot with
  it, compare hashes) is the named next test in `KP26_TECH.md`.
- So the credit is exact: World Ledger is proof the Method's
  principles carry to a new domain; it is not yet proof of the
  `kp26kit` package running inside this codebase, and no such claim
  is made.

## How to cite

Cite World Ledger via `../CITATION.cff`, which lists the KP26 Method /
kp26kit as a reference. Cite the Method itself from its repository:
https://github.com/keyur140/kp26-method and PyPI
https://pypi.org/project/kp26kit/ (version 1.2.6).
