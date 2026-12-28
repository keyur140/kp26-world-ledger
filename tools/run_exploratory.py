# KP26 World Ledger: exploratory run (protocol sealed before running).
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Run the exploratory audit in exploratory/PROTOCOL.md.

Exploratory, NOT confirmatory. Writes exploratory/results.json and
exploratory/RESULTS.md. Refuses to run if the protocol seal does not match.
"""
import copy
import gzip
import hashlib
import json
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from monthly_update import (load_json, validate, validate_indicators,  # noqa: E402
                            validate_registry)

ROOT = Path(__file__).resolve().parents[1]


def counter(items):
    return dict(sorted(Counter(items).items(), key=lambda kv: str(kv[0])))


def main() -> int:
    protocol = (ROOT / "exploratory/PROTOCOL.md").read_bytes()
    seal = (ROOT / "exploratory/PROTOCOL.sha256").read_text().split()[0]
    actual = hashlib.sha256(protocol).hexdigest()
    if actual != seal:
        raise SystemExit(f"REFUSED: protocol seal mismatch {actual} != {seal}")
    records = load_json(ROOT / "data/records.json")
    countries = load_json(ROOT / "data/countries.json")
    registry = load_json(ROOT / "data/source_registry.json")
    storage = load_json(ROOT / "data/storage.json")
    ind_path = ROOT / "data/indicators.json"
    indicators = load_json(ind_path) if ind_path.exists() else {}
    recs = records["records"]

    # Q1/Q2 coverage + counts
    sectors_all = records["sectors"]
    sector_counts = counter(s for r in recs for s in r["sectors"])
    q1 = {
        "frame_entries": len(countries["countries"]),
        "continents": len({c["continent_primary"]
                           for c in countries["countries"]}),
        "coverage_tiers": counter(c["coverage_tier"]
                                  for c in countries["countries"]),
        "records_loaded": len(recs),
        "sources_registered": len(records["sources"]),
        "registry_families": registry["seed_count"],
        "registry_licence": registry["counts_by_licence_status"],
        "unchecked_sources_listed": len(
            records["completeness_audit"]["unchecked_sources"]),
        "deep_countries": records["completeness_audit"]["checked_scope"]
        ["deep_countries"],
        "nulls": {
            "sectors_with_zero_records": [s for s in sectors_all
                                          if sector_counts.get(s, 0) == 0],
            "universes_with_zero_records": [
                u["id"] for u in records["information_multiverse"]["universes"]
                if not any(r["universe"] == u["id"] for r in recs)],
            "signal_types_with_zero_decisions": [
                t["id"] for t in records["signal_taxonomy"]
                if not any(r.get("signal_type") == t["id"] for r in recs)],
            "eras_with_zero_records": [
                e["id"] for e in records["eras"]
                if not any(r["era"] == e["id"] for r in recs)],
        },
    }
    q2 = {
        "by_claim_type": counter(r["claim_type"] for r in recs),
        "by_universe": counter(r["universe"] for r in recs),
        "by_era": counter(r["era"] for r in recs),
        "by_ledger_kind": counter(r["ledger_kind"] for r in recs),
        "by_signal_type": counter(str(r.get("signal_type")) for r in recs),
        "by_sector": sector_counts,
        "by_country": counter(c for r in recs for c in r["countries"]),
        "fresh_items": len(records["fresh_this_month"]["items"]),
    }

    # Q3 checker audit
    rec_ids = {r["id"] for r in recs}
    src_ids = {s["id"] for s in records["sources"]}
    claims = records["open_checker"]["claim_lines"]
    orphans = [c["id"] for c in claims
               if not set(c["record_ids"]) <= rec_ids
               or not set(c["source_ids"]) <= src_ids]
    q3 = {"claim_lines": len(claims), "orphan_claims": orphans,
          "by_universe": counter(c["universe"] for c in claims),
          "by_claim_type": counter(c["claim_type"] for c in claims),
          "all_have_reasoning_chain": all(c.get("reasoning_chain")
                                          for c in claims)}

    # Q4 storage/retrieval re-measure (this machine, current files)
    files = {}
    for rel in ["data/records.json", "data/countries.json",
                "data/source_registry.json", "data/indicators.json",
                "app/data.js", "index.html"]:
        data = (ROOT / rel).read_bytes()
        gz = gzip.compress(data, compresslevel=9, mtime=0)
        entry = {"raw_bytes": len(data), "gzip9_bytes": len(gz),
                 "gzip9_ratio": round(len(data) / len(gz), 3)}
        try:
            import brotli
            br = brotli.compress(data, quality=11)
            entry.update({"brotli11_bytes": len(br),
                          "brotli11_ratio": round(len(data) / len(br), 3),
                          "restore_hash_match":
                          hashlib.sha256(brotli.decompress(br)).hexdigest()
                          == hashlib.sha256(data).hexdigest()})
        except ImportError:
            entry["brotli11"] = "not available on this machine"
        files[rel] = entry
    index = {c["code_alpha2"]: c for c in countries["countries"]}
    times = []
    for _ in range(2000):
        t0 = time.perf_counter_ns()
        _ = index["IN"], index["PK"]
        times.append(time.perf_counter_ns() - t0)
    q4 = {"files": files,
          "stored_avg_decision_bytes":
          storage.get("per_record", {}).get("compact_avg_bytes"),
          "country_lookup_median_microseconds":
          round(statistics.median(times) / 1000, 3),
          "note": "Local machine timing; phone not tested."}

    # Q5 forecast dry run
    horizons = records["forecast_format_demo"]["horizons"]
    q5 = {"months": sorted(h["months"] for h in horizons),
          "probabilities_issued": sum(1 for h in horizons
                                      if h.get("probability") is not None),
          "all_have_falsifier": all(h.get("falsifier") for h in horizons),
          "fast_effect_months": sorted(h["months"] for h in horizons
                                       if h.get("fast_effect_flag"))}

    # Q6 known-answer gates: broken copies must be refused
    def refused(mutator, validator=validate):
        bad = copy.deepcopy(records)
        mutator(bad)
        if validator is validate:
            return len(validator(bad, countries)) > 0
        return len(validator(bad)) > 0

    gates = {
        "real_data_valid": validate(records, countries) == [],
        "registry_valid": validate_registry(registry) == [],
        "indicators_valid": (validate_indicators(indicators) == []
                             if indicators else None),
        "unlabelled_refused": refused(
            lambda b: b["records"][0].update(claim_type="certain")),
        "unsourced_refused": refused(
            lambda b: b["records"][0].update(source_id="no_such_source")),
        "demo_probability_refused": refused(
            lambda b: b["forecast_format_demo"]["horizons"][0]
            .update(probability=0.5)),
        "universe_mixing_refused": refused(
            lambda b: b["open_checker"]["claim_lines"][0]
            .update(universe="forecast_futures")),
    }
    if indicators:
        bad = copy.deepcopy(indicators)
        bad["correlations"][0]["label"] = "causal"
        gates["causal_correlation_label_refused"] = (
            len(validate_indicators(bad)) > 0)
        bad2 = copy.deepcopy(indicators)
        bad2["indicators"][0]["source_organisation"] = "SIPRI (third party)"
        gates["third_party_series_refused"] = (
            len(validate_indicators(bad2)) > 0)

    # Q7 ingestion summary
    q7 = {"loaded": bool(indicators)}
    if indicators:
        q7.update({
            "retrieved_date": indicators["retrieved_date"],
            "series": [i["code"] for i in indicators["indicators"]],
            "entities": list(indicators["entities"]),
            "values_total": sum(len(v) for i in indicators["indicators"]
                                for v in i["values"].values()),
            "missing_total": sum(len(m) for i in indicators["indicators"]
                                 for m in i["missing_years"].values()),
            "correlations": indicators["correlations"],
        })

    failures = [k for k, v in gates.items() if v is False]
    results = {
        "author": "KEYUR SHAILESHKUMAR PATEL",
        "run": "exploratory_not_confirmatory",
        "protocol_sha256": seal,
        "q1_coverage": q1, "q2_counts": q2, "q3_checker": q3,
        "q4_storage_retrieval": q4, "q5_forecast_dry_run": q5,
        "q6_known_answer_gates": gates, "q7_ingestion": q7,
        "failures": failures,
        "deviations": [
            "First World Bank API fetch timed out once; tool gained polite "
            "retry (4 attempts, backoff) and succeeded. No data fabricated.",
            "Storage re-measurement here is gzip/brotli on current files; "
            "full storage.json regeneration is tools/measure_storage.py.",
        ],
    }
    (ROOT / "exploratory/results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")
    md = f"""# Exploratory run results — KP26 World Ledger

Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).
**Exploratory, not confirmatory.** Protocol sealed before running:
SHA-256 `{seal}` (`exploratory/PROTOCOL.md`). Machine-readable:
`exploratory/results.json`. Private local only; nothing published.

