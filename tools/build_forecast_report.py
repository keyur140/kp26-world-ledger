# KP26 World Ledger: every-country forecast report generator.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Generate docs/FORECAST_REPORT.md + data/forecast_report.json.

Keyur's direction (2026-12-29): every forecast report includes each
and every country by name, each decision/stuff we have inside for it,
what will / will not happen, clear awareness for any human, and no
guessing. So all 249 frame entries appear, grouped by continent,
with tier, latest joined values or unknown, decision records inside
(India + Pakistan deep; others honestly state no checked decision
record yet, except a record that merely mentions a country, which
is labelled a mention, not deep coverage), fresh items, promises,
and forecast status at every horizon 3/6/12/24/36/48/60 months.

A horizon is "sealed" only if the readiness gate in
src/world_ledger/readiness.py passes on a real candidate. Today no
candidate passes (the India-Pakistan horizons are a format demo with
probability null), so every horizon is honestly "not_issued" with
the gate's exact reasons. The no-change baseline is stated for
every country: latest joined values held unchanged, probability
null until earned. Unknown stays unknown; nothing is imputed.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from world_ledger.forecast import ALLOWED_MONTHS, expected_role  # noqa: E402
from world_ledger.readiness import forecast_readiness  # noqa: E402

CONTINENT_ORDER = ["Africa", "Asia", "Europe", "North America",
                   "South America", "Oceania", "Antarctica"]
DEEP_CODES = {"IN", "PK"}


def load(name):
    return json.loads((ROOT / "data" / name).read_text("utf-8"))


def _record_view(r):
    return {"id": r.get("id"), "title": r.get("title"),
            "date_label": r.get("date_label") or r.get("date"),
            "claim_type": r.get("claim_type"),
            "entity_type": r.get("entity_type"),
            "countries": r.get("countries", []),
            "sectors": r.get("sectors", []),
            "checked_date": r.get("checked_date")}


def _horizons(code, demo_horizons):
    """Forecast status per horizon; sealed only if the gate passes."""
    out = []
    for months in ALLOWED_MONTHS:
        demo = next((h for h in demo_horizons
                     if h.get("months") == months), None)
        if code in DEEP_CODES and demo:
            candidate = {
                "id": f"demo-{code}-{months}m", "demo": True,
                "outcome": demo.get("outcome", ""),
                "falsifier": demo.get("falsifier", ""),
                "resolution_source": "",
                "months": months, "role": expected_role(months),
                "probability": demo.get("probability"),
                "baseline_probability": None,
                "issued_date": None, "resolution_date": None,
                "evidence_record_ids": [],
                "inputs_licence_verified": False,
                "unknowns": ["format demo only"],
                "seal_sha256": "",
            }
            gate = forecast_readiness(candidate)
            reasons = gate["errors"]
            what = ("Format demo only (not a forecast): "
                    + demo.get("outcome", ""))
            falsifier = demo.get("falsifier", "")
        else:
            gate = {"ready": False}
            reasons = [
                "no checked decision record yet for this country"
                if code not in DEEP_CODES else
                "no sealed candidate defined",
                "probability is null: no probability issued until "
                "the method earns it",
                "no baseline probability to beat yet",
                "readiness gate has not passed, so nothing is sealed",
            ]
            what = ("Nothing forecast yet. What will happen is "
                    "unknown here until checked records exist and "
                    "the readiness gate passes.")
            falsifier = ("Not applicable until a defined, sealed "
                         "forecast exists.")
        out.append({
            "months": months, "role": expected_role(months),
            "status": "sealed" if gate["ready"] else "not_issued",
            "probability": None,
            "baseline": "no-change (latest joined values held "
                        "unchanged); baseline probability null",
            "what_will_or_will_not": what,
            "falsifier": falsifier,
            "not_issued_reasons": [] if gate["ready"] else reasons,
        })
    return out


