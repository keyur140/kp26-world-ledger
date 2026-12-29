# KP26 World Ledger — Decision-Coverage Expansion, 54 Unknown (Protocol)
Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent) · ORCID 0009-0008-5261-043X
Date: 2026-12-29 · EXPLORATORY, sealed before analysis · Assistant: KP26 (Muse), only assistant, not author
OSF preregistration 10.17605/OSF.IO/EJZV4 · Zenodo v0.1.0 10.5281/zenodo.25768573
Purpose (Keyur approved): expand licence-clear sources to cover the 54 frame
entries with no bulk decision-like record in the sealed decision-coverage run
(195/249, protocol 82dee828…), rerun coverage, full PDF, all green.
## Tiers fixed before analysis (never merged into one claim)
A. Original bulk decision-like (UNGA/UNSC votes NC, WB projects, IPU NC-SA):
   unchanged 195/249. Expansion never rewrites tier A.
B. Licence-clear government/election records (new):
   B1 CIA World Factbook Government profile via factbook.json (CC0 1.0 /
      US public domain; final edition Jan 2026): count of Government fields
      per matched entity (government type, executive/legislative/judicial,
      suffrage, parties, dependency status, legal system, intl participation…).
      A profile is government-record evidence, NOT a dated decision.
   B2 Wikidata elections (CC0 structured data): distinct election items
      (instance/subclass of election Q40231) with country (P17) = frame
      alpha-2; for the 54 also located-in (P276/P131*) the territory, since
      French-department elections are filed under France. Election items are
      decision events; counts are Wikidata coverage, not a complete register.
C. Licence-clear context records already inside (new counting only):
   C1 ReliefWeb disasters affected-country rows (CC BY via HDX, inside bulk):
      disaster-context rows, NOT decisions.
   C2 Natural Earth 50m admin-0 feature presence (public domain, inside bulk):
      frame/geography presence, NOT a decision.
## Rules
All 249 reported; expansion columns computed for all 249 where source allows.
Zero = none inside that source, labelled UNKNOWN for real-world decisions —
never "no decisions happened". No invented decisions. Licence buckets separate.
Headline must state tiers separately (A + B-only + C-only + still unknown).
Outputs: results.json, RESULTS.md, docs/DECISION_COVERAGE_EXPANSION_2026-12-29.md
+ full PDF (all 249 names, verified by extraction), README/docs-index/CHANGELOG
rows, new seal, SHA256SUMS last. Runner refuses on protocol seal mismatch.
