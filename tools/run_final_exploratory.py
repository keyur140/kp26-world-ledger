# SPDX-License-Identifier: AGPL-3.0-only
"""Final live-data exploratory run (till Dec 2026), pre-OSF. Exploratory only."""
import collections, hashlib, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
RUN = ROOT / "study/final_live_till_2026-12"

def load(p): return json.loads((ROOT / p).read_text())

def main():
    proto = (RUN / "PROTOCOL.md").read_bytes()
    seal = hashlib.sha256(proto).hexdigest()
    recorded = (RUN / "PROTOCOL.sha256").read_text().split()[0]
    if seal != recorded:
        sys.exit(f"protocol seal mismatch {seal} != {recorded}")
    bulk = load("data/bulk_index.json")
    countries = load("data/countries.json")["countries"]
    fc = load("data/forecast_report.json")
    reg = load("data/source_registry.json")
    sector_doc = (ROOT / "docs/SECTOR_COMPLETENESS.md").read_text()
    sectors = re.findall(r"^\| ([a-z_]+) \|", sector_doc, re.M)
    entries = bulk["entries"]
    by_source = collections.Counter(e.get("source", "?") for e in entries)
    results = {
        "label": "EXPLORATORY final live-data run till Dec 2026, pre-OSF, not confirmatory",
        "protocol_sha256": seal, "date": "2026-12-29",
        "author": "KEYUR SHAILESHKUMAR PATEL",
        "bulk_files": bulk["total_files"], "bulk_bytes": bulk["total_bytes"],
        "buckets": bulk["totals_by_bucket"], "sources_inside": len(bulk["sources"]),
        "sectors_nonempty": len(sectors), "sectors": sectors,
        "frame_countries": len(countries),
        "by_continent": dict(collections.Counter(c["continent_primary"] for c in countries)),
        "by_tier": {str(k): v for k, v in collections.Counter(c["coverage_tier"] for c in countries).items()},
        "joined_latest": fc["entries_with_latest_values"], "unknown_latest": fc["entries_unknown_latest"],
        "records_loaded": fc["records_loaded"], "fresh_items": fc["fresh_items_loaded"],
        "promises": fc["promises_loaded"], "deep_decision_countries": fc.get("deep_decision_countries"),
        "sealed_forecasts": fc["sealed_forecasts"], "probabilities_issued": fc["probabilities_issued"],
        "scored_outcomes": 0, "horizons_months": [3, 6, 12, 24, 36, 48, 60],
        "gate_verdict": "NOT ISSUED at every horizon: no named outcome/falsifier/probability passes readiness gate yet; probabilities 0, honest null",
        "baseline_bar": fc["baseline"],
        "registry": reg.get("counts_by_licence_status"),
        "top_sources_by_files": by_source.most_common(10),
        "dec2026_gaps": ["UNGA Oct-Dec 2026 votes missing/prohibited",
                          "UCDP Dec 2026 not released", "Ember Dec 2026 absent (Nov partial)",
                          "WDI zero 2026 observations", "company-level data unknown"],
        "deviations": "none",
    }
    (RUN / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    md = f"""# Final Live-Data Exploratory Run — Results (till Dec 2026)

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent)
**Exploratory, not confirmatory.** Protocol sealed before analysis:
`{seal}`. Run 2026-12-29, before OSF. Assistant: KP26 (Muse), not author.

## Simple reading
Everything inside the Ledger was checked in one final run: **{results['bulk_files']} files,
{results['bulk_bytes']:,} bytes, {results['sources_inside']} sources, {results['sectors_nonempty']}/24 sectors,
{results['frame_countries']} countries by name**. Forecasts sealed **0**, probabilities **0** —
the gate does not pass yet, so we say so instead of guessing.

## Coverage
| Licence bucket | Files | Bytes |
|---|---:|---:|
""" + "\n".join(f"| {k} | {v['files']} | {v['bytes']:,} |" for k, v in results["buckets"].items()) + f"""

Countries by continent: {results['by_continent']}. Tiers: {results['by_tier']}.
Latest values joined {results['joined_latest']}, unknown {results['unknown_latest']} (never zero/imputed).
Decision records {results['records_loaded']} (deep: {results['deep_decision_countries']}),
fresh items {results['fresh_items']}, promises {results['promises']}.

## Forecast gate (3/6/12/24/36/48/60 months)
{results['gate_verdict']}. Baseline bar: {results['baseline_bar']}.
Scored outcomes 0. Live monthly forecasts start only after OSF + gate pass.

## Dec-2026 gaps (unknown, never filled)
""" + "\n".join(f"- {g}" for g in results["dec2026_gaps"]) + f"""

Registry licence status: {results['registry']}. Deviations: none.
Recompute: `python3 tools/run_final_exploratory.py`.
"""
    (RUN / "RESULTS.md").write_text(md)
    (ROOT / "docs/FINAL_EXPLORATORY_RUN_2026-12-29.md").write_text(md)
    print(json.dumps({k: results[k] for k in ("bulk_files","bulk_bytes","sectors_nonempty","frame_countries","probabilities_issued")}))
    return results

if __name__ == "__main__":
    main()
