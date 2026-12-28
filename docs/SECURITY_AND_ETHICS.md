# Security and ethics — KP26 World Ledger

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).
Documents CC BY 4.0; code AGPL-3.0-only or commercial.

## Security posture

- No secrets in repo: secret scans run before commits; credentials
  live only in the secure vault / GitHub app installation, never in
  code, docs, logs or chat.
- CI workflow runs with `permissions: contents: read`; actions to be
  pinned to full commit SHAs before any public launch (noted in the
  workflow file).
- Main branch protection intent: no direct pushes by contributors,
  branch + PR, checks green, only Keyur merges. Live setting to be
  verified in GitHub settings before public launch — not claimed
  until read back.
- Sealed snapshots: SHA-256 + Merkle manifests; restore must match
  hash exactly or the artefact is refused, never repaired silently.
- Ingestion: official API/bulk/RSS first; scraping only where
  robots/terms allow; licence gate refuses unverified sources.
- Dependencies: zero-dependency core; any future dependency needs
  licence + supply-chain review recorded in the docs.

## Ethics posture

- Both sides separate: each government's stated reasons stay
  labelled as claims; independent reporting stays separate;
  inference is labelled inference with evidence for/against.
- No mind-reading, no sovereignty judgements from frame inclusion,
  no ranking that hides entries — sorting may order, never hide.
- Forecasts: defined before outcome, sealed, scored against
  baselines, misses published. No probability until the readiness
  gate passes; no advice to governments or markets is offered.
- People: no personal data beyond public officials' public
  statements; no facial recognition; no sensitive-attribute
  inference from indirect signals.
- Language: author-checked Gujarati/Hindi/English only; other
  languages labelled not native-validated.
- Harm review before public launch: misuse as propaganda,
  selective quotation, and forecast misreading mitigations
  (labels, unknowns, score history) checked with Keyur.

## Not yet done (honest)

- No external security audit, no penetration test, no ethics-board
  review. Phone/PWA security behaviour not tested.
