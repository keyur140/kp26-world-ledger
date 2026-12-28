# KP26 World Ledger: two exploratory runs (A till 2022, B till 2026).
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
"""Run sealed exploratory protocols A and B; refuse on seal mismatch.

Exploratory only, never confirmatory. Run A uses only year<=2022 values
(pseudo-out-of-sample, revised-data caveat in its protocol). Run B uses
latest available per source (indicators 2024, records Dec 2026).
No imputation, aggregates excluded from cross-country checks, no
forecast probability issued.
"""
import hashlib, json, math, statistics, sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = {
    "run-a": ROOT / "study/run_a_till_2022",
    "run-b": ROOT / "study/run_b_till_2026",
}

def seal_of(folder):
    proto = (folder / "PROTOCOL.md").read_bytes()
    seal = (folder / "PROTOCOL.sha256").read_text().split()[0]
    if hashlib.sha256(proto).hexdigest() != seal:
        raise SystemExit(f"REFUSED: protocol seal mismatch in {folder}")
    return seal

def load():
    snap = json.loads((ROOT / "data/world_snapshot.json").read_text())
    frame = json.loads((ROOT / "data/countries.json").read_text())["countries"]
    records = json.loads((ROOT / "data/records.json").read_text())
    ents = {e["iso3"]: e for e in snap["entities"]}
    economies = [i for i, e in ents.items() if not e["aggregate"]]
    iso2_cont = {c["code_alpha2"]: c["continent_primary"] for c in frame}
    return snap, records, ents, economies, iso2_cont

def pearson(pairs):
    n = len(pairs)
    if n < 3:
        return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in pairs)
    sxx = sum((x - mx) ** 2 for x in xs); syy = sum((y - my) ** 2 for y in ys)
    return None if sxx == 0 or syy == 0 else sxy / math.sqrt(sxx * syy)

def quantiles(vals):
    if not vals:
        return {"n": 0}
    s = sorted(vals); q = lambda p: s[min(len(s) - 1, int(p * len(s)))]
    return {"n": len(s), "min": round(s[0], 4), "q1": round(q(.25), 4),
            "median": round(statistics.median(s), 4),
            "q3": round(q(.75), 4), "max": round(s[-1], 4)}

def coverage(snap, ents, economies, iso2_cont, max_year):
    values, series = snap["values"], snap["series"]
    years = max_year - 1960 + 1
    per_series, total_present = {}, 0
    for code in series:
        present = sum(1 for iso in economies
                      for y in values[code].get(iso, {}) if int(y) <= max_year)
        possible = len(economies) * years
        latest = max((int(y) for iso in economies
                      for y in values[code].get(iso, {}) if int(y) <= max_year),
                     default=None)
        per_series[code] = {
            "sector": series[code].get("sector"), "values_present": present,
            "possible_cells": possible,
            "missing_pct": round(100 * (1 - present / possible), 2),
            "latest_year_present": latest}
        total_present += present
    cont = defaultdict(lambda: {"economies": 0, "values": 0, "possible": 0})
    for iso in economies:
        c = iso2_cont.get(ents[iso]["iso2"], "Unjoined")
        cont[c]["economies"] += 1
        cont[c]["possible"] += len(series) * years
        cont[c]["values"] += sum(
            1 for code in series for y in values[code].get(iso, {})
            if int(y) <= max_year)
    for v in cont.values():
        v["coverage_pct"] = round(100 * v["values"] / v["possible"], 2)
    possible = len(economies) * len(series) * years
    return {"max_year": max_year, "economies": len(economies),
            "entities_total": len(ents), "series": len(series),
            "values_present_economies": total_present,
            "possible_cells_economies": possible,
            "missing_pct_economies": round(100 * (1 - total_present / possible), 2),
            "per_series": per_series, "per_continent": dict(cont)}

def correlations(snap, economies, getter, basis):
    values, series = snap["values"], snap["series"]
    out = []
    for a, b in combinations(series, 2):
        pairs = [(getter(a, i), getter(b, i)) for i in economies]
        pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
        r = pearson(pairs)
        if r is not None and len(pairs) >= 30:
            out.append({"series_a": a, "series_b": b,
                        "pearson_r": round(r, 4), "n_countries": len(pairs),
                        "basis": basis, "label": "correlation_not_causation"})
    return sorted(out, key=lambda x: -abs(x["pearson_r"]))

