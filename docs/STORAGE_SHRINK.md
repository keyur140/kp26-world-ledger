# Storage and KP26 Shrink — measured, not promised

KP26 World Ledger — Global Uncertainty, Decisions and Forecasts.

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).
Measured 2026-12-28 by `tools/measure_storage.py`. Exact byte counts; gzip level 9 (mtime 0) and brotli quality 11 measured locally; restore = brotli decompress + SHA-256 hash gate.

Keyur's direction: each and every single decision across the whole globe, stored with KP26 Shrink toward KB/MB scale, restoring quickly and precisely. This doc shows where that is measured, where it is projection, and where the entropy wall stands.

## Measured files

| File | Raw B | gzip-9 B | gzip x | brotli-11 B | brotli x |
|---|---:|---:|---:|---:|---:|
| `data/countries.json` | 115,099 | 3,615 | 31.839 | 2,814 | 40.902 |
| `data/records.json` | 103,195 | 21,099 | 4.891 | 16,691 | 6.183 |
| `data/source_registry.json` | 56,449 | 7,838 | 7.202 | 6,503 | 8.68 |
| `data/indicators.json` | 21,171 | 5,310 | 3.987 | 3,773 | 5.611 |
| `data/storage.json` | 12,243 | self-referential | – | self-referential | – |
| `app/data.js` | 1,046,617 | self-referential | – | self-referential | – |
| `index.html` | 25,633 | 6,862 | 3.735 | 5,643 | 4.542 |
| `app/app.js` | 169,537 | 53,034 | 3.197 | 43,617 | 3.887 |
| `app/styles.css` | 20,105 | 5,368 | 3.745 | 4,680 | 4.296 |
| `snapshots/2026-12/MANIFEST.json` | 1,917 | self-referential | – | self-referential | – |
| `snapshots/2026-12/EVIDENCE_PACK.json` | 2,919 | self-referential | – | self-referential | – |
| `snapshots/2026-12/records.json.kp26` | 20,186 | 18,256 | 1.106 | 17,726 | 1.139 |

## Per decision record (measured)

- Decision records loaded: 11
- Compact JSON average: 752.45 B (min 649, max 908)
- Structured array brotli-11: 1,671 B (x4.961)
- Columnar recipe+residual brotli-11: 1,691 B (x3.27), exact restore verified in the measuring tool

## Projections (labelled projection, assumptions below)

| Decision records | Raw compact | Brotli | Columnar+brotli |
|---:|---:|---:|---:|
| 1,000 | 752,450 B | 151,909 B | 153,727 B |
| 10,000 | 7,524,500 B | 1,519,091 B | 1,537,273 B |
| 100,000 | 75,245,000 B | 15,190,909 B | 15,372,727 B |
| 1,000,000 | 752,450,000 B | 151,909,091 B | 153,727,273 B |

Projection, not measurement: assumes future decision records match the measured average compact size and compressibility of the 11 loaded decisions. Excludes sources, claim lines, indexes, evidence files and container manifest overhead. Larger corpora usually compress somewhat better per record (shared dictionary); richer real records may be larger. Re-measure every month.

## Text classes (measured separately)

- **Repetitive / templated text (synthetic, generated for this test)**: 2,277,780 B, gzip-9 249,977 B (x9.112), brotli-11 66,363 B (x34.323), restore 0.006397s, hash match True. 50,000 templated lines differing only by number. Extreme repetition; not real decision text.
- **Structured decision records (real, this prototype)**: 8,289 B, gzip-9 2,083 B (x3.979), brotli-11 1,671 B (x4.961), restore 0.000112s, hash match True. 11 decision records as compact JSON.
- **Prose-like decision text (real titles/summaries/unknowns)**: 4,363 B, gzip-9 2,007 B (x2.174), brotli-11 1,522 B (x2.867), restore 9.1e-05s, hash match True. Human prose from the loaded records; entropy wall applies.
- **Synthetic recipe regeneration (recipe vs generated)**: 2,277,780 B regenerated from 111 B recipe (x20,520.5). Recipe regenerates the templated corpus exactly. Only possible because the corpus is synthetic and templated; real decisions cannot be regenerated from a recipe.

