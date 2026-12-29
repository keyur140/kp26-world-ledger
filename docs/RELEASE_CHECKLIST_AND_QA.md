# Release checklist and QA — KP26 World Ledger

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab. Private, test-signed only. No public release without author's explicit yes.

## Product polish
- Performance: static PWA, no framework, dictionary loaded once, DOM translation only on language change/mutation, offline assets in APK.
- Error states: global error notice in top bar; download falls back to share; share cancel is silent; offline status shown.
- Empty states: Ask unknown, search unknown, ledger no-match, fresh none — all labelled unknown, never guessed/zero.
- Accessibility: focus-visible outline, aria labels (translated), 44px targets, reduced-motion, dark/light contrast badges (dark text on light tags), text-size toggle, keyboard 1–9 and `/`.
- Responsive QA breakpoints: phone ≤640px bottom nav 9 columns no overflow, compact hide-on-scroll top bar; tablet 641–1023px top nav; laptop ≥1024px sidebar. Screenshots: author phone screenshots 2026-12-29 reviewed (Gujarati, top bar, nav, download, badge, indicator codes) and fixed in this pass; re-check on phone/tablet/laptop before release.
- Languages: 16 packs, every visible text node translated via dictionary + phrases; proper names/numbers/codes/hashes preserved; machine/unchecked labelled; Gujarati/Hindi author verification pending.
- Ask NLP: natural questions in 16 languages, intent/entity/sector/time parsing, follow-up context, grounded inside data only, five checks, unknown if missing.

## Release gate (all must pass)
- [ ] Tests green, verifier VERIFIED, SHA256SUMS refreshed
- [ ] Author phone check: install, Gujarati full translation, top bar hide, download to Downloads, share sheet, bottom nav labels
- [ ] Tablet + laptop visual check
- [ ] Licence segregation (bulk/SA/NC) unchanged
- [ ] No public repo/Pages/release/OSF without author exact yes
- [ ] Freeze/live exploratory only after author check
