# KP26 lab tech inside World Ledger (mixed advanced)

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).
Keyur's decision (2026-12-28): use all KP26 Research Lab tech inside where
it genuinely fits — Shrink, other engines and infrastructure, even PWA —
everything in a mixed advanced way. Simple AND standard reading levels are
both shown by default; deep remains available.

## Honest status words

- **integrated**: built and run in this project, with evidence below.
- **designed**: built in this prototype in that technology's style, but the
  original engine/package not yet imported or tested here.
- **candidate**: audited or planned only; nothing loaded yet.

Never claimed integrated before it is tested. The validator enforces the
status words and requires evidence + next test for every entry.

## Integration map

| Technology | Role here | Status | Evidence | Next test |
|---|---|---|---|---|
| KP26 Method / kp26kit | Sealing, SHA-256 hashes, known-answer gates, honest scoring of every forecast and claim line. | designed | Local SHA-256 snapshot manifest and validator gates run here; kp26kit package itself not imported or tested in this project. | Import kp26kit, run its seal/verify on the 2026-12 snapshot, compare hashes. |
| Vidya Open language engine | Plain-language layers, glossary lessons, language map, future translation; plus Vidya hash mechanism: content-addressed chunk store, dedupe across countries/months/languages, Merkle root per snapshot. | designed | Glossary, reading levels and measured chunk-dedupe design built in this prototype (docs/STORAGE_SHRINK.md); Vidya engine code not imported or run, no translation built or tested. Vidya v0.2.0 Merkle root is prior lab record. Author-checked Gujarati/Hindi/English only. | Run chunk store through Vidya code route; run one summary through Vidya lesson/translation and native-check. |
| EARLY-ACT | Early-warning discipline and source routes for food prices, rainfall and conflict events (WFP/CHIRPS/UCDP/FAO). | candidate | Source routes and licences audited in docs/DATA_CATALOGUE.md; no EARLY-ACT data or code loaded here. | Download one series fresh from publisher with licence re-check and hash snapshot. |
| MEWS | Migration early warning: monthly sealing, scoring, baselines and future-data guard for the 3/6-month horizons. | candidate | Method reuse designed; MEWS data-card/licence audit not done, no MEWS data loaded. | Read MEWS data card, then design one migration signal with baselines. |
| Regional Opportunity Finder | Trade/jobs indicators route (BACI, ILOSTAT) for sector numbers and correlations. | candidate | Licence audit done; no indicator series loaded, no correlation computed. | Load one BACI/ILOSTAT series after licence re-check, with definition and freshness. |
| AI AUDIT ACT KP26 | Promise-versus-evidence audit style for the promise tracker and decision follow-through. | designed | Promise tracker built in that style here; Audit engine code not imported or run. | Run promise tracker records through Audit evidence checks. |
| Discovery Horizon + Replication-Oracle | Source disagreement kept visible; independent rerun/replication checks before any claim is upgraded. | designed | Disagreements board and rerun rule designed; no independent rerun has happened. | Second calculation of one month's records by a separate route, compare. |
| Charter-Eval | Evaluation integrity: placebo/baseline controls so forecast skill is not claimed from noise. | candidate | Design rule only; no Charter-Eval code or labels used here. | Add baseline/placebo scoring to first real forecast month. |
| KP26 Shrink | Store every decision record precisely in small data: columnar recipe+residual records, delta snapshots, sealed .kp26 evidence packs, exact restore hash gate. | designed | Measured storage + text-class tests in docs/STORAGE_SHRINK.md; local kp26shrink.py exact pack/unpack of data/records.json tested, container stored in snapshot, restore hash matched. Installed PyPI kp26-shrink package not tested; local copy is old. | Pack with current kp26-shrink package, restore byte-identical on phone, measure restore time there. |
| FS-AI infrastructure | Fast deep retrieval/index layer over the five universes: precise lookup, deep storage access, forecast input assembly in the deep. | candidate | Design + measured local retrieval timing on current prototype data in docs/STORAGE_SHRINK.md; FS-AI code not imported, audited or run here. Interpretation to-confirm with Keyur. | Audit FS-AI repo route, run its retrieval on this snapshot, compare timing/precision vs local index. |
| PWA (installable offline app) | Installable, offline-capable shell so the checked monthly snapshot works on a phone without a live feed. | integrated | Manifest, service worker and local icons built and file-checked here; install on a real phone not tested. | Serve locally, install on Keyur's phone, open offline, check panels. |
| Dashboard / website / Hugging Face | Public surfaces for the lab record once Keyur approves each exact step. | candidate | Nothing published; approval-gated by Keyur's separate yes for each surface. | Keyur decision first; then one surface, read-back verified. |

## PWA

`manifest.webmanifest` + `sw.js` + locally generated `icons/icon-192.png`
and `icons/icon-512.png` (no external assets). Served over http(s), the
checked monthly snapshot is installable and opens offline; the service
worker caches only the local shell, never external source pages, and never
makes data live. Opening `index.html` from `file://` still works: the
service worker registers only on http(s). **PWA install on a real phone is
not tested yet** — Keyur's phone check is still owed.

## Evidence packs (Shrink layer)

`tools/evidence_pack.py` exports `snapshots/2026-12/EVIDENCE_PACK.json`:
SHA-256 of every pack file, all claim IDs, source IDs and the snapshot
hash. `tools/measure_storage.py` measures exact storage sizes, per-record
bytes, labelled projections and text-class compression (repetitive/
templated and synthetic recipe vs real structured records and prose) in
`docs/STORAGE_SHRINK.md`; 10,000x is reported only where measured
(synthetic/templated), never for real records. A local kp26shrink.py exact
container of `data/records.json` is stored in the snapshot with restore
hash matched. Status remains **designed, not integrated**: the installed
PyPI kp26-shrink package was not tested here and the local copy is old.

## Reading levels default

Simple + standard together by default (validator-enforced
`default_reading_levels`), simple-only / standard-only / deep still
selectable. Simplification never strengthens a claim.

## Information multiverse

Five universes over the same entities (Past/Origins, Reality Now, Fresh
This Month, Forecast Futures, Counterfactual What-If), universe label on
every record/claim line, validator refuses mixing forecast/counterfactual
into reality. Interpretation labelled to-confirm with Keyur. See
`docs/MULTIVERSE.md`.
