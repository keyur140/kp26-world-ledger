# Correction workflow - never overwrite

Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab. OSF: 10.17605/OSF.IO/EJZV4.

1. Report: use the data-correction issue template; cite file path,
   SHA-256 from `data/bulk_index.json`, and the exact value challenged.
2. Verify against the source of record (staging manifest copy stored
   per source, then the upstream source). No silent edits.
3. Correct by appending: a correction is a NEW entry in
   `data/revision_history.json` (hash-chained, `src/world_ledger/
   revisions.py`) superseding the old entry; the old value, old hash
   and reason stay visible forever. Sealed snapshots are never edited
   in place; a new snapshot supersedes.
4. Contradictions found by `src/world_ledger/contradictions.py` are
   published as disagreements, not resolved by deletion.
5. Licence corrections move data to a stricter bucket (bulk -> SA ->
   NC quarantine -> refused/link-only) and are recorded the same way.
