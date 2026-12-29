# KP26 World Ledger: tests for labelling, schema and sealing rules.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from monthly_update import SIGNAL_TYPES, demo_seal, load_json, rollover_fresh, validate, validate_indicators, validate_registry, validate_storage  # noqa: E402


class TestGlobalUncertainty(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = load_json(ROOT / "data" / "records.json")
        cls.countries = load_json(ROOT / "data" / "countries.json")
        cls.registry = load_json(ROOT / "data" / "source_registry.json")
        cls.storage = load_json(ROOT / "data" / "storage.json")
        cls.indicators = load_json(ROOT / "data" / "indicators.json")

    def test_canonical_data_valid(self):
        self.assertEqual(validate(self.records, self.countries), [])

    def test_country_frame_seven_continents(self):
        continents = {c["continent_primary"] for c in self.countries["countries"]}
        self.assertEqual(len(continents), 7)
        self.assertGreaterEqual(len(self.countries["countries"]), 240)
        codes = {c["code_alpha2"] for c in self.countries["countries"]}
        self.assertTrue({"IN", "PK"} <= codes)

    def test_unsourced_record_refused(self):
        bad = copy.deepcopy(self.records)
        bad["records"][0]["source_id"] = "no_such_source"
        self.assertTrue(any("unsourced" in e for e in validate(bad, self.countries)))

    def test_unlabelled_record_refused(self):
        bad = copy.deepcopy(self.records)
        bad["records"][0]["claim_type"] = "certain"
        self.assertTrue(any("claim_type" in e for e in validate(bad, self.countries)))

    def test_demo_probability_refused(self):
        bad = copy.deepcopy(self.records)
        bad["forecast_format_demo"]["horizons"][0]["probability"] = 0.5
        self.assertTrue(any("probability" in e for e in validate(bad, self.countries)))

    def test_forecast_horizons_include_short(self):
        months = {h["months"] for h in self.records["forecast_format_demo"]["horizons"]}
        self.assertEqual(months, {3, 6, 12, 24, 36, 48, 60})
        short = [h for h in self.records["forecast_format_demo"]["horizons"]
                 if h["months"] in (3, 6)]
        self.assertTrue(all(h["fast_effect_flag"] for h in short))

    def test_demo_seal_deterministic(self):
        self.assertEqual(demo_seal(self.records), demo_seal(copy.deepcopy(self.records)))
        self.assertRegex(demo_seal(self.records), r"^[0-9a-f]{64}$")

    def test_app_data_in_sync(self):
        text = (ROOT / "app" / "data.js").read_text(encoding="utf-8")
        payload = json.loads(text.split("window.KP26_DATA = ", 1)[1].rstrip().rstrip(";"))
        self.assertEqual(payload["forecast_demo_sha256"], demo_seal(self.records))
        self.assertEqual(len(payload["countries"]), len(self.countries["countries"]))
        self.assertEqual(payload["records"]["records"], self.records["records"])
        self.assertEqual(payload["records"]["fresh_this_month"],
                         self.records["fresh_this_month"])
        self.assertEqual(payload["records"]["signal_taxonomy"],
                         self.records["signal_taxonomy"])
        self.assertEqual(payload["records"]["open_checker"],
                         self.records["open_checker"])
        self.assertEqual(payload["records"]["completeness_audit"],
                         self.records["completeness_audit"])
        self.assertRegex(payload["snapshot_manifest_sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(payload["storage"], self.storage)
        self.assertEqual(payload["records"]["decision_universe"],
                         self.records["decision_universe"])

    def test_no_live_or_perfect_claim_in_app(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8").lower()
        import re
        version = re.search(r'^version = "([^"]+)"',
                            (ROOT / "pyproject.toml").read_text(
                                encoding="utf-8"), re.M).group(1)
        self.assertIn(f"public v{version}", html)
        self.assertNotIn("private", html)
        self.assertNotIn("live feed</", html.replace("not a live feed", ""))

    def test_schema_files_parse(self):
        for name in ("record.schema.json", "forecast.schema.json",
                     "fresh_signal.schema.json",
                     "claim_line.schema.json"):
            schema = load_json(ROOT / "schema" / name)
            self.assertIn("required", schema)

    def test_snapshot_manifest_hashes_match(self):
        # Latest seal must match current files; older seals are
        # immutable history (digest recomputes, files may have moved
        # on under a superseding seal - never overwritten).
        manifests = sorted((ROOT / "snapshots").glob("*/MANIFEST.json"))
        if not manifests:
            self.skipTest("snapshot not sealed yet")
        for mp in manifests:
            m = load_json(mp)
            body = {k: v for k, v in m.items()
                    if k != "manifest_sha256"}
            self.assertEqual(
                hashlib.sha256(json.dumps(
                    body, sort_keys=True).encode()).hexdigest(),
                m["manifest_sha256"], str(mp))
        pointer = ROOT / "snapshots" / "LATEST"
        if pointer.is_file():
            name = pointer.read_text(encoding="utf-8").strip()
            latest = [ROOT / "snapshots" / name / "MANIFEST.json"]
        else:
            latest = manifests[-1:]
        manifest = load_json(latest[-1])
        for rel, digest in manifest["files"].items():
            actual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(actual, digest, rel)

    def test_signal_taxonomy_complete(self):
        taxonomy = self.records["signal_taxonomy"]
        self.assertEqual({t["id"] for t in taxonomy}, SIGNAL_TYPES)
        self.assertEqual(len(taxonomy), 15)
        for entry in taxonomy:
            self.assertTrue(entry["source_family"])
            self.assertTrue(entry["update_cadence"])
            self.assertTrue(entry["freshness_rule"])
            self.assertTrue(entry["forecast_horizons_months"])

    def test_taxonomy_gap_refused(self):
        bad = copy.deepcopy(self.records)
        bad["signal_taxonomy"] = bad["signal_taxonomy"][:-1]
        self.assertTrue(any("taxonomy incomplete" in e
                            for e in validate(bad, self.countries)))

    def test_fresh_items_labelled_sourced_in_month(self):
        fresh = self.records["fresh_this_month"]
        self.assertIn("Tier 1", fresh["coverage_label"])
        dates = [i["date"] for i in fresh["items"]]
        self.assertEqual(dates, sorted(dates, reverse=True))
        for item in fresh["items"]:
            self.assertTrue(item["date"].startswith(fresh["month"] + "-"))
            self.assertIn(item["claim_type"],
                          {"fact", "official_claim", "report"})
            self.assertIn(item["signal_type"], SIGNAL_TYPES)
            self.assertIsInstance(item["fast_effect"], bool)

    def test_fresh_without_source_date_or_label_refused(self):
        for mutate in (
                lambda i: i.update(source_id="no_such_source"),
                lambda i: i.update(date="2026-11-30"),
                lambda i: i.update(claim_type="inference"),
                lambda i: i.pop("checked_date"),
                lambda i: i.update(signal_type="rumours")):
            bad = copy.deepcopy(self.records)
            mutate(bad["fresh_this_month"]["items"][0])
            self.assertTrue(any("fresh" in e
                                for e in validate(bad, self.countries)))

    def test_fresh_rollover_expires_into_timeline(self):
        rolled = rollover_fresh(self.records, "2027-01")
        self.assertEqual(rolled["fresh_this_month"]["month"], "2027-01")
        self.assertEqual(rolled["fresh_this_month"]["items"], [])
        self.assertEqual(rolled["fresh_this_month"]["rolled_over_from"],
                         "2026-12")
        # Timeline records survive; original data untouched.
        self.assertEqual(len(rolled["records"]), len(self.records["records"]))
        self.assertEqual(len(self.records["fresh_this_month"]["items"]), 1)
        self.assertEqual(validate(rolled, self.countries), [])

    def test_fresh_panel_in_ui(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("Fresh this month", html)
        self.assertIn("All signals mix", html)
        self.assertLess(html.index("Fresh this month"),
                        html.index("Central world view"))

    def test_every_answer_line_has_claim_id(self):
        claim_ids = {c["id"] for c in self.records["open_checker"]["claim_lines"]}
        self.assertGreaterEqual(len(claim_ids), 16)
        deep = self.records["deep_example"]
        self.assertTrue(set(deep["clear_answer_claim_ids"]) <= claim_ids)
        for change in deep["what_changed"]:
            self.assertIn(change["claim_id"], claim_ids)
        for chain in self.records["effect_chains"]:
            for step in chain["steps"]:
                self.assertIn(step["claim_id"], claim_ids)
        for item in self.records["fresh_this_month"]["items"]:
            self.assertIn(item["claim_id"], claim_ids)

    def test_answer_line_without_claim_id_refused(self):
        bad = copy.deepcopy(self.records)
        del bad["deep_example"]["what_changed"][0]["claim_id"]
        self.assertTrue(any("claim id" in e for e in validate(bad, self.countries)))
        bad = copy.deepcopy(self.records)
        bad["effect_chains"][0]["steps"][0]["claim_id"] = "claim_nope"
        self.assertTrue(any("claim id" in e for e in validate(bad, self.countries)))

    def test_simplification_never_strengthens(self):
        bad = copy.deepcopy(self.records)
        line = next(c for c in bad["open_checker"]["claim_lines"]
                    if c["claim_type"] == "official_claim")
        line["reading_levels"]["simple"] = "This definitely happened."
        self.assertTrue(any("strengthen" in e for e in validate(bad, self.countries)))
        bad = copy.deepcopy(self.records)
        bad["open_checker"]["claim_lines"][0]["reading_levels"]["simple"] += " 99999 people."
        self.assertTrue(any("new numbers" in e for e in validate(bad, self.countries)))

    def test_language_engine_honesty(self):
        lang = self.records["language_engine"]
        self.assertEqual(lang["native_check"]["author_checked"],
                         ["Gujarati", "Hindi", "English"])
        self.assertIn("not native-validated", lang["native_check"]["others_label"])
        self.assertGreaterEqual(len(lang["glossary"]), 7)
        bad = copy.deepcopy(self.records)
        bad["language_engine"]["native_check"]["author_checked"].append("French")
        self.assertTrue(any("author-checked" in e
                            for e in validate(bad, self.countries)))

    def test_checker_panel_in_ui(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("Open checker", html)
        self.assertIn("Language engine", html)
        self.assertIn("Reading level", html)


    def test_default_simple_and_standard_together(self):
        checker = self.records["open_checker"]
        self.assertEqual(checker["default_reading_levels"],
                         ["simple", "standard"])
        self.assertTrue(checker["deep_available"])
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('<option value="both" selected>', html)
        self.assertIn("Simple + Standard (default)", html)
        self.assertIn('<option value="deep">', html)
        app = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
        self.assertIn('["simple", "standard"]', app)
        bad = copy.deepcopy(self.records)
        bad["open_checker"]["default_reading_levels"] = ["standard"]
        self.assertTrue(any("default reading levels" in e
                            for e in validate(bad, self.countries)))

    def test_kp26_tech_map_honest_and_complete(self):
        tech = {t["id"]: t for t in self.records["kp26_tech"]}
        self.assertEqual(len(tech), 12)
        for tid in ("kp26_method", "vidya_open", "early_act", "mews",
                    "regional", "ai_audit_act", "discovery_replication",
                    "charter_eval", "kp26_shrink", "fs_ai", "pwa", "public_surfaces"):
            self.assertIn(tid, tech)
            self.assertIn(tech[tid]["status"],
                          {"integrated", "designed", "candidate"})
            self.assertTrue(tech[tid]["role"].strip())
            self.assertTrue(tech[tid]["evidence"].strip())
            self.assertTrue(tech[tid]["next_test"].strip())
        # Nothing claimed integrated except the built PWA shell.
        integrated = [t["id"] for t in tech.values()
                      if t["status"] == "integrated"]
        self.assertEqual(integrated, ["pwa"])
        self.assertIn("not tested", tech["pwa"]["evidence"])
        self.assertEqual(tech["kp26_shrink"]["status"], "designed")
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("KP26 lab tech inside", html)
        doc = (ROOT / "docs" / "KP26_TECH.md").read_text(encoding="utf-8")
        for t in tech.values():
            self.assertIn(t["name"], doc)
        bad = copy.deepcopy(self.records)
        bad["kp26_tech"][0]["status"] = "live"
        self.assertTrue(any("kp26_tech" in e
                            for e in validate(bad, self.countries)))

    def test_pwa_files_and_file_protocol_guard(self):
        manifest = json.loads(
            (ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["display"], "standalone")
        sizes = {i["sizes"] for i in manifest["icons"]}
        self.assertTrue({"192x192", "512x512"} <= sizes)
        for icon in manifest["icons"]:
            data = (ROOT / icon["src"]).read_bytes()
            self.assertTrue(data.startswith(b"\x89PNG"), icon["src"])
        sw = (ROOT / "sw.js").read_text(encoding="utf-8")
        self.assertIn("caches.open", sw)
        self.assertIn("index.html", sw)
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('rel="manifest"', html)
        app = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
        # Service worker registers on http(s) only: file:// never errors.
        self.assertIn("https?:", app)
        self.assertIn("serviceWorker", app)

    def test_evidence_pack_manifest(self):
        sys.path.insert(0, str(ROOT / "tools"))
        from evidence_pack import build_pack
        pack = build_pack("2026-12")
        self.assertEqual(pack["status"], "designed_not_integrated")
        self.assertIn("Installed PyPI kp26-shrink package not tested", pack["shrink_note"])
        self.assertEqual(len(pack["claim_ids"]), 16)
        for rel, digest in pack["files"].items():
            actual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(digest, actual, rel)
        self.assertEqual(pack, build_pack("2026-12"))  # deterministic


    def test_ledger_lists_every_decision_record(self):
        audit = self.records["completeness_audit"]
        decisions = [r for r in self.records["records"]
                     if r["ledger_kind"] == "decision"]
        self.assertEqual(len(decisions), audit["counts"]["decisions_loaded"])
        self.assertGreater(len(decisions), 0)
        for rec in self.records["records"]:
            self.assertIn(rec["ledger_kind"],
                          {"decision", "event", "context", "gap"})
            self.assertIn("countries", rec)
            self.assertTrue(rec["continent"])
        for rec in decisions:
            self.assertIn(rec["signal_type"], SIGNAL_TYPES)
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("Everything view", html)
        self.assertIn("decision ledger", html)
        self.assertIn("not only the biggest stuff", html)
        app = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
        # Ledger renders from the full record list, reporting shown-of-total.
        self.assertIn("R.records.filter", app)
        self.assertIn("of ${R.records.length} loaded records", app)
        self.assertIn("data-record-id", app)

    def test_no_top_n_hiding(self):
        app = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for text in (app, html):
            self.assertNotIn(".slice(0,", text)
            self.assertNotIn("biggest decisions", text.lower())
            self.assertNotIn("top decisions", text.lower())
        audit = self.records["completeness_audit"]
        self.assertIn("never hide", audit["principle"])
        self.assertIn("top-N", audit["ranking_rule"])

    def test_completeness_counts_reconcile(self):
        from collections import Counter
        audit = self.records["completeness_audit"]
        counts = audit["counts"]
        kinds = Counter(r["ledger_kind"] for r in self.records["records"])
        self.assertEqual(counts["records_loaded"], len(self.records["records"]))
        self.assertEqual(counts["decisions_loaded"], kinds["decision"])
        self.assertEqual(counts["events_loaded"], kinds["event"])
        self.assertEqual(counts["context_loaded"], kinds["context"])
        self.assertEqual(counts["gaps_loaded"], kinds["gap"])
        self.assertEqual(sum(kinds.values()), counts["records_loaded"])
        self.assertEqual(counts["decisions_found"],
                         counts["decisions_loaded"] + counts["rejected_counted"])
        self.assertEqual(counts["by_label"], dict(sorted(Counter(
            r["claim_type"] for r in self.records["records"]).items())))
        self.assertEqual({c["source_id"] for c in audit["sources_checked"]},
                         {s["id"] for s in self.records["sources"]})
        self.assertTrue(audit["rejected"])
        self.assertTrue(all(r["reason"].strip() for r in audit["rejected"]))
        self.assertTrue(audit["unchecked_sources"])
        self.assertIn("not literal global completeness",
                      audit["coverage_statement"])
        # Validator refuses broken reconciliation / hidden rejections.
        bad = copy.deepcopy(self.records)
        bad["completeness_audit"]["counts"]["decisions_loaded"] += 1
        self.assertTrue(any("completeness_audit" in e
                            for e in validate(bad, self.countries)))
        bad = copy.deepcopy(self.records)
        bad["completeness_audit"]["rejected"][0]["reason"] = ""
        self.assertTrue(any("completeness_audit" in e
                            for e in validate(bad, self.countries)))
        bad = copy.deepcopy(self.records)
        bad["records"][0].pop("ledger_kind")
        self.assertTrue(any("ledger_kind" in e
                            for e in validate(bad, self.countries)))

    def test_source_registry_valid_and_counts_reconcile(self):
        self.assertEqual(validate_registry(self.registry), [])
        self.assertEqual(self.registry["seed_count"],
                         len(self.registry["entries"]))
        self.assertEqual(
            sum(self.registry["counts_by_licence_status"].values()),
            self.registry["seed_count"])
        self.assertLess(self.registry["seed_count"], 10000)

    def test_registry_licence_gate_and_bad_counts_refused(self):
        bad = copy.deepcopy(self.registry)
        bad["entries"][0]["licence_status"] = "to_verify"
        bad["entries"][0]["ingestion_gate"] = "licence_verified"
        self.assertTrue(any("source_registry" in e
                            for e in validate_registry(bad)))
        bad = copy.deepcopy(self.registry)
        bad["counting_model"]["core_endpoints_estimate"] += 1
        self.assertTrue(any("maths" in e for e in validate_registry(bad)))

    def test_counting_model_maths_honest(self):
        cm = self.registry["counting_model"]
        self.assertEqual(cm["frame_entries"], 249)
        self.assertEqual(cm["core_endpoints_estimate"],
                         249 * cm["per_country_core_types"])
        self.assertIn("never", cm["honesty"])
        self.assertIn("401.6", cm["hundred_k_maths"])
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("Source registry", html)

    def test_decision_universe_tiers_and_unknown_denominators(self):
        tiers = self.records["decision_universe"]["tiers"]
        self.assertEqual({t["id"] for t in tiers},
                         {"global_bodies", "national_governments",
                          "subnational", "institutional"})
        for tier in tiers:
            self.assertTrue(tier["denominator_definition"])
            self.assertTrue(tier["coverage_audit_fields"])
            if not tier["denominator_known"]:
                self.assertIsNone(tier["completeness_pct"])
                self.assertIsNone(tier["denominator"])
        bad = copy.deepcopy(self.records)
        bad["decision_universe"]["tiers"][0]["completeness_pct"] = 50.0
        self.assertTrue(any("decision_universe" in e
                            for e in validate(bad, self.countries)))
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("Decision universe", html)

    def test_storage_numbers_recompute(self):
        self.assertEqual(validate_storage(self.storage), [])
        import gzip as _gzip
        for rel, m in self.storage["files"].items():
            if rel == "snapshots/2026-12/records.json.kp26" and \
                    not (ROOT / rel).exists():
                continue  # binary declared not on GitHub; gate local
            data = (ROOT / rel).read_bytes()
            self.assertEqual(m["raw_bytes"], len(data), rel)
            if m.get("self_referential"):
                self.assertIsNone(m["sha256"], rel)
                self.assertIsNone(m["gzip9_bytes"], rel)
            else:
                self.assertEqual(m["sha256"],
                                 hashlib.sha256(data).hexdigest(), rel)
                self.assertEqual(m["gzip9_bytes"],
                                 len(_gzip.compress(data, 9, mtime=0)), rel)
            self.assertTrue(m["restore_hash_match"], rel)

    def test_storage_projection_maths_and_labelling(self):
        per = self.storage["per_record"]
        decisions = [r for r in self.records["records"]
                     if r["ledger_kind"] == "decision"]
        sizes = [len(json.dumps(r, separators=(",", ":"),
                                 ensure_ascii=False).encode("utf-8"))
                 for r in decisions]
        self.assertEqual(per["compact_avg_bytes"],
                         round(sum(sizes) / len(sizes), 2))
        self.assertEqual([p["decision_records"]
                          for p in self.storage["projections"]],
                         [1000, 10000, 100000, 1000000])
        for row in self.storage["projections"]:
            self.assertEqual(row["raw_compact_bytes"], round(
                row["decision_records"] * per["compact_avg_bytes"]))
        self.assertIn("Projection, not measurement",
                      self.storage["projection_assumptions"])
        bad = copy.deepcopy(self.storage)
        bad["projections"][0]["raw_compact_bytes"] += 1
        self.assertTrue(any("projection" in e
                            for e in validate_storage(bad)))

    def test_text_classes_and_ten_thousand_x_honesty(self):
        classes = {c["id"]: c for c in self.storage["text_classes"]}
        self.assertEqual(set(classes),
                         {"repetitive_templated",
                          "structured_decision_records",
                          "prose_decision_text",
                          "synthetic_recipe_regeneration"})
        for cid in ("structured_decision_records", "prose_decision_text"):
            self.assertEqual(classes[cid]["kind"], "real")
            self.assertLess(classes[cid]["brotli11_ratio"], 10000)
            self.assertTrue(classes[cid]["restore_hash_match"])
        self.assertEqual(classes["synthetic_recipe_regeneration"]["kind"],
                         "synthetic")
        bad = copy.deepcopy(self.storage)
        for c in bad["text_classes"]:
            if c["id"] == "prose_decision_text":
                c["brotli11_ratio"] = 10000
        self.assertTrue(any("10,000x" in e
                            for e in validate_storage(bad)))
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("measured, not promised", html)

    def test_columnar_recipe_residual_exact(self):
        sys.path.insert(0, str(ROOT / "tools"))
        from measure_storage import columnar_decode, columnar_encode
        decisions = [r for r in self.records["records"]
                     if r["ledger_kind"] == "decision"]
        self.assertEqual(columnar_decode(columnar_encode(decisions)),
                         decisions)
        self.assertTrue(self.storage["per_record"]
                        ["columnar_restore_exact"])

    def test_shrink_container_hash_gate(self):
        shrink = self.storage["shrink_local_test"]
        if not shrink.get("container_bytes"):
            self.skipTest("local kp26shrink.py not available")
        container = ROOT / shrink["container_path"]
        if not container.exists():
            self.skipTest("container binary declared not on GitHub; "
                          "hash gate runs where it is present")
        self.assertEqual(container.stat().st_size,
                         shrink["container_bytes"])
        self.assertEqual(hashlib.sha256(container.read_bytes()).hexdigest(),
                         shrink["container_sha256"])
        self.assertTrue(shrink["restore_hash_match"])
        self.assertEqual(shrink["original_sha256"], hashlib.sha256(
            (ROOT / "data" / "records.json").read_bytes()).hexdigest())

    def test_content_addressed_dedupe_recomputes(self):
        ca = self.storage["content_addressed"]
        self.assertEqual(ca["status"], "designed_vidya_not_run")
        def strings(x):
            if isinstance(x, str):
                yield x
            elif isinstance(x, list):
                for v in x:
                    yield from strings(v)
            elif isinstance(x, dict):
                for v in x.values():
                    yield from strings(v)
        docs = [self.records, self.countries, self.registry]
        all_s = [s for d in docs for s in strings(d)]
        sc = ca["string_chunks"]
        self.assertEqual(sc["total_chunks"], len(all_s))
        self.assertEqual(sc["unique_chunks"], len(set(all_s)))
        self.assertEqual(sc["total_bytes"],
                         sum(len(s.encode("utf-8")) for s in all_s))
        self.assertEqual(sc["unique_bytes"],
                         sum(len(s.encode("utf-8")) for s in set(all_s)))
        self.assertRegex(sc["merkle_root"], r"^[0-9a-f]{64}$")
        self.assertIn("not storage itself", " ".join(ca["design"]))
        bad = copy.deepcopy(self.storage)
        bad["content_addressed"]["status"] = "integrated"
        self.assertTrue(any("Vidya" in e
                            for e in validate_storage(bad)))

    def test_multiverse_labels_never_mix(self):
        mv = self.records["information_multiverse"]
        self.assertEqual(mv["interpretation_status"],
                         "approved_by_keyur_2026_12_28")
        views = {v["id"]: v for v in mv["empirical_views"]}
        self.assertEqual(set(views), {"disagreement", "unknowns",
                                      "promises_vs_evidence",
                                      "scored_outcomes"})
        self.assertEqual(views["scored_outcomes"]["count"], 0)
        for v in views.values():
            self.assertTrue(v["simple"].strip())
            self.assertTrue(v["standard"].strip())
        self.assertEqual(len(mv["universes"]), 5)
        for rec in self.records["records"]:
            self.assertIn(rec["universe"],
                          {u["id"] for u in mv["universes"]})
            self.assertNotIn(rec["claim_type"],
                             {"forecast", "counterfactual"})
        for line in self.records["open_checker"]["claim_lines"]:
            self.assertIn("universe", line)
        roles = {x["engine_id"] for x in mv["forecast_engine_roles"]}
        self.assertEqual(roles,
                         {t["id"] for t in self.records["kp26_tech"]})
        bad = copy.deepcopy(self.records)
        bad["records"][0]["claim_type"] = "forecast"
        self.assertTrue(any("universe" in e or "mixing" in e
                            for e in validate(bad, self.countries)))
        bad = copy.deepcopy(self.records)
        bad["open_checker"]["claim_lines"][0]["universe"] = \
            "counterfactual_what_if"
        self.assertTrue(any("universe" in e
                            for e in validate(bad, self.countries)))
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("Information multiverse", html)
        ret = self.storage["retrieval"]
        self.assertEqual(ret["status"], "candidate_fs_ai_not_run")
        self.assertTrue(all(v > 0 for v in
                            ret["median_microseconds_per_query"].values()))


if __name__ == "__main__":
    unittest.main()


class TestIndicatorsAndExploratory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.indicators = load_json(ROOT / "data" / "indicators.json")

    def test_indicators_valid_and_attributed(self):
        self.assertEqual(validate_indicators(self.indicators), [])
        self.assertEqual(len(self.indicators["indicators"]), 4)
        total = sum(len(v) for i in self.indicators["indicators"]
                    for v in i["values"].values())
        self.assertEqual(total, 300)

    def test_correlations_labelled_not_causal(self):
        for c in self.indicators["correlations"]:
            self.assertEqual(c["label"], "correlation_not_causation")
            self.assertGreaterEqual(c["n_years"], 3)
        bad = copy.deepcopy(self.indicators)
        bad["correlations"][0]["label"] = "causal"
        self.assertTrue(validate_indicators(bad))

    def test_third_party_series_refused(self):
        bad = copy.deepcopy(self.indicators)
        bad["indicators"][0]["source_organisation"] = "SIPRI"
        self.assertTrue(any("third-party" in e
                            for e in validate_indicators(bad)))

    def test_exploratory_protocol_seal(self):
        seal = (ROOT / "exploratory/PROTOCOL.sha256").read_text().split()[0]
        actual = hashlib.sha256(
            (ROOT / "exploratory/PROTOCOL.md").read_bytes()).hexdigest()
        self.assertEqual(actual, seal)
        self.assertIn("not confirmatory",
                      (ROOT / "exploratory/PROTOCOL.md").read_text())
