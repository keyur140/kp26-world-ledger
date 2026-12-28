# KP26 World Ledger: every-country-by-name index, India special focus.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Every country by name: 249 frame entries grouped by continent.

India carries ``special_focus`` (Keyur's decision, 2026-12-28): Tier 3
deep record and author-checked Gujarati/Hindi/English. Special focus
adds depth; it never demotes or hides any other entry. Per-country
latest snapshot values join by ISO alpha-2 -> World Bank entity where
available; where no entity/value exists the entry says unknown.
"""
import json
from pathlib import Path

CONTINENTS = ["Africa", "Asia", "Europe", "North America",
              "South America", "Oceania", "Antarctica"]
SPECIAL_FOCUS = {
    "IN": {
        "special_focus": True,
        "special_focus_reason": (
            "Author's special focus (Keyur's decision, 2026-12-28): "
            "Tier 3 deep record; author native-speaker check covers "
            "Gujarati, Hindi and English only. Special focus adds "
            "depth; every other country stays listed by name."),
        "author_checked_languages": ["Gujarati", "Hindi", "English"],
    }
}


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build_country_index(root) -> dict:
    root = Path(root)
    frame = load_json(root / "data" / "countries.json")["countries"]
    snap = load_json(root / "data" / "world_snapshot.json")
    entities = {e["iso2"]: e for e in snap["entities"]
                if not e["aggregate"] and e.get("iso2")}
    series_meta = snap["series"]
    entries, joined, with_values = [], 0, 0
    for c in sorted(frame, key=lambda x: (CONTINENTS.index(
            x["continent_primary"]), x["name"].casefold())):
        ent = entities.get(c["code_alpha2"])
        latest = {}
        if ent:
            joined += 1
            for code in series_meta:
                years = snap["values"].get(code, {}).get(ent["iso3"], {})
                if years:
                    year = max(years, key=lambda y: int(y))
                    latest[code] = {"year": int(year),
                                    "value": years[year]}
                else:
                    latest[code] = None
            if any(v is not None for v in latest.values()):
                with_values += 1
        entry = {
            "name": c["name"], "code_alpha2": c["code_alpha2"],
            "continent_primary": c["continent_primary"],
            "coverage_tier": c["coverage_tier"],
            "claim_type": c["claim_type"], "source_id": c["source_id"],
            "checked_date": c["checked_date"],
            "special_focus": False,
            "snapshot_iso3": ent["iso3"] if ent else None,
            "snapshot_name": ent["name"] if ent else None,
            "latest_values": latest,
            "latest_status": (
                "joined_snapshot_values" if ent and latest and
                any(v is not None for v in latest.values())
                else "unknown_no_snapshot_value"),
            "unknowns": c.get("unknowns", []),
        }
        entry.update(SPECIAL_FOCUS.get(c["code_alpha2"], {}))
        entries.append(entry)
    grouped = {cont: [e["name"] for e in entries
                      if e["continent_primary"] == cont]
               for cont in CONTINENTS}
    return {
        "author": "KEYUR SHAILESHKUMAR PATEL",
        "label": "Every country by name index (exploratory frame + "
                 "sealed whole-world snapshot join)",
        "checked_date": "2026-12-28",
        "frame_entries": len(entries),
        "continents": {k: len(v) for k, v in grouped.items()},
        "grouped_names": grouped,
        "special_focus_names": [e["name"] for e in entries
                                if e["special_focus"]],
        "snapshot_joined_entries": joined,
        "entries_with_latest_values": with_values,
        "entries_unknown_latest": len(entries) - with_values,
        "series": {code: {"name": m["name"], "sector": m["sector"]}
                   for code, m in series_meta.items()},
        "honesty": "Frame inclusion is not a sovereignty judgement. "
                   "Latest values are the newest year present in the "
                   "sealed snapshot per series; null means unknown, "
                   "never zero and never imputed.",
        "countries": entries,
    }


def search(index: dict, text: str = "", continent: str = ""):
    q = text.strip().casefold()
    return [e for e in index["countries"]
            if (not continent or e["continent_primary"] == continent)
            and (not q or q in e["name"].casefold()
                 or q == e["code_alpha2"].casefold()
                 or q == (e["snapshot_iso3"] or "").casefold())]


def find(index: dict, name_or_code: str):
    q = name_or_code.strip().casefold()
    exact = [e for e in index["countries"]
             if q in (e["name"].casefold(), e["code_alpha2"].casefold(),
                      (e["snapshot_iso3"] or "").casefold())]
    return exact or search(index, name_or_code)


def validate_country_index(index: dict) -> list:
    errors = []
    entries = index.get("countries", [])
    names = [e.get("name") for e in entries]
    if len(entries) != 249:
        errors.append(f"country index must hold 249 entries, "
                      f"found {len(entries)}")
    if len(set(names)) != len(names):
        errors.append("country names are not unique")
    if any(not n for n in names):
        errors.append("country entry without a name")
    special = [e for e in entries if e.get("special_focus")]
    if len(special) != 1 or special[0]["name"] != "India":
        errors.append("exactly one special-focus country required: India")
    elif special[0]["coverage_tier"] != 3 or \
            special[0].get("author_checked_languages") != \
            ["Gujarati", "Hindi", "English"]:
        errors.append("India special focus must be Tier 3 with "
                      "Gujarati/Hindi/English author check")
    grouped = index.get("grouped_names", {})
    flat = [n for cont in CONTINENTS for n in grouped.get(cont, [])]
    if sorted(flat) != sorted(names):
        errors.append("grouped names do not reconcile with entries")
    for e in entries:
        if e["latest_status"] == "unknown_no_snapshot_value" and \
                any(v is not None
                    for v in e["latest_values"].values()):
            errors.append(f"{e['name']}: unknown status with values")
    return errors
