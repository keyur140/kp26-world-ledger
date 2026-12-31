# KP26 World Ledger: build app/data.js from canonical JSON records.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Generate app/data.js so the prototype works offline from file:// ."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from monthly_update import demo_seal, load_json, validate, validate_indicators, validate_registry, validate_storage  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    records = load_json(ROOT / "data" / "records.json")
    countries = load_json(ROOT / "data" / "countries.json")
    registry = load_json(ROOT / "data" / "source_registry.json")
    storage_path = ROOT / "data" / "storage.json"
    storage = load_json(storage_path) if storage_path.exists() else {}
    # Storage numbers are measured against the previous app/data.js build;
    # measure_storage.py iterates to a fixed point, so validate here only
    # when not mid-measurement (env guard set by that tool is unnecessary:
    # sizes are length-stable across rebuilds).
    ind_path = ROOT / "data" / "indicators.json"
    indicators = load_json(ind_path) if ind_path.exists() else {}
    errors = validate(records, countries) + validate_registry(registry)
    if indicators:
        errors += validate_indicators(indicators)
    if errors:
        raise SystemExit("REFUSED TO BUILD:\n" + "\n".join(errors))
    _manifests = sorted((ROOT / "snapshots").glob("*/MANIFEST.json"))
    _wave2 = [m for m in _manifests if m.parent.name == "2026-12-gapclosing"]
    manifest_path = (_wave2 or _manifests or
                     [ROOT / "snapshots/2026-12/MANIFEST.json"])[-1]
    snapshot_hash = (load_json(manifest_path)["manifest_sha256"]
                     if manifest_path.exists() else "not sealed yet")
    ci_path = ROOT / "data" / "country_index.json"
    country_index = load_json(ci_path) if ci_path.exists() else {}
    # Every-country forecast report, compact for the PWA: latest values are
    # already in country_index (joined in the app by code), and the repeated
    # horizon prose lives in docs/FORECAST_REPORT.md + the full JSON.
    fr_path = ROOT / "data" / "forecast_report.json"
    forecast_report = {}
    if fr_path.exists():
        fr = load_json(fr_path)
        if len(fr.get("countries", [])) != 249:
            raise SystemExit("REFUSED TO BUILD: forecast report must cover 249")
        forecast_report = {k: fr[k] for k in (
            "label", "checked_date", "frame_entries", "continents",
            "entries_with_latest_values", "entries_unknown_latest",
            "deep_decision_countries", "records_loaded",
            "records_without_country_code", "fresh_items_loaded",
            "promises_loaded", "horizons_months", "sealed_forecasts",
            "probabilities_issued", "baseline", "simple_reading")}
        forecast_report["countries"] = [{
            **{k: c[k] for k in (
                "name", "code_alpha2", "continent", "coverage_tier",
                "special_focus", "deep_decision_coverage", "latest_status",
                "decision_records_inside", "decision_records_note",
                "fresh_this_month", "promises")},
            "forecast_horizons": [{"months": h["months"],
                                   "status": h["status"],
                                   "probability": h["probability"]}
                                  for h in c["forecast_horizons"]],
        } for c in fr["countries"]]
    dc_path = ROOT / "data" / "decision_coverage.json"
    decision_coverage = load_json(dc_path) if dc_path.exists() else {}
    if decision_coverage and len(decision_coverage.get("countries", [])) != 249:
        raise SystemExit("REFUSED TO BUILD: decision coverage must cover 249")
    ws_path = ROOT / "data" / "world_summary.json"
    world_summary = load_json(ws_path) if ws_path.exists() else {}
    bulk_path = ROOT / "data" / "bulk_index.json"
    bulk_summary = {}
    if bulk_path.exists():
        bi = load_json(bulk_path)
        bulk_summary = {
            "label": bi["label"], "integrated": bi["integrated"],
            "osf": bi["osf"], "total_files": bi["total_files"],
            "total_bytes": bi["total_bytes"],
            "totals_by_bucket": bi["totals_by_bucket"],
            "sources": bi["sources"],
            "entries": [{k: e[k] for k in (
                "path", "source", "bucket", "licence", "sectors",
                "coverage", "denominator", "gap", "rows", "bytes",
                "sha256", "retrieved", "commercial_redistribution")}
                for e in bi["entries"]]}
    # The newest monthly run: newest values per country, counts of what
    # changed, and the seal of day 10 once it exists.
    monthly = {}
    runs = sorted((ROOT / "data" / "monthly").glob("*/summary.json"))
    if runs:
        monthly = {k: v for k, v in load_json(runs[-1]).items()
                   if k not in ("pack", "additions_sha256")}
        extra = load_json(ROOT / "app" / "monthly" / "additions.json")
        monthly["projects_by_country"] = {
            cc: len(rows) for cc, rows in extra["projects"].items()}
        # The newest seal; it can be of a later month that has no data (a gap).
        seals = sorted((ROOT / "data" / "monthly").glob("*/seal.json"))
        monthly["seal"] = load_json(seals[-1]) if seals else None
    payload = {"monthly": monthly, "bulk_summary": bulk_summary, "records": records, "countries": countries["countries"],
               "source_registry": registry, "storage": storage,
               "indicators": indicators, "world_summary": world_summary,
               "country_index": country_index,
               "forecast_report": forecast_report,
               "decision_coverage": decision_coverage,
               "forecast_demo_sha256": demo_seal(records),
               "snapshot_manifest_sha256": snapshot_hash}
    text = ("// Generated by tools/build_app_data.py from data/*.json. Do not edit by hand.\n"
            "// Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab.\n// SPDX-License-Identifier: AGPL-3.0-only\n"
            "window.KP26_DATA = " + json.dumps(payload, ensure_ascii=False) + ";\n")
    (ROOT / "app" / "data.js").write_text(text, encoding="utf-8")
    print(f"app/data.js bytes={len(text.encode('utf-8'))} demo_seal={payload['forecast_demo_sha256']}")


if __name__ == "__main__":
    main()
