# KP26 World Ledger: validate labelled records and seal a monthly snapshot.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Monthly update pipeline skeleton (local only, no automation switched on).

Usage:
  python3 tools/monthly_update.py --validate
  python3 tools/monthly_update.py --seal 2026-12
  python3 tools/monthly_update.py --demo-seal

The sealer refuses unlabelled or unsourced records. A seal is a SHA-256
manifest of the snapshot files; it proves the files did not change after
sealing. It does not prove the contents are true.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLAIM_TYPES = {"fact", "official_claim", "report", "inference", "forecast", "unknown"}
ERAS = {"origins", "early_modern", "state_system", "modern_core", "dense_live", "future"}
REQUIRED_RECORD_FIELDS = {
    "id", "date_label", "year_start", "era", "entity_type", "actors", "sectors",
    "claim_type", "title", "summary", "source_id", "checked_date", "freshness",
    "coverage_tier", "quality", "unknowns",
    "ledger_kind", "countries", "continent", "signal_type",
}
SEAL_FILES = [
    "data/records.json", "data/countries.json", "docs/DATA_CATALOGUE.md",
    "docs/SCHEMA.md", "docs/SIGNALS.md", "docs/CHECKER_LANGUAGE.md",
    "docs/KP26_TECH.md", "docs/COMPLETENESS.md", "docs/SOURCE_REGISTRY.md",
    "docs/STORAGE_SHRINK.md", "docs/MULTIVERSE.md",
    "data/source_registry.json",
    "data/storage.json", "data/indicators.json",
    "exploratory/PROTOCOL.md", "README.md",
    "manifest.webmanifest",
    # Wave-2 blueprint fix: bulk provenance is hash-bound into the
    # seal, not just referenced. Bulk manifest files themselves are
    # bound via manifest["bulk_manifests"] in seal() (hashes taken
    # from data/bulk_index.json and recomputed from disk).
    "data/bulk_index.json", "data/revision_history.json",
    "docs/SECTOR_COMPLETENESS.md", "docs/REFUSALS.md",
    "docs/WAVE3_AND_FREEZE_GATE.md", "docs/LICENCE_CLEARANCE.md",
    "data/country_index.json", "data/forecast_report.json",
]
TECH_IDS = {
    "kp26_method", "vidya_open", "early_act", "mews", "regional",
    "ai_audit_act", "discovery_replication", "charter_eval", "kp26_shrink", "fs_ai",
    "pwa", "public_surfaces",
}
TECH_STATUSES = {"integrated", "designed", "candidate"}
SIGNAL_TYPES = {
    "summit_talks_announcements", "government_decisions", "treaty_actions",
    "sanctions_trade", "military_posture", "budgets", "central_bank_finance",
    "energy_food_prices", "climate_disasters", "health", "migration",
    "technology_ai_space", "elections_appointments", "court_legal",
    "infrastructure",
}
FRESH_CLAIM_TYPES = {"fact", "official_claim", "report"}
FRESH_REQUIRED_FIELDS = {
    "id", "date", "actor", "countries", "title", "summary", "claim_type",
    "signal_type", "sectors", "source_id", "checked_date", "fast_effect",
    "unknowns",
}
TAXONOMY_REQUIRED_FIELDS = {
    "id", "label", "description", "source_family", "update_cadence",
    "freshness_rule", "forecast_horizons_months", "sectors",
}
FORECAST_MONTHS = {3, 6, 12, 24, 36, 48, 60}
LEDGER_KINDS = {"decision", "event", "context", "gap"}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(records: dict, countries: dict) -> list:
    errors = []
    source_ids = {s["id"] for s in records.get("sources", [])}
    sectors = set(records.get("sectors", []))
    if not source_ids:
        errors.append("no sources registered")
    seen = set()
    for rec in records.get("records", []):
        rid = rec.get("id", "<missing id>")
        missing = REQUIRED_RECORD_FIELDS - set(rec)
        if missing:
            errors.append(f"{rid}: missing fields {sorted(missing)}")
            continue
        if rid in seen:
            errors.append(f"{rid}: duplicate id")
        seen.add(rid)
        if rec["claim_type"] not in CLAIM_TYPES:
            errors.append(f"{rid}: bad claim_type {rec['claim_type']!r}")
        if rec["era"] not in ERAS:
            errors.append(f"{rid}: bad era {rec['era']!r}")
        if rec["source_id"] not in source_ids:
            errors.append(f"{rid}: unsourced or unknown source_id {rec['source_id']!r}")
        bad_sectors = set(rec["sectors"]) - sectors
        if bad_sectors:
            errors.append(f"{rid}: unknown sectors {sorted(bad_sectors)}")
        if not rec["summary"].strip() or not rec["title"].strip():
            errors.append(f"{rid}: empty title or summary")
        if rec["ledger_kind"] not in LEDGER_KINDS:
            errors.append(f"{rid}: bad ledger_kind {rec['ledger_kind']!r}")
        if rec["signal_type"] is not None and rec["signal_type"] not in SIGNAL_TYPES:
            errors.append(f"{rid}: unknown ledger signal_type")
        if rec["ledger_kind"] == "decision" and not rec["signal_type"]:
            errors.append(f"{rid}: decision record needs a signal_type")
        if not isinstance(rec["countries"], list) or not str(rec["continent"]).strip():
            errors.append(f"{rid}: ledger countries/continent required")
    # Signal taxonomy must be complete: all-mix signals, no silent gaps.
    taxonomy = records.get("signal_taxonomy", [])
    tax_ids = [t.get("id") for t in taxonomy]
    if set(tax_ids) != SIGNAL_TYPES or len(tax_ids) != len(SIGNAL_TYPES):
        errors.append(
            f"signal taxonomy incomplete: missing {sorted(SIGNAL_TYPES - set(tax_ids))} "
            f"extra {sorted(set(tax_ids) - SIGNAL_TYPES)}")
    for entry in taxonomy:
        tid = entry.get("id", "<missing signal id>")
        missing = TAXONOMY_REQUIRED_FIELDS - set(entry)
        if missing:
            errors.append(f"signal {tid}: missing fields {sorted(missing)}")
            continue
        if not set(entry["forecast_horizons_months"]) <= FORECAST_MONTHS:
            errors.append(f"signal {tid}: bad forecast horizons")
        if not entry["forecast_horizons_months"]:
            errors.append(f"signal {tid}: no forecast horizon")
        bad = set(entry["sectors"]) - sectors
        if bad:
            errors.append(f"signal {tid}: unknown sectors {sorted(bad)}")
        for field in ("label", "description", "source_family",
                      "update_cadence", "freshness_rule"):
            if not str(entry[field]).strip():
                errors.append(f"signal {tid}: empty {field}")
    # Fresh-this-month panel: dated, sourced, labelled, newest first, honest coverage.
    fresh = records.get("fresh_this_month", {})
    month = fresh.get("month", "")
    if len(month) != 7 or month[4] != "-":
        errors.append("fresh_this_month: month must be YYYY-MM")
    if not fresh.get("coverage_label", "").strip():
        errors.append("fresh_this_month: coverage_label required (honest coverage)")
    if not fresh.get("rollover_rule", "").strip():
        errors.append("fresh_this_month: rollover_rule required")
    record_ids = {r.get("id") for r in records.get("records", [])}
    fresh_dates = []
    for item in fresh.get("items", []):
        fid = item.get("id", "<missing fresh id>")
        missing = FRESH_REQUIRED_FIELDS - set(item)
        if missing:
            errors.append(f"fresh {fid}: missing fields {sorted(missing)}")
            continue
        fresh_dates.append(item["date"])
        if not item["date"].startswith(month + "-"):
            errors.append(f"fresh {fid}: date {item['date']} not in fresh month {month}")
        if item["claim_type"] not in FRESH_CLAIM_TYPES:
            errors.append(f"fresh {fid}: claim_type must be fact/official_claim/report")
        if item["signal_type"] not in SIGNAL_TYPES:
            errors.append(f"fresh {fid}: unknown signal_type {item['signal_type']!r}")
        if item["source_id"] not in source_ids:
            errors.append(f"fresh {fid}: unsourced or unknown source_id {item['source_id']!r}")
        if not item["checked_date"] or len(item["checked_date"]) != 10:
            errors.append(f"fresh {fid}: checked_date required YYYY-MM-DD")
        if not isinstance(item["fast_effect"], bool):
            errors.append(f"fresh {fid}: fast_effect must be true or false")
        if item.get("record_id") and item["record_id"] not in record_ids:
            errors.append(f"fresh {fid}: record_id not in timeline records")
        bad = set(item["sectors"]) - sectors
        if bad:
            errors.append(f"fresh {fid}: unknown sectors {sorted(bad)}")
        if not item["actor"].strip() or not item["title"].strip():
            errors.append(f"fresh {fid}: empty actor or title")
    if fresh_dates != sorted(fresh_dates, reverse=True):
        errors.append("fresh_this_month: items must be newest first")
    # Open checker: every answer/change/effect line carries a claim ID.
    checker = records.get("open_checker", {})
    claim_lines = checker.get("claim_lines", [])
    if not claim_lines:
        errors.append("open_checker: no claim lines")
    if checker.get("reading_levels") != ["simple", "standard", "deep"]:
        errors.append("open_checker: reading levels must be simple/standard/deep")
    if checker.get("default_reading_levels") != ["simple", "standard"]:
        errors.append("open_checker: default reading levels must be "
                      "simple+standard shown together (Keyur's decision)")
    if checker.get("deep_available") is not True:
        errors.append("open_checker: deep level must remain available")
    # KP26 tech map: complete, honest status, never claimed beyond evidence.
    tech = records.get("kp26_tech", [])
    tech_ids = [t.get("id") for t in tech]
    if set(tech_ids) != TECH_IDS or len(tech_ids) != len(TECH_IDS):
        errors.append(f"kp26_tech incomplete: missing "
                      f"{sorted(TECH_IDS - set(tech_ids))} "
                      f"extra {sorted(set(tech_ids) - TECH_IDS)}")
    for entry in tech:
        tid = entry.get("id", "<missing tech id>")
        if entry.get("status") not in TECH_STATUSES:
            errors.append(f"kp26_tech {tid}: status must be "
                          "integrated/designed/candidate")
        for field in ("name", "role", "evidence", "next_test"):
            if not str(entry.get(field, "")).strip():
                errors.append(f"kp26_tech {tid}: empty {field}")
        if entry.get("status") == "integrated" and "not tested" not in \
                entry.get("evidence", "") and "run" not in \
                entry.get("evidence", ""):
            errors.append(f"kp26_tech {tid}: integrated needs run evidence "
                          "or an explicit not-tested label")
    claim_ids = set()
    hedges = ("say", "says", "said", "report", "may", "unknown", "according",
              "officials", "government")
    for line in claim_lines:
        cid = line.get("id", "<missing claim id>")
        if cid in claim_ids or not re.fullmatch(r"claim_[a-z0-9_]+", cid or ""):
            errors.append(f"claim {cid}: duplicate or bad claim id")
        claim_ids.add(cid)
        for field in ("text", "claim_type", "record_ids", "source_ids", "date",
                      "checked_date", "reasoning_chain", "reading_levels"):
            if not line.get(field):
                errors.append(f"claim {cid}: missing {field}")
        if line.get("claim_type") not in CLAIM_TYPES:
            errors.append(f"claim {cid}: bad claim_type")
        for rid in line.get("record_ids", []):
            if rid not in record_ids:
                errors.append(f"claim {cid}: unknown record {rid}")
        for sid in line.get("source_ids", []):
            if sid not in source_ids:
                errors.append(f"claim {cid}: unsourced {sid}")
        levels = line.get("reading_levels", {})
        if set(levels) != {"simple", "standard", "deep"} or not all(
                str(v).strip() for v in levels.values()):
            errors.append(f"claim {cid}: reading levels incomplete")
        else:
            simple = levels["simple"].lower()
            if line.get("claim_type") != "fact" and not any(
                    h in simple for h in hedges):
                errors.append(
                    f"claim {cid}: simple level drops attribution/hedge "
                    "(simplification must never strengthen a claim)")
            simple_numbers = set(re.findall(r"\d+(?:,\d+)*", levels["simple"]))
            standard_numbers = set(re.findall(r"\d+(?:,\d+)*", levels["standard"]))
            if not simple_numbers <= standard_numbers:
                errors.append(f"claim {cid}: simple level adds new numbers")
    # Answer surfaces must reference claim IDs, never free-floating lines.
    deep = records.get("deep_example", {})
    for cid in deep.get("clear_answer_claim_ids", []):
        if cid not in claim_ids:
            errors.append(f"clear answer: unknown claim id {cid}")
    if not deep.get("clear_answer_claim_ids"):
        errors.append("clear answer: no claim ids (refused)")
    for change in deep.get("what_changed", []):
        if change.get("claim_id") not in claim_ids:
            errors.append("what_changed line without valid claim id (refused)")
    for chain in records.get("effect_chains", []):
        for step in chain.get("steps", []):
            if step.get("claim_id") not in claim_ids:
                errors.append("effect line without valid claim id (refused)")
    for item in fresh.get("items", []):
        if item.get("claim_id") not in claim_ids:
            errors.append("fresh item without valid claim id (refused)")
    # Language engine honesty.
    lang = records.get("language_engine", {})
    native = lang.get("native_check", {})
    if native.get("author_checked") != ["Gujarati", "Hindi", "English"]:
        errors.append("language_engine: author-checked languages must be "
                      "Gujarati/Hindi/English only")
    if "not native-validated" not in native.get("others_label", ""):
        errors.append("language_engine: others must be labelled "
                      "not native-validated")
    if not lang.get("glossary") or not lang.get("language_map"):
        errors.append("language_engine: glossary and language_map required")
    # Completeness: everything, not only biggest. Counts must reconcile;
    # ranking may sort, never hide (no top-N ledger).
    audit = records.get("completeness_audit", {})
    if "never hide" not in audit.get("principle", ""):
        errors.append("completeness_audit: principle must state ranking may sort, never hide")
    if "not literal global completeness" not in audit.get("coverage_statement", ""):
        errors.append("completeness_audit: coverage must not claim literal global completeness")
    if "secret" not in audit.get("coverage_statement", "").lower():
        errors.append("completeness_audit: secret/unpublished must be labelled unknown")
    checked_sources = audit.get("sources_checked", [])
    if {c.get("source_id") for c in checked_sources} != source_ids:
        errors.append("completeness_audit: sources_checked must list every registered source")
    for entry in checked_sources:
        if len(str(entry.get("checked_date", ""))) != 10:
            errors.append("completeness_audit: source checked_date required")
    from collections import Counter
    all_records = records.get("records", [])
    kinds = Counter(r.get("ledger_kind") for r in all_records)
    counts = audit.get("counts", {})
    expected_counts = {
        "records_loaded": len(all_records),
        "decisions_loaded": kinds.get("decision", 0),
        "events_loaded": kinds.get("event", 0),
        "context_loaded": kinds.get("context", 0),
        "gaps_loaded": kinds.get("gap", 0),
        "fresh_items_loaded": len(fresh.get("items", [])),
    }
    for key, expected in expected_counts.items():
        if counts.get(key) != expected:
            errors.append(f"completeness_audit: counts.{key}={counts.get(key)} != {expected}")
    if sum(kinds.values()) != len(all_records):
        errors.append("completeness_audit: ledger kinds do not cover every record")
    rejected = audit.get("rejected", [])
    rejected_counted = 0
    for item in rejected:
        if not str(item.get("reason", "")).strip() or not str(item.get("description", "")).strip():
            errors.append("completeness_audit: rejected items need description and reason")
        if item.get("count") is None:
            if not str(item.get("count_note", "")).strip():
                errors.append("completeness_audit: uncounted rejection needs count_note")
        elif isinstance(item.get("count"), int) and item["count"] >= 0:
            rejected_counted += item["count"]
        else:
            errors.append("completeness_audit: rejected count must be null or >= 0")
    if counts.get("rejected_counted") != rejected_counted:
        errors.append("completeness_audit: rejected_counted does not reconcile")
    if counts.get("decisions_found") != counts.get("decisions_loaded", -1) + rejected_counted:
        errors.append("completeness_audit: decisions_found != decisions_loaded + rejected_counted")
    if counts.get("by_label") != dict(sorted(Counter(
            r.get("claim_type") for r in all_records).items())):
        errors.append("completeness_audit: by_label counts do not reconcile")
    if counts.get("by_sector") != dict(sorted(Counter(
            s for r in all_records for s in r.get("sectors", [])).items())):
        errors.append("completeness_audit: by_sector counts do not reconcile")
    if not audit.get("unchecked_sources"):
        errors.append("completeness_audit: unchecked_sources must be listed")
    for item in audit.get("unchecked_sources", []):
        if not all(str(item.get(f, "")).strip() for f in ("name", "status", "note")):
            errors.append("completeness_audit: unchecked source needs name/status/note")
    if "top-N" not in audit.get("ranking_rule", ""):
        errors.append("completeness_audit: ranking_rule must forbid top-N hiding")
    # Decision universe: every single decision, tier by tier. Completeness
    # % only where the denominator is known; otherwise unknown (null).
    universe = records.get("decision_universe", {})
    if "each and every single decision" not in universe.get("principle", "").lower():
        errors.append("decision_universe: principle must state each and "
                      "every single decision")
    tiers = universe.get("tiers", [])
    if {t.get("id") for t in tiers} != {
            "global_bodies", "national_governments", "subnational",
            "institutional"}:
        errors.append("decision_universe: tiers must be global_bodies, "
                      "national_governments, subnational, institutional")
    for tier in tiers:
        tid = tier.get("id", "<missing tier>")
        for field in ("name", "scope", "denominator_definition",
                      "coverage_note"):
            if not str(tier.get(field, "")).strip():
                errors.append(f"decision_universe {tid}: empty {field}")
        if not tier.get("coverage_audit_fields"):
            errors.append(f"decision_universe {tid}: coverage audit "
                          "fields required")
        if tier.get("denominator_known"):
            denom = tier.get("denominator")
            if not isinstance(denom, int) or denom <= 0:
                errors.append(f"decision_universe {tid}: known denominator "
                              "must be a positive count")
            elif tier.get("completeness_pct") != round(
                    100 * tier.get("loaded_decisions", 0) / denom, 2):
                errors.append(f"decision_universe {tid}: completeness % "
                              "does not reconcile")
        elif tier.get("completeness_pct") is not None or \
                tier.get("denominator") is not None:
            errors.append(f"decision_universe {tid}: unknown denominator "
                          "must stay unknown (null), no invented %")
    for known in universe.get("known_denominators", []):
        if known.get("completeness_pct") != round(
                100 * known.get("numerator", 0)
                / max(known.get("denominator", 1), 1), 2):
            errors.append(f"decision_universe known_denominators "
                          f"{known.get('id')}: % does not reconcile")
    # Information multiverse: five universes, labels never mix.
    mv = records.get("information_multiverse", {})
    if mv.get("interpretation_status") not in (
            "to_confirm_with_keyur", "approved_by_keyur_2026_12_28"):
        errors.append("information_multiverse: interpretation status "
                      "must be labelled")
    universes = {u.get("id"): u for u in mv.get("universes", [])}
    if set(universes) != {"past_origins", "reality_now",
                          "fresh_this_month", "forecast_futures",
                          "counterfactual_what_if"}:
        errors.append("information_multiverse: exactly five universes "
                      "required")
    def _universe_ok(owner, universe, claim_type):
        if universe not in universes:
            errors.append(f"{owner}: bad universe {universe!r}")
            return
        allowed = universes[universe].get("claim_types_allowed", [])
        if claim_type not in allowed:
            errors.append(f"{owner}: claim_type {claim_type} not allowed "
                          f"in universe {universe} (mixing refused)")
        if universe in ("past_origins", "reality_now",
                        "fresh_this_month") and claim_type in (
                "forecast", "counterfactual"):
            errors.append(f"{owner}: forecast/counterfactual mixed into "
                          f"{universe} (refused)")
    for rec in records.get("records", []):
        _universe_ok(rec.get("id"), rec.get("universe"),
                     rec.get("claim_type"))
    for line in claim_lines:
        _universe_ok(line.get("id"), line.get("universe"),
                     line.get("claim_type"))
    for item in fresh.get("items", []):
        if item.get("universe") != "fresh_this_month":
            errors.append("fresh item universe must be fresh_this_month")
    if records.get("forecast_format_demo", {}).get("universe") != \
            "forecast_futures":
        errors.append("forecast demo universe must be forecast_futures")
    views = {v.get("id"): v for v in mv.get("empirical_views", [])}
    if set(views) != {"disagreement", "unknowns",
                      "promises_vs_evidence", "scored_outcomes"}:
        errors.append("information_multiverse: empirical views must be "
                      "disagreement/unknowns/promises_vs_evidence/"
                      "scored_outcomes (no decoration universes)")
    expected_view_counts = {
        "disagreement": len(records.get("deep_example", {})
                            .get("disagreements", [])),
        "unknowns": len(records.get("deep_example", {})
                        .get("unknowns", [])),
        "promises_vs_evidence": len(records.get("promise_tracker", [])),
        "scored_outcomes": 0,
    }
    for vid, view in views.items():
        if view.get("count") != expected_view_counts.get(vid):
            errors.append(f"empirical view {vid}: count does not "
                          "reconcile with records")
        for field in ("name", "simple", "standard", "membership_rule"):
            if not str(view.get(field, "")).strip():
                errors.append(f"empirical view {vid}: empty {field} "
                              "(simple+standard wording required)")
    roles = mv.get("forecast_engine_roles", [])
    if {x.get("engine_id") for x in roles} != TECH_IDS:
        errors.append("information_multiverse: forecast must reference "
                      "all KP26 engines by role")
    demo = records.get("forecast_format_demo", {})
    if "NOT A FORECAST" not in demo.get("label", ""):
        errors.append("forecast demo is not labelled NOT A FORECAST")
    for horizon in demo.get("horizons", []):
        if horizon.get("probability") is not None:
            errors.append(
                f"demo horizon {horizon.get('months')}m carries a probability; "
                "a real forecast needs Keyur's approval and a registered seal")
        if not horizon.get("falsifier"):
            errors.append(f"demo horizon {horizon.get('months')}m has no falsifier")
    if {h["months"] for h in demo.get("horizons", [])} != {3, 6, 12, 24, 36, 48, 60}:
        errors.append("forecast demo must cover exactly 3,6,12,24,36,48,60 months")
    for country in countries.get("countries", []):
        if country.get("claim_type") not in CLAIM_TYPES:
            errors.append(f"country {country.get('code_alpha2')}: unlabelled")
        if country.get("source_id") not in source_ids:
            errors.append(f"country {country.get('code_alpha2')}: unsourced")
    continents = {c["continent_primary"] for c in countries.get("countries", [])}
    if len(continents) != 7 or "Unknown" in continents:
        errors.append(f"continent frame incomplete: {sorted(continents)}")
    return errors


