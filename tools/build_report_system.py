# KP26 World Ledger: report system + sector completeness matrix.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
"""Generate report/ (index + continent + 249 country pages, decision
effect-chain template, 2016 example) and docs/SECTOR_COMPLETENESS.md
from country_index + bulk_index + records + forecast_report.
Unknowns stay visible; nothing is invented.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from world_ledger import aliases as aliases_mod  # noqa: E402
from world_ledger import calibration, contradictions, provenance  # noqa: E402

SECTORS = ["economy", "trade", "energy", "health", "education",
           "military", "conflict", "migration", "climate", "food",
           "water", "technology", "law", "treaties", "elections",
           "budgets", "infrastructure", "demographics", "culture",
           "religion", "sport", "disasters", "space", "cyber"]
# Sectors with no licence-clear bulk values in wave 1: exact gap text.
SECTOR_GAPS = {
    "military": "SIPRI refused (>10% cap, commercial licence); UCDP "
                "conflict deaths are not military expenditure/capability.",
    "treaties": "UN Treaty Collection link-only (no bulk licence); "
                "UNGA/UNSC votes are NC quarantine, not treaty actions.",
    "religion": "CIA Factbook CC0 estimates only; Pew/ARDA refused "
                "(no open licence) - see docs/REFUSALS.md.",
    "sport": "Olympic medal table only (CC BY); no athlete microdata, "
             "zero-medal participants absent.",
    "space": "GCAT CC-BY aggregates only; UNOOSA index refused "
             "(non-commercial, no redistribution).",
    "cyber": "CISA KEV CC0 in clear bulk; EuRepoC CC BY-NC in NC "
             "quarantine only, never commercial.",
    "disasters": "ReliefWeb via HDX CC BY register only; EM-DAT refused "
                 "(registration, NC, no redistribution).",
    "culture": "Only GDELT norm counts + V-Dem (SA) proxies; no direct "
               "licence-clear culture series ingested.",
    "budgets": "WB government-finance series inside WDI bulk + OECD/"
               "Eurostat catalogues only; no budget values beyond WDI.",
    "food": "FAO 67/69 domains streamed (10 core retained, GT/EM "
            "refused NC-SA third-party); WFP aggregate complete "
            "1990-2026 for monitored countries only - see per-source "
            "gaps in bulk_index.",
    "water": "WHO WASH indicators + UN SDG series only; no dedicated "
             "water bulk source ingested.",
    "technology": "UNESCO UIS (SA) science + UN SDG series only; ITU "
                  "series refused via WDI third-party gate.",
}

TEMPLATE = """# Decision effect-chain template

Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent).
Every decision record must fill every field or write **unknown**.

- **Who** decided (actor, office): unknown until sourced
- **When** (date, timezone if known): unknown until sourced
- **Stated why** (their words, cited): unknown until sourced
- **Evidence for** (cited, labelled fact/report/official claim):
- **Evidence against** (cited, same labels):
- **Effects** (observed, each cited; separate from predicted):
- **Correlation vs causation**: correlation is never causation;
  a causal claim needs a stated mechanism + falsifier.
- **Unknowns**: everything not above, listed, never filled by guess.
- **Promise vs evidence**: what was promised, what evidence shows,
  status kept / broken / disputed / unknown.
- **Early warning**: signal, threshold, date first crossed, or
  "no early-warning signal defined yet".
- **Disagreement**: who disagrees, their cited position, unresolved.
- **What-if** (labelled scenario, never a forecast): assumptions in,
  range out, uncertainty interval, baseline compared.
