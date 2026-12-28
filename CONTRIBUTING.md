# Contributing to KP26 World Ledger

Author: KEYUR SHAILESHKUMAR PATEL

This project is local and private for now. These rules apply from the
start so the history stays clean if it ever goes public.

## Branches and merging

- Never push to `main`. Work on a branch and open a pull request.
- Only Keyur merges. A contributor never merges their own pull
  request, and nobody pushes directly to `main`.
- One job, one branch at a time. Say what will change before changing
  it, and keep the change to exactly that.

## Locked and sealed files

- Never edit locked study files, sealed snapshots, results or dated
  records, not even one space. If a locked file looks wrong, write
  the problem down and tell Keyur; do not repair it in place.
- Never rebuild a seal or fingerprint list to make a check green.

## Honesty rules

- Every number comes from a file or a run you opened today, never
  from memory.
- Demo forecasts carry `probability: null` and are never scored or
  presented as real forecasts.
- A source is ingested only when its licence is verified in
  `data/source_registry.json`. Unverified sources are
  link-and-summarise only.
- Say what you did not test. "Not tested" is a good answer.

## Licence

Dual licence, the same as AI AUDIT ACT KP26: code is AGPL-3.0-only
(`LICENSE`) or commercial (`COMMERCIAL.md`); documents are CC BY 4.0
(`LICENSE-DOCS.md`). By contributing you agree your contribution is
licensed under the same terms. Keep the
`SPDX-License-Identifier: AGPL-3.0-only` header on every code file.
Third-party data keep their own terms; never add data whose licence
is not verified in `data/source_registry.json`.

## Main-branch protection

`main` is protected by rule, and by GitHub branch protection when the
private repo is pushed: no direct pushes to `main` by anyone,
including the author’s tools; every change arrives by branch + pull
request, checks green, and only Keyur merges. Contributors work from
a fork or their own branch and never commit to `main`.

## Checks before a pull request

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
PYTHONPATH=src python3 -m world_ledger validate
PYTHONPATH=src python3 -m world_ledger --help
```

Read the whole diff line by line before saying it is done, and check
for hidden characters in changed text files.