REGISTRY_REQUIRED_FIELDS = {
    "id", "name", "category", "scope", "sectors", "access_type", "licence",
    "licence_status", "cadence", "monthly_role", "checked_date",
    "ingestion_gate",
}


def validate_registry(registry: dict) -> list:
    """Source-registry honesty: schema, licence gate, count reconciliation.

    Seed counts are source families, never endpoints. Estimates must carry
    their maths and assumptions; a verified 10k/100k claim is refused.
    """
    errors = []
    entries = registry.get("entries", [])
    if registry.get("seed_count") != len(entries):
        errors.append("source_registry: seed_count does not reconcile")
    ids = [e.get("id") for e in entries]
    if len(ids) != len(set(ids)):
        errors.append("source_registry: duplicate entry ids")
    from collections import Counter
    if registry.get("counts_by_licence_status") != dict(
            Counter(e.get("licence_status") for e in entries)):
        errors.append("source_registry: licence-status counts do not reconcile")
    if registry.get("counts_by_category") != dict(
            Counter(e.get("category") for e in entries)):
        errors.append("source_registry: category counts do not reconcile")
    for e in entries:
        missing = REGISTRY_REQUIRED_FIELDS - set(e)
        if missing:
            errors.append(f"source_registry {e.get('id')}: missing {sorted(missing)}")
        if e.get("licence_status") not in {"verified", "to_verify"}:
            errors.append(f"source_registry {e.get('id')}: bad licence_status")
        gate = ("licence_verified" if e.get("licence_status") == "verified"
                else "licence_to_verify_before_ingestion")
        if e.get("ingestion_gate") != gate:
            errors.append(f"source_registry {e.get('id')}: licence gate mismatch")
        if not str(e.get("licence", "")).strip():
            errors.append(f"source_registry {e.get('id')}: empty licence")
    cm = registry.get("counting_model", {})
    if cm.get("core_endpoints_estimate") != (
            cm.get("frame_entries", 0) * cm.get("per_country_core_types", 0)):
        errors.append("source_registry: core endpoint maths does not reconcile")
    scenario = cm.get("scenario_assumptions", {})
    expected = (cm.get("core_endpoints_estimate", 0)
                + scenario.get("extra_agencies_endpoints", 0)
                + scenario.get("city_feeds", 0)
                + scenario.get("university_feeds", 0)
                + scenario.get("subnational_feeds", 0))
    if cm.get("scenario_total_endpoints_estimate") != expected:
        errors.append("source_registry: scenario endpoint maths does not reconcile")
    if "never" not in cm.get("honesty", ""):
        errors.append("source_registry: counting honesty statement missing")
    if len(entries) >= 10000:
        errors.append("source_registry: seed families must not claim 10k verified")
    return errors


