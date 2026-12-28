# Accessibility checklist — KP26 World Ledger

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).
Target: WCAG 2.2 AA for the PWA UI; plain-language simple reading
level by default. Status is honest: checked = verified in code/data,
not tested = needs Keyur's phone / screen-reader pass.

## Checked in code/data

- [x] Simple + Standard reading levels default; Deep available.
- [x] Every claim line carries label, source, date in text (not
      colour alone).
- [x] Tables in docs are real markdown tables with headers.
- [x] Offline `file://` use works; external links never cached.
- [x] Country search by name and code; counts shown (shown-of-249).

## Not tested yet (do before public launch)

- [ ] Phone rendering at small widths, both themes, contrast ratios
      measured (text/background ≥ 4.5:1).
- [ ] Screen reader pass (TalkBack/VoiceOver): headings order,
      table headers, chart text alternatives.
- [ ] Keyboard-only navigation, visible focus, no keyboard traps.
- [ ] Touch targets ≥ 44px; zoom to 200% without horizontal scroll.
- [ ] Reduced-motion preference respected; no flashing content.
- [ ] PWA install + offline reload on Keyur's phone.
- [ ] PDF reading order / tagged structure check.
- [ ] Gujarati/Hindi text rendering and font fallback on phone.

## Rules for new UI

- Colour never the only signal; every chart gets a data table or
  text summary; every number keeps source + date beside it.
- New sections ship with simple-language summary first.
