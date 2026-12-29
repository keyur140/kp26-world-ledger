# KP26 World Ledger: entity aliases / multilingual names.
# Author: KEYUR SHAILESHKUMAR PATEL. SPDX-License-Identifier: AGPL-3.0-only
"""Entity alias table from the 249-country index. Only names actually
present in repo data are recorded; other-language names are UNKNOWN
until a licence-clear source is ingested - never invented."""
import json
from pathlib import Path


def build_aliases(country_index: dict) -> dict:
    entities = []
    for c in country_index.get("countries", []):
        names = {c["name"]}
        if c.get("snapshot_name"):
            names.add(c["snapshot_name"])
        entities.append({
            "code_alpha2": c["code_alpha2"], "iso3": c.get("snapshot_iso3"),
            "continent": c["continent_primary"],
            "names_en": sorted(names),
            "names_other_languages": "unknown - no licence-clear "
                                     "multilingual source ingested yet",
            "special_focus": bool(c.get("special_focus"))})
    return {"label": "entity aliases (English names from repo data only)",
            "entities": entities, "count": len(entities)}


def resolve(aliases: dict, query: str):
    q = query.strip().lower()
    for e in aliases["entities"]:
        if q in (e["code_alpha2"].lower(), (e["iso3"] or "").lower()) or \
                q in [n.lower() for n in e["names_en"]]:
            return e
    return None  # unknown, never guessed


def write_aliases(root) -> dict:
    root = Path(root)
    ci = json.loads((root / "data/country_index.json").read_text())
    out = build_aliases(ci)
    (root / "data/entity_aliases.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    return out