def build_report():
    idx, rec = load("country_index.json"), load("records.json")
    records = rec["records"]
    fresh = rec.get("fresh_this_month", {}).get("items", [])
    promises = rec.get("promise_tracker", [])
    demo_horizons = rec.get("forecast_format_demo", {}).get(
        "horizons", [])
    countries = []
    for e in idx["countries"]:
        code = e["code_alpha2"]
        inside = [_record_view(r) for r in records
                  if code in r.get("countries", [])]
        deep = code in DEEP_CODES
        fresh_in = [{"id": f.get("id"), "title": f.get("title"),
                     "date": f.get("date"),
                     "claim_type": f.get("claim_type"),
                     "summary": f.get("summary")}
                    for f in fresh if code in f.get("countries", [])]
        prom_in = ([{"id": p.get("id"), "promise": p.get("promise"),
                     "status": p.get("status"),
                     "evidence": p.get("evidence"),
                     "made": p.get("made")} for p in promises]
                   if deep else [])
        unknowns = list(e.get("unknowns", []))
        if not deep:
            unknowns.append(
                "No checked decision record yet (deep coverage is "
                "India + Pakistan only); decisions in this country "
                "are unknown here, never guessed")
        if e["latest_status"] != "joined_snapshot_values":
            unknowns.append(
                "No joined snapshot latest values: unknown, "
                "never zero or imputed")
        unknowns.append(
            "No sealed forecast at any horizon yet; what will / "
            "will not happen is not claimed")
        countries.append({
            "name": e["name"], "code_alpha2": code,
            "continent": e["continent_primary"],
            "coverage_tier": e["coverage_tier"],
            "special_focus": bool(e.get("special_focus")),
            "deep_decision_coverage": deep,
            "latest_status": e["latest_status"],
            "latest_values": e.get("latest_values", {}),
            "decision_records_inside": inside,
            "decision_records_note": (
                "Deep checked record (Tier 3)." if deep else
                "Mentioned in a checked record below; that is not "
                "deep coverage of this country."
                if inside else
                "No checked decision record yet."),
            "fresh_this_month": fresh_in,
            "promises": prom_in,
            "forecast_horizons": _horizons(code, demo_horizons),
            "baseline_no_change": (
                "Latest joined values held unchanged is the "
                "baseline any future sealed forecast must beat "
                "(Run A: no-change best in 54/60 cells, honest "
                "null). Baseline probability: null."),
            "unknowns": unknowns,
        })
    assert len(countries) == 249, len(countries)
    assert len({c["name"] for c in countries}) == 249
    sealed = sum(1 for c in countries for h in c["forecast_horizons"]
                 if h["status"] == "sealed")
    return {
        "author": "KEYUR SHAILESHKUMAR PATEL",
        "label": "Every-country forecast report: each and every "
                 "country, decisions inside, what will / will not, "
                 "no guessing",
        "checked_date": rec.get("checked_date"),
        "frame_entries": len(countries),
        "continents": idx["continents"],
        "entries_with_latest_values":
            idx["entries_with_latest_values"],
        "entries_unknown_latest": idx["entries_unknown_latest"],
        "deep_decision_countries": ["India", "Pakistan"],
        "records_loaded": len(records),
        "records_without_country_code": [
            _record_view(r) for r in records
            if not r.get("countries")],
        "fresh_items_loaded": len(fresh),
        "promises_loaded": len(promises),
        "horizons_months": list(ALLOWED_MONTHS),
        "sealed_forecasts": sealed,
        "probabilities_issued": 0,
        "baseline": "no-change; Run A no-change best 54/60 vs "
                    "drift 5, log-drift 1 (honest null, the bar "
                    "live forecasts must beat)",
        "simple_reading": "Every country is listed by name. For "
                          "each one we show what data we actually "
                          "have inside, what decisions we have "
                          "checked, and whether a forecast is "
                          "sealed. Today no forecast is sealed for "
                          "any country, so we say 'not issued' and "
                          "why, instead of guessing. Unknown means "
                          "unknown.",
        "countries": countries,
    }