def change(snap, economies, y0, y1):
    out = {}
    for code in snap["series"]:
        diffs = []
        for iso in economies:
            yrs = snap["values"][code].get(iso, {})
            if str(y0) in yrs and str(y1) in yrs:
                diffs.append(yrs[str(y1)] - yrs[str(y0)])
        out[code] = {**quantiles(diffs),
                     "share_rising": round(sum(d > 0 for d in diffs) / len(diffs), 4)
                     if diffs else None}
    return out

def forecast_checks(snap, economies):
    """Pseudo-OOS: origins 2017-2021, horizons 1-5y, targets <=2022."""
    values = snap["values"]
    cells = []
    for code in snap["series"]:
        positive = all(v > 0 for iso in economies
                       for v in values[code].get(iso, {}).values())
        for horizon in range(1, 6):
            errors = defaultdict(list); smape = defaultdict(list)
            direction = defaultdict(lambda: [0, 0])
            for origin in range(2017, 2022):
                target = origin + horizon
                if target > 2022:
                    continue
                for iso in economies:
                    yrs = {int(y): v for y, v in values[code].get(iso, {}).items()
                           if int(y) <= 2022}
                    if origin not in yrs or target not in yrs:
                        continue
                    actual, base = yrs[target], yrs[origin]
                    preds = {"no_change": base}
                    diffs = [yrs[origin - k] - yrs[origin - k - 1]
                             for k in range(5)
                             if origin - k in yrs and origin - k - 1 in yrs]
                    if len(diffs) >= 4:
                        preds["drift"] = base + horizon * statistics.mean(diffs)
                    if positive:
                        logs = [math.log(yrs[origin - k]) - math.log(yrs[origin - k - 1])
                                for k in range(5)
                                if origin - k in yrs and origin - k - 1 in yrs
                                and yrs[origin - k] > 0 and yrs[origin - k - 1] > 0]
                        if len(logs) >= 4 and base > 0:
                            preds["log_drift"] = base * math.exp(
                                horizon * statistics.mean(logs))
                    for method, pred in preds.items():
                        errors[method].append(abs(pred - actual))
                        denom = (abs(pred) + abs(actual)) / 2
                        if denom:
                            smape[method].append(200 * abs(pred - actual) / (2 * denom) * 2 / 2)
                        if actual != base:
                            direction[method][1] += 1
                            if (pred - base) * (actual - base) > 0:
                                direction[method][0] += 1
            cell = {"series": code, "horizon_years": horizon,
                    "n_unit": "country_origin_pairs", "methods": {}}
            for method, errs in errors.items():
                cell["methods"][method] = {
                    "n": len(errs),
                    "mae": round(statistics.mean(errs), 4),
                    "rmse": round(math.sqrt(statistics.mean([e * e for e in errs])), 4),
                    "smape_pct": round(statistics.mean(smape[method]), 3)
                    if smape[method] else None,
                    "direction_accuracy": None if method == "no_change" else round(
                        direction[method][0] / direction[method][1], 4)
                    if direction[method][1] else None,
                    "direction_n": direction[method][1]}
            ranked = [m for m, s in cell["methods"].items() if s["n"] >= 30]
            cell["status"] = "reported" if ranked else "insufficient_n_lt_30"
            cell["best_by_mae"] = min(ranked, key=lambda m: cell["methods"][m]["mae"]) \
                if ranked else None
            cells.append(cell)
    wins = Counter(c["best_by_mae"] for c in cells if c["best_by_mae"])
    return {"origins": [2017, 2021], "horizons_years": [1, 5],
            "target_max_year": 2022, "cells": cells,
            "cells_reported": sum(c["status"] == "reported" for c in cells),
            "cells_insufficient": sum(c["status"] != "reported" for c in cells),
            "best_by_mae_cell_wins": dict(wins),
            "label": "pseudo_out_of_sample_exploratory_revised_data_caveat"}

