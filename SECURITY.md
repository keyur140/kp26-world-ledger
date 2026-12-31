# Security policy — KP26 World Ledger

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab

## Reporting a vulnerability

Email **kp26.research.lab@gmail.com** with a clear subject line
("SECURITY: kp26-world-ledger"). Please do not open a public issue
for a security problem. Include what you found, how to reproduce it,
and what it could affect. You will get a reply when the report has
been read; there is no paid bug-bounty programme.

## Scope and posture

- Public repository and app. No server of its own, no user accounts, no
  personal data collection. The app keeps its settings and favourites on
  the device and works offline.
- Tests run with `permissions: contents: read`. Only the release, the
  wiki copy and the Scorecard workflow may write, each to its own place.
- Snapshots are SHA-256 sealed with a Merkle root; restore is
  hash-gated and refuses on mismatch.
- Ingestion is licence-gated (`data/source_registry.json`); unverified
  sources are link-and-summarise only.
- No secrets, keys or credentials belong in this repository, ever.

## Honest limits

No external security audit or penetration test has been done. See
`docs/SECURITY_AND_ETHICS.md` for the full posture and not-yet-done
list. Fixes go to the current `main`, which the app
serves, and to the next release.
