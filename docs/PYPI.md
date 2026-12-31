# kp26-world-ledger

**KP26 World Ledger — Global Uncertainty, Decisions and Forecasts. A
checkable decision-and-forecast ledger: every country by name, every
claim labelled, sourced and checkable, and no forecast issued until a
readiness gate passes.**

This package is the command-line toolkit of
[KP26 World Ledger](https://github.com/keyur140/kp26-world-ledger),
an independent research project of the KP26 Research Lab. It needs
Python 3.10 or newer and no other package (brotli is optional; storage
falls back to gzip when it is absent).

```bash
pip install kp26-world-ledger
world-ledger --help
```

## Try it in a minute

The data lives in the repository, so run the data commands from a
clone of it (the installed package alone has no ledger data):

```bash
git clone https://github.com/keyur140/kp26-world-ledger
cd kp26-world-ledger
world-ledger countries            # every country by name (249), India special focus
world-ledger country India        # one country, latest snapshot values or unknown
world-ledger validate             # validate records, registry, storage, indicators
world-ledger forecast-score --help
```

`world-ledger --help` lists every command: `validate`,
`ingest-world-bank`, `snapshot`, `seal`, `chunk`, `shrink-pack`,
`restore`, `query` (alias `index`), `countries`, `country`,
`forecast-score` and `study-check`.

## What the ledger holds (December 2026 snapshot)

- **249 countries and territories by name** across 7 continents, with
  India as the special focus and Pakistan as the deep pair. Deep
  checked decision records exist for India and Pakistan only.
- A whole-world snapshot of **296 entities, 12 series and 120,593
  values**, with 47.77% of cells missing in the source. Missing stays
  missing: values are never imputed and never shown as zero.
- Decision coverage of **195 A + 49 B + 4 C = 248/249** entries with
  any record inside, in explicitly separate tiers, and 1 honest
  UNKNOWN (US minor outlying islands). That is any-record coverage,
  not 248 deep records.
- Exploratory results only so far: a no-change baseline was best in
  54 of 60 series–horizon cells in Run A, and the final live-data
  exploratory run issued **zero probabilities** — the forecast gate
  refused at every horizon. No live forecasting skill is claimed.

Every claim is labelled fact, official claim, independent report,
inference, forecast or unknown, and every number carries its source
and date. A forecast is a sealed, scored commitment, or it is not
issued.

## Read more

- [Repository and full README](https://github.com/keyur140/kp26-world-ledger)
- [Live app (PWA)](https://keyur140.github.io/kp26-world-ledger/)
- [Wiki](https://github.com/keyur140/kp26-world-ledger/wiki)
- [Novelty and state (SOTA comparison)](https://github.com/keyur140/kp26-world-ledger/blob/main/docs/NOVELTY_AND_STATE.md)
- [Changelog](https://github.com/keyur140/kp26-world-ledger/blob/main/CHANGELOG.md)
- [OSF preregistration, DOI 10.17605/OSF.IO/EJZV4](https://doi.org/10.17605/OSF.IO/EJZV4)
- [Zenodo archive, DOI for all versions 10.5281/zenodo.25768572](https://doi.org/10.5281/zenodo.25768572)

## Author, licence and citation

**KEYUR SHAILESHKUMAR PATEL**, ORCID
[0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X).
(1) MSc Artificial Intelligence student, Department of Computer
Science, Brunel University London, UK. (2) Independent researcher,
KP26 Research Lab. *Conducted independently; not an official Brunel
University London project.*

The code is under AGPL-3.0-only, or a paid
[commercial licence](https://github.com/keyur140/kp26-world-ledger/blob/main/COMMERCIAL.md).
The documents are under
[CC BY 4.0](https://github.com/keyur140/kp26-world-ledger/blob/main/LICENSE-DOCS.md).
Third-party data keeps its own terms. To cite the project, use
[CITATION.cff](https://github.com/keyur140/kp26-world-ledger/blob/main/CITATION.cff).

KP26, the Muse assistant, helped to build and test this project under
the author's direction. Claude (Anthropic) checked and repaired it on
31 December 2026. Neither is an author.