def write(folder, results, md):
    (folder / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    (folder / "RESULTS.md").write_text(md)

def run_a():
    folder = RUNS["run-a"]; seal = seal_of(folder)
    snap, records, ents, economies, iso2_cont = load()
    cov = coverage(snap, ents, economies, iso2_cont, 2022)
    corr = correlations(snap, economies,
                        lambda c, i: snap["values"][c].get(i, {}).get("2022"),
                        "2022 cross-section")
    chg = change(snap, economies, 2000, 2022)
    fc = forecast_checks(snap, economies)
    results = {"author": "KEYUR SHAILESHKUMAR PATEL",
               "run": "A_till_2022", "label": "exploratory_not_confirmatory",
               "protocol_sha256": seal, "cutoff_year": 2022,
               "coverage": cov, "correlations_2022": corr,
               "change_2000_2022": chg, "forecast_style_checks": fc,
               "probabilities_issued": 0, "deviations": [],
               "nulls": [f"{fc['cells_insufficient']} series/horizon cells "
                         "insufficient (n<30), reported not hidden.",
                         "Health/education/technology/environment/military/"
                         "population: no series loaded (third-party refused)."]}
    top = corr[:5]
    md = ["# KP26 World Ledger — Exploratory Run A (till 2022) Results", "",
          "Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent)",
          f"**Exploratory, not confirmatory.** Protocol sealed before analysis: `{seal}`.",
          "Pseudo-out-of-sample only: values retrieved in 2026 may be revised;",
          "entity/series selection is the 2026 choice. No probability issued.", "",
          "## Coverage till 2022",
          f"Economies {cov['economies']} of {cov['entities_total']} entities, "
          f"{cov['series']} series, values {cov['values_present_economies']} of "
          f"{cov['possible_cells_economies']} cells "
          f"(missing {cov['missing_pct_economies']}%, never imputed).", "",
          "| Continent | Economies | Coverage |", "|---|---:|---:|"]
    for c, v in cov["per_continent"].items():
        md.append(f"| {c} | {v['economies']} | {v['coverage_pct']}% |")
    md += ["", "## Strongest 2022 correlations (correlation, not causation)",
           "| Series A | Series B | r | n |", "|---|---|---:|---:|"]
    md += [f"| {c['series_a']} | {c['series_b']} | {c['pearson_r']} | {c['n_countries']} |"
           for c in top]
    md += ["", "## Forecast-style pseudo-out-of-sample checks (2018-2022 targets)",
           f"Cells reported {fc['cells_reported']}, insufficient "
           f"{fc['cells_insufficient']}. Best-by-MAE cell wins: "
           f"{fc['best_by_mae_cell_wins']}. Full per-series/horizon MAE, RMSE,",
           "sMAPE and direction accuracy: `results.json`. Baselines only;",
           "this tests pipeline/baseline behaviour, not live forecast skill.",
           "", "## Nulls and deviations",
           *[f"- {n}" for n in results["nulls"]],
           "- Deviations from protocol: none."]
    write(folder, results, "\n".join(md) + "\n")
    print(f"RUN-A VALID seal={seal[:12]} values={cov['values_present_economies']} "
          f"missing_pct={cov['missing_pct_economies']} corr_pairs={len(corr)} "
          f"fc_cells={fc['cells_reported']}/{fc['cells_reported'] + fc['cells_insufficient']} "
          f"wins={fc['best_by_mae_cell_wins']}")

def run_b():
    folder = RUNS["run-b"]; seal = seal_of(folder)
    snap, records, ents, economies, iso2_cont = load()
    cov = coverage(snap, ents, economies, iso2_cont, 2024)
    corr24 = correlations(snap, economies,
                          lambda c, i: snap["values"][c].get(i, {}).get("2024"),
                          "2024 cross-section")
    def mean0024(c, i):
        vs = [v for y, v in snap["values"][c].get(i, {}).items()
              if 2000 <= int(y) <= 2024]
        return statistics.mean(vs) if len(vs) >= 10 else None
    corrmean = correlations(snap, economies, mean0024,
                            "2000-2024 country mean (>=10 years each)")
    recs = records["records"]
    ledger = {k: dict(Counter(str(r.get(k, "missing")) for r in recs))
              for k in ("universe", "signal_type", "claim_type",
                        "ledger_kind")}
    ledger["sectors"] = dict(Counter(s for r in recs
                                     for s in r.get("sectors", [])))
    demo = records["forecast_format_demo"]
    horizons = demo["horizons"]
    dry = {"label": demo["label"],
           "horizons_months": [h["months"] for h in horizons],
           "probabilities_issued": sum(h.get("probability") is not None
                                       for h in horizons),
           "all_falsifiers_present": all(h.get("falsifier") for h in horizons),
           "all_reasons_present": all(h.get("reasons_for") and h.get("reasons_against")
                                      for h in horizons),
           "fast_effect_months": [h["months"] for h in horizons
                                  if h.get("fast_effect_flag")],
           "scored_outcomes": 0}
    fresh = records["fresh_this_month"]
    snap_hash = hashlib.sha256((ROOT / "data/world_snapshot.json").read_bytes()).hexdigest()
    results = {"author": "KEYUR SHAILESHKUMAR PATEL",
               "run": "B_till_2026", "label": "exploratory_not_confirmatory",
               "protocol_sha256": seal,
               "latest_by_source": {"indicators_max_year": 2024,
                                    "records_checked_date": records["checked_date"],
                                    "fresh_month": fresh["month"],
                                    "fresh_items": len(fresh["items"])},
               "coverage": cov, "correlations_2024": corr24,
               "correlations_2000_2024_means": corrmean,
               "change_2000_2024": change(snap, economies, 2000, 2024),
               "change_2022_2024": change(snap, economies, 2022, 2024),
               "ledger_state": ledger, "records_total": len(recs),
               "promise_tracker_entries": len(records["promise_tracker"]),
               "forecast_dry_run": dry, "probabilities_issued": 0,
               "world_snapshot_sha256": snap_hash, "deviations": [],
               "nulls": ["No 2025/2026 indicator values exist in snapshot; none invented.",
                         "Health/education/technology/environment/military/"
                         "population: no whole-world series loaded.",
                         "Scored outcomes = 0; forecast is format demo only."]}
    md = ["# KP26 World Ledger — Exploratory Run B (real, till 2026) Results", "",
          "Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent)",
          f"**Exploratory, not confirmatory.** Protocol sealed before analysis: `{seal}`.",
          "Latest by source: indicators through 2024, records/fresh through",
          f"December 2026 (checked {records['checked_date']}). No probability issued.", "",
          "## Coverage",
          f"Economies {cov['economies']} of {cov['entities_total']} entities, "
          f"{cov['series']} series, values {cov['values_present_economies']} of "
          f"{cov['possible_cells_economies']} cells "
          f"(missing {cov['missing_pct_economies']}%, never imputed).", "",
          "| Continent | Economies | Coverage |", "|---|---:|---:|"]
    for c, v in cov["per_continent"].items():
        md.append(f"| {c} | {v['economies']} | {v['coverage_pct']}% |")
    md += ["", "## Strongest 2024 correlations (correlation, not causation)",
           "| Series A | Series B | r | n |", "|---|---|---:|---:|"]
    md += [f"| {c['series_a']} | {c['series_b']} | {c['pearson_r']} | {c['n_countries']} |"
           for c in corr24[:5]]
    md += ["", "## Ledger and forecast dry-run",
           f"Records {len(recs)}; fresh items {len(fresh['items'])} "
           f"({fresh['month']}); promise entries {len(records['promise_tracker'])}.",
           f"Horizons {dry['horizons_months']} months; probabilities issued "
           f"{dry['probabilities_issued']}; falsifiers all present "
           f"{dry['all_falsifiers_present']}; fast-effect {dry['fast_effect_months']};",
           "scored outcomes 0. Full counts/changes: `results.json`.",
           "", "## Nulls and deviations",
           *[f"- {n}" for n in results["nulls"]],
           "- Deviations from protocol: none."]
    write(folder, results, "\n".join(md) + "\n")
    print(f"RUN-B VALID seal={seal[:12]} values={cov['values_present_economies']} "
          f"missing_pct={cov['missing_pct_economies']} corr2024={len(corr24)} "
          f"corr_means={len(corrmean)} records={len(recs)} "
          f"probabilities={dry['probabilities_issued']}")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("run-a", "all"):
        run_a()
    if cmd in ("run-b", "all"):
        run_b()
    if cmd not in ("run-a", "run-b", "all"):
        raise SystemExit("usage: run_two_exploratory.py [run-a|run-b|all]")
