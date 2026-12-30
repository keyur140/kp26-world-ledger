# Wave 3 integrity + freeze gate (2026-12-29)

> **Historical record (2026-12-29, pre-release stage).** Numbers and
> OSF/public status below describe that stage; current state is
> public v0.1.2, OSF 10.17605/OSF.IO/EJZV4, Zenodo
> 10.5281/zenodo.25774259 — see README.md.

Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent).
Assistant used: KP26 (Muse assistant), the only AI assistant.
OSF: **HELD - not submitted.** No push, no final exploratory run.
Expansion stops here: no wave 4; next step is the author's freeze
decision, then final exploratory run, then OSF exact-text approval.

## Final integration (wave2A + wave2C + wave2D)

Licence-segregated totals: **144 files, 224,473,051 bytes, 34 sources**
(bulk 121 / 205,597,910 B licence-clear; bulk_sa 5 / 18,685,897 B
CC BY-SA separate; quarantine_nc 18 / 189,244 B non-commercial only,
never commercial redistribution). **24/24 sectors non-empty** -
exact coverage/denominator/gap per sector in
`docs/SECTOR_COMPLETENESS.md`; provenance per file in
`data/bulk_index.json`.

- Wave2A: religion CIA Factbook CC0 (236 entities, 1,715 share rows);
  sport Olympic medal table CC BY (1,929 rows, 1896-2026); disasters
  ReliefWeb via HDX CC BY (3,723 disasters, 1981-2026 partial);
  space GCAT CC-BY aggregates (71,844 standard-catalog objects);
  cyber CISA KEV CC0 in clear bulk (1,870 entries) and EuRepoC
  CC BY-NC in NC quarantine only (3,414 incidents, 2000-2024).
  Refused: Pew, ARDA, EM-DAT, UNOOSA index (`docs/REFUSALS.md`).
- Wave2C: WHO both-sex headline 32 indicators **replaces** wave-1
  file (162,587 rows; female-only headline indicators excluded by
  the both-sex rule and listed as a gap, not silently dropped;
  167 tobacco rows are 2027-2030 projections, labelled projected);
  UNESCO UIS both-sex 20 **replaces** wave-1 file inside bulk_sa
  ShareAlike (186,607 rows; 77,567 NATIONAL / 109,040 REGIONAL);
  ILO missing-4 added (19,564 rows; 15/15 chosen indicators).
- Wave2D: `docs/LICENCE_CLEARANCE.md` (SDG / World Bank tier-2 /
  WHO all CONDITIONAL, none flipped to unconditional) and
  Dec-2026 aggregates: UNGA Dec sittings partial (NC quarantine),
  UNSC resolutions 2830-2847 list (NC quarantine), UCDP downloads
  listing (no Dec 2026 release), Ember 2026 rows by month (no Dec
  month; Nov partial), World Bank tier-2 glossary sample.

## Wave 3 - implemented and tested (`src/world_ledger/wave3.py`,
`tests/test_wave3.py`)

- Adversarial mutation detection: byte flip (hash), deleted bulk,
  licence change into clear bulk, duplicate entry, unit alteration,
  future leakage (`known_at` after as-of), manifest swap.
- Evidence independence: source-family graph with shared-custodian
  dependence edges and effective independent family count.
- Comparability engine: refuses differing definition, unit,
  boundary or population, with reasons.
- Historical replay `--as-of` semantics (`replay_as_of`): records
  known after the date are excluded and counted.
- Claim robustness remove-source: does support survive removal?
- Integrity report per check, plain + standard rendering, **no
  grand score by design**; failures listed, never averaged away.
- Forecast tournament (Brier + log score ranking) and uncertainty
  decomposition (variance shares; zero variance = unknown).
- Known-answer canary gates; denominator registry (refuses a
  series with no denominator); silent-failure heartbeat; licence
  expiry recheck list; automated anomaly review queue with
  auto-dispositions (no human gating/slowing; humans audit);
  India + seeded-random country audit tool.

## Final five - implemented and tested

1. Protocol/preregistration lock + hash-chained amendments,
   tamper-evident (`lock_protocol`, `amend_protocol`,
   `verify_protocol`). The lock mechanism is implemented; the
   final protocol text itself still needs the author's exact-text
   approval before OSF - that approval is **not** claimed here.
2. Statistical known-answer lab (exact mean/Brier/BH answers).
3. Negative controls + multiple-testing governance
   (Benjamini-Hochberg; negative control must show ~no effect).
4. Independent verifier clean-environment command
   (`python3 -I tools/verify_ledger.py`, isolated interpreter);
   run in the final audit, result in the freeze table below.
5. PROV/FAIR/RO-Crate package builder: `ro-crate-metadata.json`
   with per-file SHA-256, licence and `prov:wasDerivedFrom`;
   NC files are listed with licences, never copied in.

Designed only, **not implemented** (labelled, not claimed):
live monthly forecast issuance, phone PWA install test, per-series
World Bank tier-2 and per-indicator WHO credit verification,
249-frame joins for GEC/FIPS/NOC/name-coded sources, human
labelling. No wave 4 will be started without the author's word.

## Freeze gate table - evidence, failures not hidden

| Gate | Evidence | Verdict |
|---|---|---|
| 24/24 sectors non-empty | `docs/SECTOR_COMPLETENESS.md` regenerated; verifier `sectors_non_empty=24` | PASS |
| Licence segregation | verifier + wave3 mutation tests: NC only in quarantine_nc and never commercial; SA only in bulk_sa | PASS |
| Bulk provenance hashes | verifier recomputes all 144 file hashes/bytes | PASS (final audit) |
| Tests | full suite count in README/CHANGELOG final entry | PASS (final audit) |
| SHA256SUMS + zip | regenerated last, verified in final audit | PASS (final audit) |
| Dec-2026 completeness | UNGA/UNSC Oct-Dec 2026 votes missing from dataset files; UCDP Dec absent; Ember Dec month absent; WDI zero 2026 observations | **FAIL - known gap** |
| Conditional licences | SDG, WB tier-2, WHO conditional (`docs/LICENCE_CLEARANCE.md`); per-indicator/series checks owed | **FAIL for frozen/commercial redistribution** |
| Female-only health headline | excluded by both-sex rule; separate layer not built | **FAIL - known gap** |
| OSF | HELD, not submitted; exact-text approval needed again | **HELD by author sequence** |
| Final exploratory run | not run (author sequence: freeze first) | **NOT RUN** |
| Real-phone PWA test | not tested | **NOT TESTED** |

**Freeze gate verdict: NOT READY TO FREEZE as a complete-to-Dec-2026
record.** The integrity machinery passes; the data record still has
the named Dec-2026 and conditional-licence gaps above. Freezing now
would freeze those gaps in. Author decision needed: freeze with
gaps declared, or close gaps first. Nothing is submitted, pushed or
released by this document.


## Gap-closing update 2026-12-29

See `docs/GAP_CLOSING_2026-12-29.md`: UNSC Q4 and WHO female closed; licence per-series lists recorded; UNGA/UCDP/Ember/WDI Dec-2026 source-impossible today. Freeze decision remains author's.