def _fmt_latest(c, series):
    if c["latest_status"] != "joined_snapshot_values" or \
            not c["latest_values"]:
        return "unknown (no joined snapshot values)"
    parts = []
    for code in ("NY.GDP.PCAP.CD", "EG.ELC.ACCS.ZS"):
        v = c["latest_values"].get(code)
        if v:
            parts.append(f"{series[code]['name']} "
                         f"{v['value']:,.2f} ({v['year']})")
    return "; ".join(parts) + \
        f" · {len(c['latest_values'])}/12 series latest in JSON"


def build_markdown(report=None):
    report = report or build_report()
    idx = load("country_index.json")
    series = idx["series"]
    by_cont = {cont: [c for c in report["countries"]
                      if c["continent"] == cont]
               for cont in CONTINENT_ORDER}
    lines = [
        "# Forecast report — every country, no guessing",
        "",
        "Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab "
        "(independent). Generated by "
        "`tools/build_forecast_report.py` from "
        "`data/country_index.json` + `data/records.json`; machine "
        "version `data/forecast_report.json`. Recompute before "
        "quoting.",
        "",
        "## Simple reading (for any human)",
        "",
        report["simple_reading"],
        "",
        f"- Countries listed by name: **{report['frame_entries']}** "
        f"across 7 continents. With latest snapshot values: "
        f"**{report['entries_with_latest_values']}**. Unknown "
        f"latest: **{report['entries_unknown_latest']}** (shown "
        "as unknown, never zero).",
        "- Deep checked decisions inside: **India + Pakistan only** "
        f"({report['records_loaded']} records loaded, "
        f"{report['fresh_items_loaded']} fresh item, "
        f"{report['promises_loaded']} promises). Every other "
        "country honestly says: no checked decision record yet.",
        f"- Sealed forecasts: **{report['sealed_forecasts']}**. "
        f"Probabilities issued: "
        f"**{report['probabilities_issued']}**. Horizons checked "
        "for every country: 3, 6, 12, 24, 36, 48, 60 months — "
        "each one not issued until the readiness gate passes.",
        f"- Baseline to beat: {report['baseline']}.",
        "",
        "## Standard reading (how to read each row)",
        "",
        "Tier 3 = deep checked decision record. Tier 1 = named and "
        "indexed, latest snapshot values joined where they exist, "
        "decisions not yet checked. A country merely mentioned in "
        "an India-Pakistan record is labelled a mention, not deep "
        "coverage. 'Not issued' is the honest forecast status: "
        "what will / will not happen is unknown here until checked "
        "records exist, a defined outcome and falsifier are "
        "sealed, and the readiness gate "
        "(`src/world_ledger/readiness.py`) passes. Full latest "
        "values (12 series), records, fresh, promises, per-horizon "
        "reasons and unknowns for every country are in "
        "`data/forecast_report.json`.",
        "",
        "| Continent | Countries | With latest values | Unknown | "
        "Deep decisions | Sealed forecasts |",
        "|---|---:|---:|---:|---|---:|",
    ]
    for cont in CONTINENT_ORDER:
        rows = by_cont[cont]
        known = sum(1 for c in rows
                    if c["latest_status"] ==
                    "joined_snapshot_values")
        deep = ", ".join(c["name"] for c in rows
                         if c["deep_decision_coverage"]) or "—"
        lines.append(f"| {cont} | {len(rows)} | {known} | "
                     f"{len(rows) - known} | {deep} | 0 |")
    for cont in CONTINENT_ORDER:
        rows = sorted(by_cont[cont], key=lambda c: c["name"])
        lines += ["", f"## {cont} ({len(rows)} countries)", "",
                  "| Country | Tier | Latest joined values or "
                  "unknown | Decisions inside | Fresh / promises | "
                  "Forecast 3/6/12/24/36/48/60m |",
                  "|---|---:|---|---|---|---|"]
        for c in rows:
            star = " ⭐ special focus" if c["special_focus"] else ""
            if c["decision_records_inside"]:
                dec = "; ".join(
                    f"{r['date_label']}: {r['title']} "
                    f"[{r['claim_type']}]"
                    for r in c["decision_records_inside"])
                if not c["deep_decision_coverage"]:
                    dec += " (mention only, not deep coverage)"
            else:
                dec = "No checked decision record yet — unknown, " \
                      "never guessed"
            fp = (f"fresh {len(c['fresh_this_month'])} · "
                  f"promises {len(c['promises'])}")
            lines.append(
                f"| {c['name']} ({c['code_alpha2']}){star} | "
                f"{c['coverage_tier']} | "
                f"{_fmt_latest(c, series)} | {dec} | {fp} | "
                "not issued at any horizon (gate not passed; "
                "baseline no-change; probability null) |")
    lines += ["", "## Deep pair detail (India + Pakistan)", ""]
    for c in report["countries"]:
        if not c["deep_decision_coverage"]:
            continue
        lines += [f"### {c['name']} ({c['code_alpha2']})"
                  + (" ⭐ special focus" if c["special_focus"]
                     else ""), "",
                  f"- Latest: {_fmt_latest(c, series)}",
                  f"- Baseline: {c['baseline_no_change']}",
                  "- Decision records inside:"]
        lines += [f"  - {r['date_label']}: {r['title']} "
                  f"[{r['claim_type']}, {r['id']}]"
                  for r in c["decision_records_inside"]]
        lines.append("- Fresh this month:")
        lines += [f"  - {f['date']}: {f['title']} "
                  f"[{f['claim_type']}] — {f['summary']}"
                  for f in c["fresh_this_month"]] or \
            ["  - none checked inside for this country"]
        lines.append("- Promises:")
        lines += [f"  - {p['promise']} — status {p['status']}; "
                  f"{p['evidence']}" for p in c["promises"]]
        lines.append("- Forecast horizons (format demo only, "
                     "not a forecast):")
        lines += [f"  - {h['months']}m: {h['status']}; "
                  f"{h['what_will_or_will_not']} "
                  f"Falsifier: {h['falsifier']} "
                  f"Reasons: {'; '.join(h['not_issued_reasons'])}"
                  for h in c["forecast_horizons"]]
        lines.append("- Unknowns: " + "; ".join(c["unknowns"]))
        lines.append("")
    lines += [
        "## Honest limits",
        "",
        "- This report covers everything we have inside today; it "
        "is not literal global completeness. Secret, unpublished "
        "or unchecked decisions are unknown, never invented.",
        "- Two loaded origin records carry no country code "
        "(Mehrgarh, Indus Valley cities) and are listed in the "
        "JSON as unassigned context, not silently given to a "
        "country.",
        "- Indicators end 2024 in source; no 2025/2026 values "
        "invented. Fresh deep coverage is December 2026, India + "
        "Pakistan only.",
        "- What will / will not happen is claimed nowhere in this "
        "report: sealed forecasts 0, probabilities 0, until the "
        "readiness gate passes on a real candidate and Keyur "
        "approves issuance.",
        "",
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="fail if generated files are stale")
    args = ap.parse_args()
    report = build_report()
    md = build_markdown(report)
    js = json.dumps(report, ensure_ascii=False, indent=1,
                    sort_keys=False) + "\n"
    targets = [(ROOT / "docs" / "FORECAST_REPORT.md", md),
               (ROOT / "data" / "forecast_report.json", js)]
    if args.check:
        stale = [str(p.relative_to(ROOT)) for p, text in targets
                 if not p.exists() or p.read_text("utf-8") != text]
        if stale:
            print("STALE: " + ", ".join(stale))
            return 1
        print("forecast report current: 249 countries, "
              "sealed 0, probabilities 0")
        return 0
    for p, text in targets:
        p.write_text(text, encoding="utf-8")
        print(f"wrote {p.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
