# KP26 World Ledger: generate the sources and licences document.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Generate docs/SOURCES_AND_LICENCES.md from the source registry.

The registry in data/source_registry.json is the single source of truth
for the 108 source families, their licence status and terms, cadence
and ingestion gate. Refused third-party World Bank series are read from
data/world_snapshot.json (metadata only; their values were not
fetched). This tool refuses to write if any count does not reconcile,
so the generated document can never quietly drift from the registry.

Usage: python3 tools/build_sources_doc.py [--check]
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "data" / "source_registry.json"
SNAPSHOT = ROOT / "data" / "world_snapshot.json"
OUT = ROOT / "docs" / "SOURCES_AND_LICENCES.md"

CATEGORY_LABELS = {
    "un_global": "UN / global bodies",
    "law_treaties": "Law and treaties",
    "migration": "Migration",
    "health_food": "Health and food",
    "energy_climate": "Energy and climate",
    "economy_trade": "Economy and trade",
    "tech_space": "Technology, AI and space",
    "humanitarian": "Humanitarian",
    "groupings": "Global groupings",
    "research": "Research and reference",
    "regional": "Regional bodies",
    "conflict": "Conflict and security",
    "elections": "Elections",
    "portals": "Data portals",
    "national_pattern": "National pattern (per country)",
}

REQUIRED_FIELDS = ("id", "name", "category", "scope", "access_type",
                   "licence", "licence_status", "cadence",
                   "ingestion_gate")


def cell(value) -> str:
    """One Markdown table cell: no pipes, no line breaks, no gaps."""
    text = " ".join(str(value).split()).replace("|", "\\|")
    return text if text else "unknown"


def reconcile(registry: dict) -> list:
    """Return every way the registry fails to reconcile with itself."""
    errors = []
    entries = registry.get("entries", [])
    if registry.get("seed_count") != len(entries):
        errors.append("seed_count does not match entry count")
    ids = [e.get("id") for e in entries]
    if len(set(ids)) != len(ids):
        errors.append("duplicate entry ids")
    for entry in entries:
        missing = [f for f in REQUIRED_FIELDS if not entry.get(f)]
        if missing:
            errors.append(f"{entry.get('id')}: missing {missing}")
        status, gate = entry.get("licence_status"), entry.get(
            "ingestion_gate")
        if status == "verified" and gate != "licence_verified":
            errors.append(f"{entry.get('id')}: verified but gate {gate}")
        if status == "to_verify" and gate != (
                "licence_to_verify_before_ingestion"):
            errors.append(f"{entry.get('id')}: to_verify but gate {gate}")
        if status not in ("verified", "to_verify"):
            errors.append(f"{entry.get('id')}: bad licence_status")
    status_counts = Counter(e["licence_status"] for e in entries)
    if dict(status_counts) != registry.get("counts_by_licence_status"):
        errors.append("licence-status counts do not reconcile")
    category_counts = Counter(e["category"] for e in entries)
    if dict(category_counts) != registry.get("counts_by_category"):
        errors.append("category counts do not reconcile")
    model = registry.get("counting_model", {})
    if model.get("frame_entries", 0) * model.get(
            "per_country_core_types", 0) != model.get(
            "core_endpoints_estimate"):
        errors.append("core endpoint maths does not reconcile")
    scenario = model.get("scenario_assumptions", {})
    scenario_total = (model.get("core_endpoints_estimate", 0)
                      + scenario.get("extra_agencies_endpoints", 0)
                      + scenario.get("city_feeds", 0)
                      + scenario.get("university_feeds", 0)
                      + scenario.get("subnational_feeds", 0))
    if scenario_total != model.get("scenario_total_endpoints_estimate"):
        errors.append("scenario endpoint maths does not reconcile")
    if scenario.get("extra_agencies_per_country", 0) * model.get(
            "frame_entries", 0) != scenario.get(
            "extra_agencies_endpoints"):
        errors.append("agency endpoint maths does not reconcile")
    return errors


