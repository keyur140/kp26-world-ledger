# Known faults and limits

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab

What was wrong, what is still open, and where the proof is. A row stays when
the fault is repaired. Found something? Please use the
[form](https://github.com/keyur140/kp26-world-ledger/issues/new/choose).

The rows of 31 December 2026 come from a check of the whole repository that
the author asked an AI assistant (Claude) to do. Each fault was reproduced
before it was written down, and `tools/browser_check.cjs` now looks for it on
every change.

## The app

| No. | Found | State | What | Proof or way out |
|---|---|---|---|---|
| A1 | 31 Dec 2026 | Fixed | A country page that was opened by a link, or reloaded, showed "shard could not load" instead of its data, online too. Only a tap inside the app worked. | The first page was drawn before the code it needs was ready. |
| A2 | 31 Dec 2026 | Fixed | The data table of every country opened on World Bank projects. 77 countries have none, and 44 of these (among them the United States, Germany and the United Kingdom) do have indicator values, which the reader did not see. | It now opens on the first dataset that has rows and shows the number of rows of each. |
| A3 | 31 Dec 2026 | Fixed | A country opened on the first visit was not kept for offline use. | The app now hands the file to the offline worker. |
| A4 | 31 Dec 2026 | Fixed | The app deleted the offline copies of the author's other apps, because all of them live under `keyur140.github.io`. | Only this app's own copies are touched now. |
| A5 | 31 Dec 2026 | Fixed | Ask answered "unknown" for "UK", "US decisions", "South Korea" and "Ivory Coast", showed Mali for Somalia and Oman for Romania, and answered "Public debt in Italy" with a text about the project. | One name finder for Ask and Search: whole names only, everyday short names included. |
| A6 | 31 Dec 2026 | Fixed | On a phone the names in the bottom bar were cut off, the About page was wider than the screen, and the Ask form had a large empty gap. | |
| A7 | 31 Dec 2026 | Limit | 25 of the 41 languages in the list are not translated and show English. The other 15 beside English are machine translations; Gujarati and Hindi wait for the author's check. | The list now says so in two groups. |
| A8 | 31 Dec 2026 | Limit | The app was tried in Chrome only, at phone and computer size. Not in Safari or Firefox, and not on a real phone. | |

## Data

| No. | Found | State | What | Proof or way out |
|---|---|---|---|---|
| D1 | 30 Dec 2026 | Limit | Deep checked decision records exist for India and Pakistan only. | Everywhere else the app says "unknown". |
| D2 | 31 Dec 2026 | Limit | The 152 bulk files (225 MB) are not in this repository, so the steps that read them cannot be repeated from a clone. | `data/bulk_index.json` names each with source, licence and SHA-256. |
| D3 | 31 Dec 2026 | Fixed | No job ran the monthly update; it had to be started by hand. | `.github/workflows/monthly-update.yml` reads the data on days 1 to 3 and seals on day 10; it is published after the author's merge. The checked decision records are still added by hand. [docs/MONTHLY_UPDATE.md](docs/MONTHLY_UPDATE.md) |
| D4 | 31 Dec 2026 | Fixed | The country pages said 2024 for "latest" although the World Bank already had 2025, because the reader of the 12 measures stopped at 2024. | The monthly run reads up to the current year. |
| D5 | 31 Dec 2026 | Fixed | World Bank projects ended in December 2024. Of the 1,014 projects with a board date in 2025 or 2026 that belong to a country here, 677 were missing and 337 stood there without a date, 336 of them as "Pipeline". | The monthly run reads them. The sealed counts by year stay as they were and say so. |
| D6 | 31 Dec 2026 | Fixed | A new fetch of the 12 measures would have stopped: "Access to electricity" was refused because a note of the World Bank names the report "Tracking SDG7". The owner is the World Bank and the licence is CC BY 4.0. | `gate_passes` reads the owner, not the note, and the monthly run reads the licence field itself. |
| D7 | 1 Jan 2027 | Fixed | The first monthly read on GitHub stopped at the tests and wrote nothing. The read renews the offline worker and the storage pages, which the newest seal names, and it wrote no seal of its own. The read of 31 Dec 2026 had been sealed by hand, so the fault did not show. | The read now writes the seal `snapshots/YYYY-MM-fetch`; the seal of day 10 follows it. Rehearsed with the real read of January and every test of the workflow. |
| D8 | 1 Jan 2027 | Fixed | The workflow chose between read and seal by the day on which a run started. GitHub starts schedules hours late; a read of day 3 that started on day 4 would have sealed the month as a gap. | The step follows the schedule that fired. A read that starts after day 3 reads nothing and says so. |

## Project and package

| No. | Found | State | What | Proof or way out |
|---|---|---|---|---|
| P1 | 30 Dec 2026 | Fixed in 0.1.3 | The PyPI page of versions 0.1.0 to 0.1.2 has no description and no links. A published version cannot be changed. | Version 0.1.3 (31 Dec 2026) carries the description from `docs/PYPI.md` and the links. |
| P2 | 31 Dec 2026 | Limit | The installed package holds the commands, not the data. Outside a clone of this repository the data commands stop with "no KP26 World Ledger root found". | `docs/PYPI.md` says how to start. |
| P3 | 31 Dec 2026 | Fixed | The half-yearly release would have stopped on GitHub, because the storage measurement needs the package brotli and nothing installed it. | |
| P4 | 31 Dec 2026 | Fixed | `SHA256SUMS` did not fit two files, named 153 files that are not here and left out two. | `python3 tools/sums.py --check` runs on every change. |
| P7 | 31 Dec 2026 | Fixed | `tools/verify_ledger.py` failed with 152 errors in every clone, because the bulk files are not on GitHub. | It now verifies the rest and says that the bulk files were not checked. |
| P8 | 1 Jan 2027 | Fixed on main, in the package from the next release | `world-ledger snapshot` without a month checked the seal whose name sorts last (`world-2026-12-28`) and reported "SEAL BROKEN". The newest seal was sound. | It checks the seal that `snapshots/LATEST` names. With version 0.1.3 from PyPI, name the seal: `world-ledger snapshot --month <name>`. |
| P5 | 31 Dec 2026 | Fixed with the next copy | The published wiki described folders and scripts that this repository does not have, and named "AGPL v3 or later" as the licence. The licence is AGPL-3.0-only or commercial. | The wiki is now copied from `docs/wiki/`. |
| P6 | 31 Dec 2026 | Limit | The package `kp26kit` is not used by this code; sealing is a local SHA-256 list. | [docs/KP26_METHOD_CREDIT.md](docs/KP26_METHOD_CREDIT.md) |