def validate_storage(storage: dict, root: Path = ROOT) -> list:
    """Storage honesty: measured numbers recompute; projections reconcile;
    no 10,000x claim for real records unless measured on them."""
    import gzip as _gzip
    errors = []
    # Binary evidence container is declared not on GitHub (like bulk
    # binaries; snapshot pushes are UTF-8 only). Absent in CI is
    # declared, not an error; present anywhere it must hash-match.
    declared_absent = {"snapshots/2026-12/records.json.kp26"}
    for rel, m in storage.get("files", {}).items():
        path = root / rel
        if not path.exists():
            if rel in declared_absent:
                continue
            errors.append(f"storage: measured file missing {rel}")
            continue
        data = path.read_bytes()
        if m.get("raw_bytes") != len(data):
            errors.append(f"storage: {rel} raw_bytes "
                          f"{m.get('raw_bytes')} != measured {len(data)}")
        if m.get("self_referential"):
            if m.get("sha256") is not None:
                errors.append(f"storage: {rel} self-referential sha256 "
                              "must be null (cannot contain its own hash)")
        elif m.get("sha256") != hashlib.sha256(data).hexdigest():
            errors.append(f"storage: {rel} sha256 does not reconcile")
        if m.get("self_referential"):
            if m.get("gzip9_bytes") is not None or \
                    m.get("brotli11_bytes") is not None:
                errors.append(f"storage: {rel} self-referential "
                              "compressed sizes must be null")
        else:
            if m.get("gzip9_bytes") != len(_gzip.compress(data, 9, mtime=0)):
                errors.append(f"storage: {rel} gzip9_bytes does not "
                              "reconcile")
            try:
                import brotli as _brotli
                if m.get("brotli11_bytes") != len(
                        _brotli.compress(data, quality=11)):
                    errors.append(f"storage: {rel} brotli11_bytes does "
                                  "not reconcile")
            except ImportError:
                pass
        if m.get("restore_hash_match") is not True:
            errors.append(f"storage: {rel} restore hash gate not passed")
    per = storage.get("per_record", {})
    records_doc = load_json(root / "data" / "records.json")
    decisions = [r for r in records_doc["records"]
                 if r["ledger_kind"] == "decision"]
    if per.get("decision_records") != len(decisions):
        errors.append("storage: decision_records does not reconcile")
    sizes = [len(json.dumps(r, separators=(",", ":"),
                             ensure_ascii=False).encode("utf-8"))
             for r in decisions]
    if sizes and per.get("compact_avg_bytes") != round(
            sum(sizes) / len(sizes), 2):
        errors.append("storage: compact_avg_bytes does not reconcile")
    brotli_per = (per.get("structured_array", {}).get("brotli11_bytes", 0)
                  / max(len(decisions), 1))
    columnar_per = (per.get("columnar_recipe_residual", {})
                    .get("brotli11_bytes", 0) / max(len(decisions), 1))
    for row in storage.get("projections", []):
        n = row.get("decision_records", 0)
        if row.get("raw_compact_bytes") != round(
                n * per.get("compact_avg_bytes", 0)):
            errors.append(f"storage: projection {n} raw maths wrong")
        if row.get("brotli_bytes") != round(n * brotli_per):
            errors.append(f"storage: projection {n} brotli maths wrong")
        if row.get("columnar_brotli_bytes") != round(n * columnar_per):
            errors.append(f"storage: projection {n} columnar maths wrong")
    if "Projection, not measurement" not in \
            storage.get("projection_assumptions", ""):
        errors.append("storage: projections must be labelled projection")
    for cls in storage.get("text_classes", []):
        ratio = cls.get("brotli11_ratio", cls.get("recipe_ratio", 0))
        if cls.get("kind") == "real" and ratio and ratio >= 10000:
            errors.append(f"storage: real text class {cls.get('id')} "
                          "claims 10,000x; refused unless measured")
        if cls.get("restore_hash_match") is not True:
            errors.append(f"storage: text class {cls.get('id')} restore "
                          "hash gate not passed")
        if "brotli11_bytes" in cls and cls["brotli11_bytes"]:
            if cls.get("brotli11_ratio") != round(
                    cls["raw_bytes"] / cls["brotli11_bytes"], 3):
                errors.append(f"storage: text class {cls.get('id')} "
                              "ratio maths wrong")
    if "Never claim 10,000x for real records" not in \
            storage.get("ten_thousand_x", ""):
        errors.append("storage: 10,000x honesty statement missing")
    ca = storage.get("content_addressed", {})
    if ca.get("status") != "designed_vidya_not_run":
        errors.append("storage: Vidya chunk store must stay labelled "
                      "designed_vidya_not_run until actually run")
    sc = ca.get("string_chunks", {})
    if sc:
        if sc.get("duplicate_chunks") != sc.get("total_chunks", 0) - \
                sc.get("unique_chunks", 0):
            errors.append("storage: chunk duplicate maths wrong")
        if sc.get("total_bytes") and sc.get("dedupe_saving_pct") != round(
                100 * (1 - sc["unique_bytes"] / sc["total_bytes"]), 2):
            errors.append("storage: dedupe saving maths wrong")
        if sc.get("hash_index_binary_bytes") != \
                sc.get("unique_chunks", 0) * 32:
            errors.append("storage: hash index maths wrong")
        if not re.fullmatch(r"[0-9a-f]{64}", sc.get("merkle_root", "")):
            errors.append("storage: chunk Merkle root missing")
    if "not storage itself" not in " ".join(ca.get("design", [])):
        errors.append("storage: hash = address+proof honesty missing")
    shrink = storage.get("shrink_local_test", {})
    if shrink.get("container_bytes"):
        if shrink.get("restore_hash_match") is not True:
            errors.append("storage: Shrink restore hash gate not passed")
        if shrink.get("container_ratio") != round(
                shrink["original_bytes"] / shrink["container_bytes"], 3):
            errors.append("storage: Shrink container ratio maths wrong")
    return errors