def build(registry: dict, refused: list) -> str:
    entries = registry["entries"]
    verified = registry["counts_by_licence_status"]["verified"]
    to_verify = registry["counts_by_licence_status"]["to_verify"]
    model = registry["counting_model"]
    scenario = model["scenario_assumptions"]
    checked = registry["checked_date"]
    lines = [
        "# Sources and licences — every source family, every gate",
        "",
        "KP26 World Ledger — Global Uncertainty, Decisions and Forecasts.",
        "",
        "Author: KEYUR SHAILESHKUMAR PATEL · ORCID "
        "https://orcid.org/0009-0008-5261-043X",
        "Affiliations: (1) MSc Artificial Intelligence student, "
        "Department of Computer",
        "Science, Brunel University London, UK; (2) Independent "
        "researcher.",
        "Conducted independently; not an official Brunel University "
        "London project.",
        "",
        f"Checked: {checked}. Private, unreleased. Generated from "
        "`data/source_registry.json`",
        "by `python3 tools/build_sources_doc.py` — do not edit by hand; "
        "edit the",
        "registry and regenerate. Refused-series metadata comes from "
        "`data/world_snapshot.json`.",
        "",
        "## The rule in one line",
        "",
        "No source is ingested until its licence is verified and "
        "archived with a",
        "checked date. `to_verify` sources are link-and-summarise only. "
        "Third-party",
        "data always keep their own terms; the project licences below "
        "never",
        "re-license somebody else's data.",
        "",
        "## Counts (reconciled from the registry)",
        "",
        "| Measure | Count |",
        "|---|---:|",
        f"| Source families (seed registry) | {len(entries)} |",
        f"| Licence-verified (`verified`) | {verified} |",
        f"| To verify (`to_verify`, link-and-summarise only) | "
        f"{to_verify} |",
        f"| Categories | {len(registry['counts_by_category'])} |",
        "",
        "Unit honesty: " + registry["unit"] + ". A source family is "
        "not an",
        "endpoint, and an endpoint is not a distinct global database. "
        "The three",
        "units are never inflated into one another.",
        "",
        "## Counts by category",
        "",
        "| Category | Source families | Licence-verified | To verify |",
        "|---|---:|---:|---:|",
    ]
    for category in sorted(registry["counts_by_category"],
                           key=lambda c: (-registry[
                               "counts_by_category"][c], c)):
        members = [e for e in entries if e["category"] == category]
        label = CATEGORY_LABELS.get(category, category)
        lines.append(
            f"| {cell(label)} (`{category}`) | {len(members)} | "
            f"{sum(e['licence_status'] == 'verified' for e in members)}"
            f" | {sum(e['licence_status'] == 'to_verify' for e in members)}"
            " |")
    lines += [
        f"| **Total** | **{len(entries)}** | **{verified}** | "
        f"**{to_verify}** |",
        "",
        "## Counting model (families are not endpoints)",
        "",
        f"- Core pattern estimate: {model['frame_entries']} frame "
        f"entries x "
        f"{model['per_country_core_types']} core official source types "
        f"= **{model['core_endpoints_estimate']:,} endpoints** "
        "(pattern estimate;",
        "  not every entry has every institution). The 16 core types "
        "are the",
        "  `national_pattern` rows in the table below.",
        f"- Wider scenario estimate: "
        f"{model['core_endpoints_estimate']:,} core + "
        f"{scenario['extra_agencies_endpoints']:,} agencies "
        f"({model['frame_entries']} x "
        f"{scenario['extra_agencies_per_country']}) + "
        f"{scenario['city_feeds']:,} cities + "
        f"{scenario['university_feeds']:,} universities + "
        f"{scenario['subnational_feeds']:,} subnational = "
        f"**{model['scenario_total_endpoints_estimate']:,} endpoints** "
        "(scenario estimate,",
        "  assumptions labelled; not a crawled census).",
        f"- {cell(model['hundred_k_maths'])}.",
        f"- {cell(model['honesty'])}",
        "",
        "## Project licences (dual licence, same as AI AUDIT ACT KP26)",
        "",
        "| Part | Licence | File |",
        "|---|---|---|",
        "| Code | GNU AGPL-3.0-only **or** a separate commercial "
        "licence from KP26 Research Lab | `../LICENSE`, "
        "`../COMMERCIAL.md` |",
        "| Documents | Creative Commons Attribution 4.0 International "
        "(CC BY 4.0) | `../LICENSE-DOCS.md` |",
        "| Third-party source data | Each source keeps its own "
        "licence/terms (table below) | `../NOTICE.md`, "
        "`../data/source_registry.json` |",
        "",
        "Every code file carries `SPDX-License-Identifier: "
        "AGPL-3.0-only`.",
        "Copyright (C) 2026 KEYUR SHAILESHKUMAR PATEL, KP26 Research "
        "Lab.",
        "No release or public distribution exists yet.",
        "",
        "## Licence gate and attribution rules",
        "",
        "- `verified` means terms evidence was checked "
        "(`DATA_CATALOGUE.md` audit",
        f"  or official-terms search evidence, {checked}). The terms "
        "text in the",
        "  table is the registry's recorded summary; re-read the "
        "source's own",
        "  terms at ingestion time and archive a snapshot with the "
        "checked date.",
        "- `to_verify` means link-and-summarise only: no values, text "
        "or files",
        "  are copied in until the terms are read, archived and the "
        "gate flips",
        "  to `licence_verified` in the registry.",
        "- Per-dataset and per-series gates stay per-dataset and "
        "per-series: a",
        "  verified portal (HDX, data.europa.eu, World Bank, Our World "
        "in Data,",
        "  Dataverse, IATI, national portals) never clears the "
        "third-party",
        "  datasets inside it. Each one is checked on its own terms.",
        "- Attribution travels with the data: source name, licence, "
        "link and",
        "  checked/retrieved date are recorded per source and shown "
        "where the",
        "  data is used. CC BY material is credited with a licence "
        "link and a",
        "  note of any changes. World Bank snapshot attribution: "
        "\"World Bank,",
        "  World Development Indicators, CC BY 4.0\" with the "
        "per-series primary",
        "  source recorded verbatim in `data/world_snapshot.json`.",
        "- Share-alike stays separate: CC BY-SA / ODbL sources (for "
        "example",
        "  UNESCO UIS, V-Dem, OpenStreetMap) are never merged into a "
        "CC BY",
        "  composite in a way that would break their terms.",
        "- Non-commercial stays non-commercial: CC BY-NC / CC BY-NC-SA "
        "and",
        "  EULA-restricted sources (for example IPU Parline, "
        "OpenSanctions,",
        "  ACLED, SIPRI) are used only inside their terms, cited/"
        "linked, or",
        "  excluded. Restricted raw data is never redistributed (for "
        "example",
        "  UN Comtrade raw, FAO price raw file).",
        "- Government statements are linked and summarised only, each "
        "government's",
        "  side kept separate; restricted text is never republished "
        "wholesale.",
        "- Fetch politely and lawfully: official APIs, bulk downloads "
        "and RSS",
        "  first; scraping only where robots and terms allow, "
        "rate-limited,",
        "  identified agent; no paywall or access-control "
        "circumvention; no",
        "  personal data; security sources at public policy level "
        "only.",
        "- Project documents reused under CC BY 4.0 must credit "
        "\"KP26 World",
        "  Ledger, KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab\", "
        "link the",
        "  licence and indicate changes (see `../LICENSE-DOCS.md`).",
        "",
        "## Refused third-party series (checked by metadata, never "
        "ingested)",
        "",
        "The World Bank WDI CC BY 4.0 default covers World Bank data; "
        "it does not",
        "cover third-party series whose own terms are not verified in "
        "the registry.",
        "These were checked by metadata only and their values were not "
        "fetched, so",
        "health, education, technology, environment, military and "
        "population are",
        "honestly absent from the whole-world snapshot "
        "(`WORLD_SNAPSHOT.md`).",
        "",
        "| Series | Category | Primary source (recorded) | Gate |",
        "|---|---|---|---|",
    ]
    for item in refused:
        lines.append(
            f"| {cell(item['code'])} — {cell(item['name'])} | "
            f"{cell(item['category'])} | "
            f"{cell(item['primary_source'])} | refused: own terms not "
            "verified; values not fetched |")
    lines += [
        "",
        "## All 108 source families",
        "",
        "Every registry entry, in registry order. `Terms` is the "
        "registry's",
        "recorded licence summary, not a substitute for the source's "
        "own terms.",
        "`Gate` is the ingestion gate enforced before any fetch.",
        "",
        "| # | Source family (id) | Category | Scope | Access | "
        "Licence status | Terms (recorded) | Cadence | Gate |",
        "|---:|---|---|---|---|---|---|---|---|",
    ]
    for index, entry in enumerate(entries, start=1):
        label = CATEGORY_LABELS.get(entry["category"],
                                    entry["category"])
        lines.append(
            f"| {index} | {cell(entry['name'])} "
            f"(`{cell(entry['id'])}`) | {cell(label)} | "
            f"{cell(entry['scope'])} | {cell(entry['access_type'])} | "
            f"{cell(entry['licence_status'])} | "
            f"{cell(entry['licence'])} | {cell(entry['cadence'])} | "
            f"`{cell(entry['ingestion_gate'])}` |")
    lines += [
        "",
        "## Monthly pipeline (where the gate sits)",
        "",
    ]
    lines += [f"- {cell(step)}" for step in registry["pipeline"]]
    lines += ["", "Scraping rules:", ""]
    lines += [f"- {cell(rule)}" for rule in registry["scraping_rules"]]
    lines += [
        "",
        "## Not yet done, said plainly",
        "",
        f"- {to_verify} of {len(entries)} families still need their "
        "terms read and",
        "  archived before ingestion; until then they are "
        "link-and-summarise only.",
        "- Endpoint counts are pattern/scenario estimates, not a "
        "crawled census.",
        "- No scraping run has happened yet; the first licence-gated "
        "ingestion",
        "  was the World Bank batch and whole-world snapshot.",
        "",
        "See also: `SOURCE_REGISTRY.md` (seed registry summary), "
        "`DATA_CATALOGUE.md`",
        "(reuse audit), `WORLD_SNAPSHOT.md` (snapshot and refused "
        "series),",
        "`../NOTICE.md`, `../LICENSE`, `../COMMERCIAL.md`, "
        "`../LICENSE-DOCS.md`.",
        "",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="fail if the document is stale; write "
                             "nothing")
    args = parser.parse_args(argv)
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    errors = reconcile(registry)
    if errors:
        print("REFUSED TO GENERATE:")
        for error in errors:
            print(" -", error)
        return 1
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    refused = snapshot.get("refused_third_party_examples", [])
    if not refused:
        print("REFUSED TO GENERATE: no refused-series metadata in "
              "data/world_snapshot.json")
        return 1
    text = build(registry, refused)
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != text:
            print("STALE: docs/SOURCES_AND_LICENCES.md does not match "
                  "the registry; run python3 tools/build_sources_doc.py")
            return 1
        print("sources doc current: "
              f"{len(registry['entries'])} families, "
              f"{registry['counts_by_licence_status']['verified']} "
              "verified, "
              f"{registry['counts_by_licence_status']['to_verify']} "
              "to-verify")
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} bytes={len(text.encode())} "
          f"families={len(registry['entries'])} refused={len(refused)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
