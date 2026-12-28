# KP26 World Ledger: markdown profile for any of the 249 entries.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Generate a checkable markdown profile for any country by name/code.

Usage: python3 tools/country_profile.py India [--out FILE]
       python3 tools/country_profile.py --check-all
Only values already in data/country_index.json and the sealed
data/world_snapshot.json are shown. Missing stays unknown.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from world_ledger.countries import find  # noqa: E402


def load(name):
    return json.loads((ROOT / "data" / name).read_text("utf-8"))


def fmt(v):
    return f"{v:,.4g}" if isinstance(v, (int, float)) else str(v)


def profile(entry, index, snap, records):
    lines = [f"# {entry['name']} — KP26 World Ledger profile", "",
             "Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab "
             "(independent). Generated from sealed snapshot data; "
             "missing means unknown, never zero or imputed.", "",
             "| Field | Value |", "|---|---|",
             f"| Name | {entry['name']} |",
             f"| Code (alpha-2) | {entry['code_alpha2']} |",
             f"| Continent (primary) | {entry['continent_primary']} |",
             f"| Coverage tier | {entry['coverage_tier']} |",
             f"| Snapshot entity | {entry['snapshot_name'] or 'unknown'}"
             f" ({entry['snapshot_iso3'] or 'no join'}) |",
             f"| Latest status | {entry['latest_status']} |",
             f"| Checked | {entry['checked_date']} |"]
    if entry.get("special_focus"):
        lines += [f"| Special focus | Yes — "
                  f"{entry['special_focus_reason']} |",
                  "| Author-checked languages | "
                  + ", ".join(entry["author_checked_languages"]) + " |"]
    lines += ["", "## Latest snapshot values (World Bank WDI, CC BY 4.0)",
              "", "| Series | Sector | Latest year | Value |",
              "|---|---|---|---|"]
    for code, meta in index["series"].items():
        latest = entry["latest_values"].get(code)
        if latest:
            lines.append(f"| {meta['name']} (`{code}`) | "
                         f"{meta['sector']} | {latest['year']} | "
                         f"{fmt(latest['value'])} |")
        else:
            lines.append(f"| {meta['name']} (`{code}`) | "
                         f"{meta['sector']} | unknown | unknown |")
    iso3 = entry["snapshot_iso3"]
    lines += ["", "## History in sealed snapshot (1960–2024)", "",
              "| Series | Years present | First | Last | Min | Max |",
              "|---|---|---|---|---|---|"]
    for code, meta in index["series"].items():
        years = (snap["values"].get(code, {}).get(iso3, {})
                 if iso3 else {})
        if years:
            ys = sorted(years, key=int)
            vals = [years[y] for y in ys]
            lines.append(f"| {meta['name']} | {len(ys)}/65 | "
                         f"{ys[0]}: {fmt(years[ys[0]])} | "
                         f"{ys[-1]}: {fmt(years[ys[-1]])} | "
                         f"{fmt(min(vals))} | {fmt(max(vals))} |")
        else:
            lines.append(f"| {meta['name']} | 0/65 | unknown | "
                         "unknown | unknown | unknown |")
    deep = [r for r in records.get("records", [])
            if entry["name"] in str(r.get("countries", []))]
    lines += ["", "## Deep ledger records", "",
              f"{len(deep)} deep record(s) name this entry in the "
              "checked ledger. Tier 1 entries are named/indexed with "
              "snapshot joins; deep decision coverage is not claimed "
              "beyond the checked record.", "",
              "## Unknowns", ""]
    unknowns = entry.get("unknowns") or []
    lines += [f"- {u}" for u in unknowns] or \
        ["- None recorded in the frame; snapshot gaps above are "
         "unknown, not zero."]
    lines += ["", "Licence: documents CC BY 4.0; code AGPL-3.0-only "
              "or commercial; World Bank data CC BY 4.0 with "
              "attribution. Frame inclusion is not a sovereignty "
              "judgement.", ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("name", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--check-all", action="store_true")
    args = ap.parse_args(argv)
    index, snap, records = (load("country_index.json"),
                            load("world_snapshot.json"),
                            load("records.json"))
    if args.check_all:
        for e in index["countries"]:
            text = profile(e, index, snap, records)
            assert e["name"] in text and "unknown" in text.lower()
        print(f"profiles OK {len(index['countries'])}")
        return 0
    if not args.name:
        ap.error("give a country name/code or --check-all")
    hits = find(index, args.name)
    if len(hits) != 1:
        print(f"ambiguous/not found: {[h['name'] for h in hits]}")
        return 1
    text = profile(hits[0], index, snap, records)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"wrote {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