def validate_indicators(ind: dict) -> list:
    """First ingestion batch honesty: licence gate, attribution, missingness
    reconciliation, correlation labels (never causation), r recomputation."""
    import math as _math
    errors = []
    if ind.get("registry_source_id") != "world_bank_wdi":
        errors.append("indicators: registry_source_id must be world_bank_wdi")
    if ind.get("status") != "exploratory_ingested":
        errors.append("indicators: status must be exploratory_ingested")
    entities = ind.get("entities", {})
    y0, y1 = (ind.get("year_range") or [None, None])
    by_code = {}
    for i in ind.get("indicators", []):
        by_code[i.get("code")] = i
        for field in ("code", "name", "licence", "attribution", "api_url",
                      "api_last_updated", "source_organisation"):
            if not str(i.get(field, "")).strip():
                errors.append(f"indicators {i.get('code')}: missing {field}")
        if "CC BY" not in i.get("licence", ""):
            errors.append(f"indicators {i.get('code')}: licence not CC BY")
        org = i.get("source_organisation", "")
        if not ("World Bank" in org or "Country official statistics" in org):
            errors.append(f"indicators {i.get('code')}: third-party source "
                          "not licence-verified for this batch")
        for iso in entities:
            vals = i.get("values", {}).get(iso, {})
            missing = [y for y in range(y0, y1 + 1) if str(y) not in vals]
            if i.get("missing_years", {}).get(iso) != missing:
                errors.append(f"indicators {i.get('code')} {iso}: "
                              "missing_years do not reconcile")
            latest = i.get("latest", {}).get(iso)
            if vals:
                y = max(int(k) for k in vals)
                if latest != {"year": y, "value": vals[str(y)]}:
                    errors.append(f"indicators {i.get('code')} {iso}: "
                                  "latest does not reconcile")
    for c in ind.get("correlations", []):
        if c.get("label") != "correlation_not_causation":
            errors.append("indicators: correlation label must be "
                          "correlation_not_causation")
        a, b = by_code.get(c.get("series_a")), by_code.get(c.get("series_b"))
        if not a or not b:
            errors.append("indicators: correlation series unknown")
            continue
        va = {int(y): v for y, v in a["values"][c["entity"]].items()}
        vb = {int(y): v for y, v in b["values"][c["entity"]].items()}
        years = sorted(set(va) & set(vb))
        if c.get("n_years") != len(years):
            errors.append("indicators: correlation n does not reconcile")
        if years and c.get("period") != [years[0], years[-1]]:
            errors.append("indicators: correlation period does not reconcile")
        if len(years) >= 3:
            xs, ys = [va[y] for y in years], [vb[y] for y in years]
            mx, my = sum(xs)/len(xs), sum(ys)/len(ys)
            den = _math.sqrt(sum((x-mx)**2 for x in xs) *
                             sum((y-my)**2 for y in ys))
            r = (sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / den
                 if den else None)
            if r is None or abs(round(r, 4) - c.get("pearson_r", 999)) > 1e-9:
                errors.append("indicators: correlation r does not recompute")
    return errors


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def rollover_fresh(records: dict, current_month: str) -> dict:
    """Expire last month's fresh panel into the timeline.

    Fresh items already live as dated timeline records (record_id). When the
    month turns, the panel clears and starts empty for the new month; nothing
    is carried forward as fresh. Returns a new records dict; input untouched.
    """
    import copy
    out = copy.deepcopy(records)
    fresh = out.get("fresh_this_month", {})
    if fresh.get("month") and fresh["month"] < current_month:
        fresh["rolled_over_from"] = fresh["month"]
        fresh["rolled_over_items"] = [i["id"] for i in fresh.get("items", [])]
        fresh["month"] = current_month
        fresh["items"] = []
        fresh["coverage_label"] = (
            "New month: no fresh items checked yet. Fresh status unknown "
            "until sourced items are loaded.")
        audit = out.get("completeness_audit", {})
        if audit.get("counts") is not None:
            audit["counts"]["fresh_items_loaded"] = 0
        if audit.get("checked_scope") is not None:
            audit["checked_scope"]["fresh_month"] = current_month
    return out