## Q1 Coverage (nulls shown, not hidden)
- Frame: {q1['frame_entries']} entries, {q1['continents']} continents,
  tiers {q1['coverage_tiers']} (deep pair only at Tier 3).
- Records loaded: {q1['records_loaded']}; sources {q1['sources_registered']};
  registry {q1['registry_families']} families {q1['registry_licence']};
  unchecked sources listed: {q1['unchecked_sources_listed']}.
- Nulls: sectors with zero records {q1['nulls']['sectors_with_zero_records']};
  universes with zero records {q1['nulls']['universes_with_zero_records']};
  signal types with zero decisions
  {q1['nulls']['signal_types_with_zero_decisions']};
  eras with zero records {q1['nulls']['eras_with_zero_records']}.

## Q2 Counts
Claim types {q2['by_claim_type']}; universes {q2['by_universe']};
eras {q2['by_era']}; ledger {q2['by_ledger_kind']};
signals {q2['by_signal_type']}; fresh items {q2['fresh_items']}.

## Q3 Open checker
{q3['claim_lines']} claim lines, orphans {q3['orphan_claims']},
universes {q3['by_universe']}, reasoning chains on all:
{q3['all_have_reasoning_chain']}.

## Q4 Storage / retrieval (re-measured, this machine)
""" + "\n".join(
        f"- `{rel}`: {m['raw_bytes']:,} B raw, gzip-9 x{m['gzip9_ratio']}"
        + (f", brotli-11 x{m['brotli11_ratio']}, restore hash match "
           f"{m['restore_hash_match']}" if "brotli11_ratio" in m else "")
        for rel, m in files.items()) + f"""