Prior lab results (supplied record, not re-measured here): repetitive text x1,549, prose-like x7.6, synthetic recipe x66,818 only because synthetic.

**10,000x honesty:** 10,000x-class shrink is measured only for synthetic/templated recipe regeneration. Real structured decision records and prose measure single-digit ratios here. Never claim 10,000x for real records unless measured on them.

## KP26 Shrink local exact test

- local ~/workspace/kp26-shrink-repo/kp26shrink.py (tool_version 0.5.0-intelligent; old local copy, PyPI package not tested); mode exact via brotli-11: 103,195 B -> payload 16,691 B, container 20,186 B (x5.112), pack 0.908s, restore 0.131s, restore hash match True. Container: `snapshots/2026-12/records.json.kp26` (binary, declared not on GitHub like bulk binaries; hash gate runs where present).

## Content-addressed chunk store (Vidya mechanism)

- Chunk records, claim lines, glossary lessons, countries and registry entries; SHA-256 address per chunk.
- Hash is address + proof, not storage itself: the chunk bytes still live once in the chunk store.
- Dedupe identical chunks across countries, months and languages (same text stored once, referenced by hash).
- Merkle root per monthly snapshot over sorted chunk hashes, as Vidya Open v0.2.0 already uses a Merkle root (prior lab record).
- Shrink-compress the unique-chunk store exact; restore reassembles by hash and must pass the hash gate.
- String-value chunks measured: 5,409 total, 1,793 unique (3,616 duplicates); 123,737 B -> 59,170 B unique (52.18% dedupe saving); unique blob brotli-11 18,737 B; binary hash index 57,376 B; Merkle root `5cad489bd6e3b301e5ad2d87681355a11ac2605771bf95293f9c5ac6b87dc48d`.
- Record chunks measured: 377 total, 377 unique, 140,226 B; Merkle root `c3e3a87a6622568d9c129e02ca5161bf526f96431eb93a0749faf444f5f52210`.
- Dedupe measured within current prototype data only (one month, one language). Cross-month and cross-language dedupe is designed, not yet measured. Vidya integration status: designed, engine not run here.

## Fast retrieval timing (FS-AI layer, measured local index)

- Status: candidate_fs_ai_not_run. Local in-memory index timing measured on this machine; FS-AI code not imported or run. Five universes approved by Keyur 2026-12-28.
- Index sizes: {'countries': 249, 'records': 20, 'claims': 16, 'chunks': 1793}
- country_lookup: 0.06 microseconds/query (median)
- record_lookup: 0.06 microseconds/query (median)
- claim_lookup: 0.06 microseconds/query (median)
- universe_filter: 0.09 microseconds/query (median)
- chunk_hash_lookup: 0.06 microseconds/query (median)
- ledger_decision_filter: 0.9 microseconds/query (median)

## Architecture

- Structured decision records stored columnar recipe+residual: keys once, repeated values dictionary-coded across months, residual rows kept exact.
- Delta snapshots: each month stores new/changed records plus hashes of unchanged shards; full snapshot hash sealed.
- Sealed evidence packs (.kp26 exact containers) per month; restore must pass SHA-256 hash gate or refuse.
- Dictionary/dedupe across months for actors, sectors, source IDs and boilerplate; prose summaries remain residual text.
- Entropy wall: synthetic/templated content regenerates from recipes; real noisy evidence compresses far less. KB/MB scale comes from structured records + deltas, not magic.

Restore rule: exact mode only for records/evidence; SHA-256 of the restored bytes must match the sealed hash or restore refuses. Speed is measured per test above on this machine; phone restore time is not tested yet.
