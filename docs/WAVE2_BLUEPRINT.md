# Wave-2 blueprint fixes and improvements — implemented vs designed

Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent;
not an official Brunel University London project).
Assistant used: KP26 (Muse assistant) — the only AI assistant used
for this wave; the author remains KEYUR SHAILESHKUMAR PATEL and
takes responsibility for decisions. OSF: **HELD — not submitted.**

Honest labels: **implemented** = code in this repo with a passing
test; **designed** = specified here, not built, never claimed as done.

## Implemented and tested (`src/world_ledger/ledger_ops.py`, `tests/test_wave2.py`)

| Item | Implementation | Limit |
|---|---|---|
| SEAL_FILES expanded | `tools/monthly_update.py`: bulk_index, revision history, sector matrix, refusals, country index, forecast report hash-bound; every bulk staging manifest hash-bound via `manifest["bulk_manifests"]`, recomputed from disk at seal time | Sealing a month whose manifest already exists with different contents is refused (immutability) |
| Forecast seal recompute verify | `ledger_ops.verify_forecast_seal` + seal-time recompute in `monthly_update.seal` | Demo forecast only; no live probability issued |
| Snapshot immutability | `write_manifest_immutable` + seal refusal on differing overwrite; identical rewrite is a no-op | Git history is the audit trail for superseded seals |
| World-change diff | `world_change_diff(old, new)` added/removed/changed/unchanged | File-hash level, not semantic record diff |
| Source health | `source_health(index)` per-source files/bytes/retrieved age/status | Recency/provenance only; never claims values are true |
| Completeness per country/sector | `completeness(index, country_index, sectors)`: per-sector sources/files/bytes/non-empty; per-country snapshot series present of 12 | Country × sector cells labelled `not_joined` until a per-file join check is run — never invented |
| Revision impact | `revision_impact(old, new)` files/bytes delta, sources added/removed/changed | Index level |
| Anomaly detector vs history | `detect_anomalies`: median/MAD robust z against prior points only (no look-ahead); `insufficient_history` / `unknown_missing` labels | Univariate; threshold 3.5 default, not tuned on ledger series yet |
| Entity alias resolution | `resolve_alias`: normalised exact match; ambiguous/absent → unknown | English names + codes only; other languages unknown until a licence-clear source is ingested |
| Temporal known-at vs happened-at | `validate_temporal`: lag label, look-ahead error, missing = `unknown` label | Records do not all carry both fields yet; validator labels, does not fill |
| Uncertainty labels | `validate_uncertainty`: observed/reported/modelled/projected/sampled/aggregate/preliminary/unknown | Applied to new records; bulk entries carry it in coverage/gap text |
| Independent verifier CLI | `python3 tools/verify_ledger.py` one command: recomputes bulk hashes/bytes, licence segregation, 24-sector completeness, revision chain, forecast seal, SHA256SUMS | Exit non-zero lists every error; empty sectors are an error |
| Reproducibility package export | `export_repro_package`: deterministic zip + REPRO_MANIFEST.json hashes; NC quarantine never included; bulk values excluded by default (index only), labelled | Bulk-included export is opt-in and keeps SA under its own path/notice |
| Disaster restore drill | `restore_drill`: extract + verify every manifest hash; path-traversal refused | Tested on the repro package, not on a full 224 MB bulk restore |
| Signed manifest hash chain | `chain_manifest`/`verify_chain`: hash-chained to previous release; optional HMAC-SHA256 signature when the author supplies a key out-of-band | **Unsigned by default** (`unsigned_hash_chained_only`); no key is stored in this repo |

## Designed only (not implemented, not claimed)

- Semantic record-level world diff (decision added/changed/retracted
  with effect chains) — file-hash diff above is the implemented layer.
- Country × sector joined completeness cells for every bulk file.
- Public-key signing (e.g. minisign/cosign) of release manifests;
  HMAC above needs a shared secret and is not public verifiability.
- Tuned anomaly thresholds per series with labelled evaluation.
- Multilingual alias table from a licence-clear source.
- Live source-health polling (health here is from stored provenance).

## Wave-2 staging honesty

Wave2B was present and integrated (FAO, WFP, GDELT sample, EIA,
CHIRPS). Wave2A (religion/sport/disasters/space/cyber), wave2C
(WHO/UNESCO reselected, ILO missing-4) and wave2D (Dec-2026
findings, licence clearance) staging directories were **not present**
in `/tmp` at integration time on this machine, so nothing from them
is integrated or claimed; sectors religion/sport/disasters/space/
cyber remain honestly empty/unknown and WHO/UNESCO/ILO remain the
wave-1 files until that staging is supplied. Fetching is therefore
**not finished** — see `docs/SECTOR_COMPLETENESS.md` and
`docs/REFUSALS.md`.
