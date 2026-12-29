# KP26 World Ledger wave 3: integrity layer (2026-12-29).
# Author: KEYUR SHAILESHKUMAR PATEL. SPDX-License-Identifier: AGPL-3.0-only
"""Wave-3 integrity features, implemented and unit-tested where
feasible in pure stdlib; anything not implemented here is labelled
designed-only in docs/WAVE3_AND_FREEZE_GATE.md. No grand score is
ever produced: integrity is reported per check, failures visible.
Assistant used: KP26 (Muse assistant), the only AI assistant.
"""
import hashlib
import json
import math
import random
import subprocess
import sys
import zipfile
from datetime import date
from pathlib import Path


def _hash(obj):
    return hashlib.sha256(json.dumps(
        obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


# --- adversarial mutation detection -------------------------------------
def verify_entries(entries, read_bytes, as_of=None, expected_units=None):
    """Detect byte flip, deleted bulk, licence change, duplicate,
    unit alteration and future leakage. read_bytes(path)->bytes|None."""
    errors, seen = [], set()
    for e in entries:
        p = e["path"]
        if p in seen:
            errors.append(f"duplicate entry {p}")
        seen.add(p)
        data = read_bytes(p)
        if data is None:
            errors.append(f"missing bulk file {p}")
        elif hashlib.sha256(data).hexdigest() != e.get("sha256"):
            errors.append(f"hash mismatch (byte flip?) {p}")
        lic = str(e.get("licence", "")).upper()
        bucket = e.get("bucket")
        if bucket == "bulk" and ("BY-NC" in lic or "BY-SA" in lic
                                 or "NON-COMMERCIAL" in lic):
            errors.append(f"NC/SA licence in clear bulk {p}")
        if bucket == "quarantine_nc" and e.get("commercial_redistribution"):
            errors.append(f"NC marked commercial {p}")
        if bucket == "bulk_sa" and "BY-SA" not in lic:
            errors.append(f"non-SA licence in bulk_sa {p}")
        if expected_units and e.get("unit") is not None and \
                expected_units.get(p) not in (None, e["unit"]):
            errors.append(f"unit altered {p}: {e['unit']}")
        if as_of and str(e.get("known_at", "")) > as_of:
            errors.append(f"future leakage {p}: known_at after {as_of}")
    return errors


def verify_manifest_not_swapped(index, expected_index_sha256):
    return [] if _hash(index) == expected_index_sha256 else \
        ["manifest swap: bulk_index hash does not match sealed hash"]


# --- evidence independence / source-family graph ------------------------
def evidence_graph(entries):
    families = {}
    for e in entries:
        fam = e.get("source_family") or e["source"]
        families.setdefault(fam, {"sources": set(), "files": 0,
                                  "custodians": set()})
        families[fam]["sources"].add(e["source"])
        families[fam]["files"] += 1
        if e.get("custodian"):
            families[fam]["custodians"].add(e["custodian"])
    edges = []
    fams = sorted(families)
    for i, a in enumerate(fams):
        for b in fams[i + 1:]:
            shared = families[a]["custodians"] & families[b]["custodians"]
            if shared:
                edges.append({"a": a, "b": b,
                              "shared_custodian": sorted(shared),
                              "independent": False})
    # Effective independent count: union-find over shared custodians.
    parent = {f: f for f in fams}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for e in edges:
        parent[find(e["a"])] = find(e["b"])
    return {"families": {f: {"sources": sorted(v["sources"]),
                             "files": v["files"],
                             "custodians": sorted(v["custodians"])}
                         for f, v in families.items()},
            "dependence_edges": edges,
            "effective_independent_families":
                len({find(f) for f in fams})}


# --- comparability engine ------------------------------------------------
def comparability(a, b):
    """Refuse comparison across differing definition/unit/boundary."""
    reasons = []
    for key in ("definition", "unit", "boundary", "population"):
        if a.get(key) != b.get(key):
            reasons.append(f"{key} differs: {a.get(key)!r} vs {b.get(key)!r}")
    return {"comparable": not reasons, "refusals": reasons}


# --- historical replay ----------------------------------------------------
def replay_as_of(records, as_of):
    kept = [r for r in records
            if str(r.get("known_at") or "9999") <= as_of]
    return {"as_of": as_of, "records": kept,
            "excluded_future": len(records) - len(kept)}


# --- claim robustness: remove-source --------------------------------------
def claim_robustness(supporting_sources, remove=None, min_sources=2):
    remaining = [s for s in supporting_sources if s != remove]
    return {"remove": remove, "remaining": remaining,
            "survives": len(set(remaining)) >= min_sources}


# --- integrity report: per check, NO grand score --------------------------
def integrity_report(checks):
    """checks: {name: (passed_bool, evidence_str)}"""
    return {"checks": [{"name": k, "passed": bool(v[0]),
                        "evidence": v[1]} for k, v in sorted(checks.items())],
            "failures": [k for k, v in sorted(checks.items()) if not v[0]],
            "grand_score": None,
            "note": "No grand score by design; read per-check failures."}


def render_integrity(report, plain=False):
    lines = []
    for c in report["checks"]:
        mark = "OK" if c["passed"] else "FAIL"
        lines.append(f"{mark}: {c['name']} - {c['evidence']}" if plain
                     else f"| {c['name']} | {mark} | {c['evidence']} |")
    return "\n".join(lines)


# --- forecast tournament + uncertainty decomposition ----------------------
def forecast_tournament(forecasts):
    """forecasts: {entrant: [(prob, outcome01), ...]} -> Brier/log."""
    out = {}
    for name, pairs in forecasts.items():
        if not pairs:
            out[name] = {"n": 0, "brier": None, "log_score": None}
            continue
        brier = sum((p - o) ** 2 for p, o in pairs) / len(pairs)
        log = -sum(o * math.log(max(p, 1e-15)) +
                   (1 - o) * math.log(max(1 - p, 1e-15))
                   for p, o in pairs) / len(pairs)
        out[name] = {"n": len(pairs), "brier": brier, "log_score": log}
    ranking = sorted((n for n in out if out[n]["brier"] is not None),
                     key=lambda n: out[n]["brier"])
    return {"scores": out, "ranking_by_brier": ranking}


def uncertainty_decomposition(variances):
    total = sum(variances.values())
    if total <= 0:
        return {"shares": {}, "total_variance": total,
                "status": "unknown_zero_variance"}
    return {"shares": {k: v / total for k, v in variances.items()},
            "total_variance": total, "status": "decomposed"}


# --- canary gates, denominator registry, heartbeat, licence expiry -------
CANARIES = [
    ("brier_perfect", lambda: forecast_tournament(
        {"x": [(1.0, 1), (0.0, 0)]})["scores"]["x"]["brier"] == 0.0),
    ("comparability_refuses_unit", lambda: not comparability(
        {"unit": "kg"}, {"unit": "lb"})["comparable"]),
    ("replay_excludes_future", lambda: replay_as_of(
        [{"known_at": "2027-01-01"}], "2026-12-29")["excluded_future"] == 1),
]


def run_canaries(canaries=CANARIES):
    results = {}
    for name, fn in canaries:
        try:
            results[name] = bool(fn())
        except Exception as exc:  # canary crash = gate failure, visible
            results[name] = False
            results[name + "_error"] = str(exc)
    return {"canaries": results,
            "gate_passed": all(v for k, v in results.items()
                               if not k.endswith("_error"))}


class DenominatorRegistry:
    def __init__(self):
        self._d = {}

    def register(self, series, denominator, definition):
        if not denominator:
            raise ValueError(f"refused: no denominator for {series}")
        self._d[series] = {"denominator": denominator,
                           "definition": definition}

    def coverage(self, series, numerator):
        if series not in self._d:
            return {"series": series, "status": "unknown_no_denominator"}
        d = self._d[series]["denominator"]
        return {"series": series, "numerator": numerator,
                "denominator": d, "fraction": numerator / d}


def heartbeat(last_seen_iso, now_iso, max_silence_days=35):
    gap = (date.fromisoformat(now_iso) -
           date.fromisoformat(last_seen_iso)).days
    return {"silence_days": gap,
            "status": "silent_failure" if gap > max_silence_days else "alive"}


def licence_recheck_due(entries, today_iso, max_age_days=180):
    today = date.fromisoformat(today_iso)
    due = []
    for e in entries:
        try:
            age = (today - date.fromisoformat(e["retrieved"])).days
        except Exception:
            due.append(e["path"])
            continue
        if age > max_age_days:
            due.append(e["path"])
    return sorted(set(due))


def anomaly_review_queue(series, z_threshold=3.0):
    """Automated queue: disposition without waiting on a human;
    humans may audit the queue, they do not gate it."""
    vals = [v for _, v in series if v is not None]
    if len(vals) < 3:
        return [{"status": "insufficient_history", "auto": True}]
    mean = sum(vals) / len(vals)
    sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / len(vals)) or 1.0
    queue = []
    for label, v in series:
        if v is None:
            queue.append({"label": label, "status": "unknown_missing",
                          "auto_disposition": "label_unknown_no_fill"})
        elif abs(v - mean) / sd >= z_threshold:
            queue.append({"label": label, "value": v, "status": "anomaly",
                          "auto_disposition": "flag_and_keep_original"})
    return queue


def country_audit(country_index, code=None, seed=26):
    countries = country_index.get("countries") or country_index
    if isinstance(countries, dict):
        items = sorted(countries.items())
    else:
        items = [(c.get("code_alpha2"), c) for c in countries]
    if code is None:
        code, entry = random.Random(seed).choice(items)
    else:
        entry = dict(items).get(code)
    return {"code": code, "entry": entry,
            "found": entry is not None}


# --- final five ------------------------------------------------------------
def lock_protocol(protocol):
    return {"protocol": protocol, "lock_sha256": _hash(protocol),
            "amendments": []}


def amend_protocol(locked, amendment):
    prev = locked["amendments"][-1]["hash"] if locked["amendments"] \
        else locked["lock_sha256"]
    entry = {"amendment": amendment, "prev": prev}
    entry["hash"] = _hash(entry)
    locked = dict(locked, amendments=locked["amendments"] + [entry])
    return locked


def verify_protocol(locked):
    if _hash(locked["protocol"]) != locked["lock_sha256"]:
        return False
    prev = locked["lock_sha256"]
    for a in locked["amendments"]:
        if a["prev"] != prev or _hash(
                {"amendment": a["amendment"], "prev": a["prev"]}) != a["hash"]:
            return False
        prev = a["hash"]
    return True


def statistical_known_answers():
    """Known-answer lab: exact expected values, checked by tests."""
    return {
        "mean_1_2_3_4": sum([1, 2, 3, 4]) / 4,
        "brier_half": forecast_tournament(
            {"x": [(0.5, 1), (0.5, 0)]})["scores"]["x"]["brier"],
        "bh_example": benjamini_hochberg([0.01, 0.04, 0.03, 0.005]),
    }


def benjamini_hochberg(pvalues, alpha=0.05):
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    reject = [False] * m
    kmax = -1
    for rank, i in enumerate(order, 1):
        if pvalues[i] <= alpha * rank / m:
            kmax = rank
    for rank, i in enumerate(order, 1):
        reject[i] = rank <= kmax
    return reject


def negative_control_check(observed_effect, tolerance=0.05):
    """A negative control must show ~no effect; else pipeline is biased."""
    return {"effect": observed_effect,
            "passed": abs(observed_effect) <= tolerance}


def independent_verifier_command(root):
    return [sys.executable, "-I", str(Path(root) / "tools/verify_ledger.py"),
            "--root", str(root)]


def run_independent_verifier(root):
    proc = subprocess.run(independent_verifier_command(root),
                          capture_output=True, text=True, timeout=600)
    return {"returncode": proc.returncode,
            "verified": "VERIFIED" in proc.stdout,
            "tail": proc.stdout.strip().splitlines()[-1:]
            + proc.stderr.strip().splitlines()[-1:]}


def ro_crate_metadata(index, author="KEYUR SHAILESHKUMAR PATEL"):
    graph = [{"@id": "./", "@type": "Dataset",
              "name": "KP26 World Ledger",
              "author": {"@id": "#author"},
              "license": "AGPL-3.0-only or commercial (code); "
                         "CC BY 4.0 (documents); per-file data "
                         "licences in bulk_index.json"},
             {"@id": "#author", "@type": "Person", "name": author,
              "identifier": "https://orcid.org/0009-0008-5261-043X"}]
    for e in index["entries"]:
        graph.append({"@id": e["path"], "@type": "File",
                      "sha256": e["sha256"], "contentSize": str(e["bytes"]),
                      "license": e["licence"],
                      "prov:wasDerivedFrom": e["source"]})
    return {"@context": ["https://w3id.org/ro/crate/1.1/context",
                         {"prov": "http://www.w3.org/ns/prov#"}],
            "@graph": graph}


def write_ro_crate_package(index, out_zip):
    meta = ro_crate_metadata(index)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("ro-crate-metadata.json",
                   json.dumps(meta, indent=1, ensure_ascii=False))
        z.writestr("bulk_index.json",
                   json.dumps(index, indent=1, ensure_ascii=False))
    return {"path": str(out_zip), "entities": len(meta["@graph"]),
            "note": "Metadata package only; NC bulk files are listed "
                    "with licences, never copied into this package."}