- Country lookup median {q4['country_lookup_median_microseconds']}
  microseconds (local index; phone not tested).

## Q5 Forecast format dry run
Months {q5['months']}; probabilities issued
{q5['probabilities_issued']} (none — format only); falsifier on all:
{q5['all_have_falsifier']}; fast-effect months {q5['fast_effect_months']}.

## Q6 Known-answer gates
{gates}
Failures: {failures if failures else "none"}.

## Q7 First ingestion batch (licence-verified only)
""" + (f"""World Bank WDI via official API, retrieved
{q7['retrieved_date']}: series {q7['series']} x {q7['entities']},
{q7['values_total']} values, {q7['missing_total']} missing in range.
Correlations labelled correlation-not-causation with n/period in
`data/indicators.json` and section 16 of the prototype. Third-party WDI
series were refused by the per-series source check.
""" if indicators else "Not loaded.\n") + """
## Deviations
""" + "\n".join(f"- {d}" for d in results["deviations"]) + """

## What this does not show
No confirmatory evidence, no live feed, no scored forecast, no global
completeness. Deep coverage remains India + Pakistan; most of the frame
is Tier 1 unknown. Next confirmatory step needs its own preregistered
protocol sealed before its data are seen.
"""
    (ROOT / "exploratory/RESULTS.md").write_text(md, encoding="utf-8")
    print(f"exploratory done failures={failures} "
          f"records={len(recs)} claims={len(claims)} "
          f"indicators={len(indicators.get('indicators', []))}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