"""


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def load(name):
    return json.loads((ROOT / "data" / name).read_text())


def sector_rows(index):
    rows = []
    for sector in SECTORS:
        files = [e for e in index["entries"] if sector in e["sectors"]
                 and "manifest" not in e["path"]]
        sources = sorted({e["source"] for e in files})
        licences = sorted({e["licence"].split("(")[0].strip()
                           for e in files})
        coverage = "; ".join(sorted({f"{e['source']}: {e['coverage']}"
                                     for e in files})) or "none ingested"
        denom = "; ".join(sorted({f"{e['source']}: {e['denominator']}"
                                  for e in files})) or "unknown"
        per_source_gap = "; ".join(
            sorted({f"{e['source']}: {e['gap']}" for e in files}))
        if not files:
            gap = SECTOR_GAPS.get(sector, "unknown - no source ingested")
        elif sector in ("military", "treaties", "culture", "budgets",
                        "water", "technology", "food", "religion",
                        "sport", "space", "cyber", "disasters"):
            gap = SECTOR_GAPS.get(sector, "") + " " + per_source_gap
        else:
            gap = per_source_gap
        rows.append({"sector": sector, "sources": sources,
                     "licences": licences, "coverage": coverage,
                     "denominator": denom, "gap": gap,
                     "files": len(files),
                     "bytes": sum(e["bytes"] for e in files)})
    return rows


def sector_matrix_md(index):
    rows = sector_rows(index)
    lines = [
        "# Sector completeness matrix - waves 1+2 (2026-12-29)", "",
        "Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab "
        "(independent; not an official Brunel project).",
        "OSF preregistration: 10.17605/OSF.IO/EJZV4. Coverage is exact per staging "
        "manifest; a sector with no licence-clear source says so. "
        "Years are to 2026 only where the source actually reaches 2026.",
        "", "| Sector | Source(s) | Licence | Coverage (exact, years) "
        "| Denominator | Gap | Files | Bytes |",
        "|---|---|---|---|---|---|---:|---:|"]
    for r in rows:
        cell = lambda s: str(s).replace("|", "/").replace("\n", " ")
        lines.append(
            f"| {r['sector']} | {cell(', '.join(r['sources']) or 'NONE')} "
            f"| {cell('; '.join(r['licences']) or 'n/a')} "
            f"| {cell(r['coverage'])} | {cell(r['denominator'])} "
            f"| {cell(r['gap'])} | {r['files']} | {r['bytes']:,} |")
    lines += ["", "Refused/link-only sources (IMF, ACLED, SIPRI, Treaty, "
              "ICJ, ICC, WTO, IDEA and more): `docs/REFUSALS.md`. "
              "NC quarantine and SA layers are counted above only "
              "where they cover a sector and are labelled by licence; "
              "they are not commercial-redistributable (NC) or must "
              "stay ShareAlike (SA)."]
    return "\n".join(lines) + "\n", rows


def country_page(c, fr, records, index):
    known = {k: v for k, v in (c.get("latest_values") or {}).items() if v}
    mine = [r for r in records if c["code_alpha2"] in r.get("countries", [])]
    promises = fr.get("promises", []) if fr else []
    lines = [f"# {c['name']} ({c['code_alpha2']})"
             + (" - special focus" if c.get("special_focus") else ""), "",
             "Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab. "
             "OSF preregistration: 10.17605/OSF.IO/EJZV4. "
             "Unknown means unknown, never zero.", "",
             f"- Continent: {c['continent_primary']}; coverage tier "
             f"{c['coverage_tier']}; ISO3 {c.get('snapshot_iso3') or 'unknown'}",
             f"- Latest snapshot values: {len(known)}/12 series present"
             + (": " + "; ".join(f"{k} {v['year']}={v['value']}"
                                 for k, v in sorted(known.items()))
                if known else " - unknown"),
             "", "## Decisions", ""]
    if mine:
        lines += [f"- {r['title']} ({r['date_label']}, {r['claim_type']}): "
                  f"{r['summary']} Unknowns: "
                  f"{'; '.join(r.get('unknowns', [])) or 'none recorded'}"
                  for r in mine]
    else:
        lines.append("- No checked decision record yet for this country "
                     "(deep coverage: India + Pakistan only). Decisions "
                     "here are **unknown**, never guessed. Use "
                     "`../decision_template.md` when a source is checked.")
    lines += ["", "## Data (bulk waves 1+2)", "",
              f"- Bulk index: {index['total_files']} files, "
              f"{index['total_bytes']:,} bytes, sources: "
              f"{', '.join(index['sources'])}. Per-country extraction "
              "from bulk files is via `tools/build_offline_packs.py` "
              "and the query API spec; values are not copied here "
              "without a join check.",
              "", "## Promise vs evidence (labelled)", "",
              f"- Promises recorded for this country: {len(promises)}"
              + (": " + "; ".join(str(p) for p in promises) if promises
                 else " - unknown, none checked yet."),
              "", "## Early warning (labelled)", "",
              "- No early-warning signal defined for this country yet; "
              "absence of a signal is not evidence of safety.",
              "", "## Disagreement (labelled)", "",
              "- No disagreement record checked yet for this country.",
              "", "## What-if (labelled scenario, not a forecast)", "",
              "- No what-if scenario run. Forecast: not issued "
              "(sealed 0, probabilities 0, readiness gate not passed).",
              "", "## Unknowns", "",
              "- Decisions, promises, disagreements and most sector "
              "values for this country until checked sources are "
              "joined; see `docs/SECTOR_COMPLETENESS.md` for exact "
              "sector gaps and `docs/REFUSALS.md` for link-only sources."]
    return "\n".join(lines) + "\n"


def main():
    index, ci, rec, fr = (load("bulk_index.json"), load("country_index.json"),
                          load("records.json"), load("forecast_report.json"))
    aliases_mod.write_aliases(ROOT)
    matrix, rows = sector_matrix_md(index)
    (ROOT / "docs/SECTOR_COMPLETENESS.md").write_text(matrix)
    report = ROOT / "report"
    (report / "countries").mkdir(parents=True, exist_ok=True)
    (report / "continents").mkdir(exist_ok=True)
    fr_by = {c["code_alpha2"]: c for c in fr["countries"]}
    graph = provenance.build_graph(index)
    contra = contradictions.detect(index, rec)
    calib = calibration.calibration_report()
    for c in ci["countries"]:
        (report / "countries" / f"{slug(c['name'])}.md").write_text(
            country_page(c, fr_by.get(c["code_alpha2"]), rec["records"], index))
    for continent, count in ci["continents"].items():
        names = ci["grouped_names"].get(continent, [])
        (report / "continents" / f"{slug(continent)}.md").write_text(
            f"# {continent} ({count} frame entries)\n\n"
            "Author: KEYUR SHAILESHKUMAR PATEL. OSF preregistration: 10.17605/OSF.IO/EJZV4.\n\n"
            + "\n".join(f"- [{n}](../countries/{slug(n)}.md)" for n in names)
            + "\n")
    (report / "decision_template.md").write_text(TEMPLATE)
    rec2016 = [r for r in rec["records"] if "2016" in str(r.get("date_label", ""))]
    if rec2016:
        body = "\n".join(f"- {r['title']}: {r['summary']}" for r in rec2016)
        title = "# 2016 example (from records)"
    else:
        body = ("No 2016 record exists in `data/records.json` today, so "
                "this is a **labelled template only** - no 2016 event is "
                "claimed. Fill it only from a checked source:\n\n" + TEMPLATE)
        title = "# 2016 example - LABELLED TEMPLATE (no 2016 record yet)"
    (report / "example_2016.md").write_text(title + "\n\n" + body + "\n")
    promises = rec.get("promise_tracker", [])
    lines = [
        "# KP26 World Ledger report system - waves 1+2", "",
        "Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab "
        "(independent). Public. OSF preregistration: 10.17605/OSF.IO/EJZV4.",
        "", f"- Countries: {len(ci['countries'])} pages in `countries/`; "
        f"continents: {len(ci['continents'])} pages in `continents/`.",
        f"- Bulk: {index['total_files']} files, {index['total_bytes']:,} "
        f"bytes; buckets {index['totals_by_bucket']}.",
        f"- Provenance graph: {graph['counts']['nodes']} nodes, "
        f"{graph['counts']['edges']} edges (file -> source -> licence).",
        f"- Contradictions detected: {len(contra)}"
        + (": " + "; ".join(x["detail"] for x in contra) if contra else "."),
        f"- Calibration: Run A drift {calib['run_a']['drift_wins']}/"
        f"{calib['run_a']['n']} vs no-change "
        f"{calib['run_a']['no_change_wins']}/{calib['run_a']['n']} "
        f"(Wilson95 {calib['run_a']['drift_win_rate_wilson95']}); "
        "sealed forecasts 0, probabilities 0.",
        "", "## Promise vs evidence (labelled)", ""]
    lines += [f"- {p['promise']} (made {p['made']}, status "
              f"{p['status']}): {p['evidence']}" for p in promises] or \
             ["- None recorded."]
    lines += ["", "## Early warning (labelled)", "",
              "- No early-warning signal is defined or validated yet; "
              "UCDP preliminary 2026 candidates and GDELT norm counts "
              "are inputs, not warnings.",
              "", "## Disagreement (labelled)", "",
              "- Disputed promises above are kept visible, unresolved; "
              "contradiction detector output is in the index summary.",
              "", "## What-if (labelled scenarios, not forecasts)", "",
              "- No what-if scenario has been run; any future scenario "
              "must state assumptions, baseline and uncertainty interval.",
              "", "## Sector completeness", "",
              "See `../docs/SECTOR_COMPLETENESS.md` (24 sectors, exact "
              "source/licence/coverage/denominator/gap). Sectors with "
              "no licence-clear bulk source: "
              + ", ".join(r["sector"] for r in rows if not r["sources"])
              + ".",
              "", "## Pages", "",
              "- `decision_template.md` - effect-chain template",
              "- `example_2016.md` - 2016 example or labelled template",
              "- `continents/` and `countries/` - 7 + 249 pages"]
    (report / "index.md").write_text("\n".join(lines) + "\n")
    print(f"report countries={len(ci['countries'])} continents="
          f"{len(ci['continents'])} sectors={len(rows)} "
          f"contradictions={len(contra)} graph={graph['counts']}")


if __name__ == "__main__":
    main()