def demo_seal(records: dict) -> str:
    canonical = json.dumps(records["forecast_format_demo"], sort_keys=True,
                           ensure_ascii=False).encode("utf-8")
    return sha256_bytes(canonical)


def seal(month: str) -> Path:
    records = load_json(ROOT / "data" / "records.json")
    countries = load_json(ROOT / "data" / "countries.json")
    errors = validate(records, countries)
    registry_path = ROOT / "data" / "source_registry.json"
    if registry_path.exists():
        errors += validate_registry(load_json(registry_path))
    storage_path = ROOT / "data" / "storage.json"
    if storage_path.exists():
        errors += validate_storage(load_json(storage_path))
    ind_path = ROOT / "data" / "indicators.json"
    if ind_path.exists():
        errors += validate_indicators(load_json(ind_path))
    if errors:
        raise SystemExit("REFUSED TO SEAL:\n" + "\n".join(errors))
    manifest = {"month": month, "project": "KP26 World Ledger",
                "author": "KEYUR SHAILESHKUMAR PATEL", "files": {}}
    for rel in SEAL_FILES:
        path = ROOT / rel
        manifest["files"][rel] = sha256_bytes(path.read_bytes())
    manifest["forecast_demo_sha256"] = demo_seal(records)
    # Forecast seal recompute-verify (never trust the stored string).
    if demo_seal(load_json(ROOT / "data" / "records.json")) != \
            manifest["forecast_demo_sha256"]:
        raise SystemExit("REFUSED TO SEAL: forecast seal does not recompute")
    # Hash-bind every bulk staging manifest via bulk_index, verified
    # against the file on disk.
    bulk_index = load_json(ROOT / "data" / "bulk_index.json")
    manifest["bulk_manifests"] = {}
    for e in bulk_index.get("entries", []):
        if "manifest" in e["path"]:
            actual = sha256_bytes((ROOT / e["path"]).read_bytes())
            if actual != e["sha256"]:
                raise SystemExit(
                    f"REFUSED TO SEAL: bulk manifest hash mismatch {e['path']}")
            manifest["bulk_manifests"][e["path"]] = actual
    manifest["bulk_index_total_files"] = bulk_index.get("total_files")
    manifest["bulk_index_total_bytes"] = bulk_index.get("total_bytes")
    # Hash-chain to the previous release manifest, if any (unsigned
    # unless the author supplies a key out-of-band; see ledger_ops).
    prev = sorted((ROOT / "snapshots").glob("*/MANIFEST.json"))
    prev = [p for p in prev if p.parent.name != month]
    manifest["previous_manifest_sha256"] = (
        load_json(prev[-1]).get("manifest_sha256") if prev else None)
    manifest["signature_status"] = "unsigned_hash_chained_only"
    manifest["manifest_sha256"] = sha256_bytes(json.dumps(
        {k: v for k, v in manifest.items() if k != "manifest_sha256"},
        sort_keys=True).encode("utf-8"))
    out_dir = ROOT / "snapshots" / month
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "MANIFEST.json"
    text = json.dumps(manifest, indent=2) + "\n"
    if out.exists() and out.read_text(encoding="utf-8") != text:
        raise SystemExit(
            f"REFUSED TO SEAL: {out} already sealed with different "
            "contents (snapshot immutability; seal a new month or "
            "record a superseding revision, never overwrite)")
    out.write_text(text, encoding="utf-8")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--seal", metavar="YYYY-MM")
    parser.add_argument("--demo-seal", action="store_true")
    args = parser.parse_args(argv)
    records = load_json(ROOT / "data" / "records.json")
    countries = load_json(ROOT / "data" / "countries.json")
    if args.demo_seal:
        print(demo_seal(records))
        return 0
    if args.seal:
        out = seal(args.seal)
        print(f"sealed {out.relative_to(ROOT)}")
        print(load_json(out)["manifest_sha256"])
        return 0
    errors = validate(records, countries)
    registry = load_json(ROOT / "data" / "source_registry.json")
    errors += validate_registry(registry)
    storage = load_json(ROOT / "data" / "storage.json")
    errors += validate_storage(storage)
    ind_path = ROOT / "data" / "indicators.json"
    indicators = load_json(ind_path) if ind_path.exists() else {}
    if indicators:
        errors += validate_indicators(indicators)
    ci_path = ROOT / "data" / "country_index.json"
    if ci_path.exists():
        sys.path.insert(0, str(ROOT / "src"))
        from world_ledger.countries import validate_country_index
        errors += validate_country_index(load_json(ci_path))
    if errors:
        print("INVALID:")
        for error in errors:
            print(" -", error)
        return 1
    print(f"VALID records={len(records['records'])} "
          f"countries={len(countries['countries'])} "
          f"sources={len(records['sources'])} "
          f"signals={len(records.get('signal_taxonomy', []))} "
          f"fresh={len(records.get('fresh_this_month', {}).get('items', []))} "
          f"claims={len(records.get('open_checker', {}).get('claim_lines', []))} "
          f"decisions={records.get('completeness_audit', {}).get('counts', {}).get('decisions_loaded')} "
          f"registry_families={registry['seed_count']} "
          f"licence_verified={registry['counts_by_licence_status'].get('verified', 0)} "
          f"to_verify={registry['counts_by_licence_status'].get('to_verify', 0)} "
          f"storage_files={len(storage.get('files', {}))} "
          f"avg_decision_bytes={storage.get('per_record', {}).get('compact_avg_bytes')} "
          f"indicators={len(indicators.get('indicators', []))} "
          f"correlations={len(indicators.get('correlations', []))} "
          f"country_index={len(load_json(ci_path)['countries']) if ci_path.exists() else 0} "
          f"special_focus=India")
    return 0


if __name__ == "__main__":
    sys.exit(main())
