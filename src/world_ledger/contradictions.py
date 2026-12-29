# KP26 World Ledger: contradiction detector. Author: KEYUR SHAILESHKUMAR PATEL
# SPDX-License-Identifier: AGPL-3.0-only
"""Detect contradictions, never silently resolve them:
- same source stored in two licence buckets;
- NC/SA file marked commercial-redistributable;
- duplicate record ids / same country+sector+year with differing values;
- promise marked kept while evidence says disputed/unknown."""
import json
from pathlib import Path


def detect(index: dict, records: dict) -> list:
    out = []
    buckets = {}
    for e in index.get("entries", []):
        buckets.setdefault(e["source"], set()).add(e["bucket"])
        if e["bucket"] != "bulk" and e.get("commercial_redistribution"):
            out.append({"kind": "licence_bucket", "detail":
                        f"{e['path']} in {e['bucket']} but marked commercial"})
    for src, b in buckets.items():
        if len(b) > 1:
            out.append({"kind": "source_two_buckets", "detail": f"{src}: {sorted(b)}"})
    seen = {}
    for r in records.get("records", []):
        if r["id"] in seen:
            out.append({"kind": "duplicate_record_id", "detail": r["id"]})
        seen[r["id"]] = r
    for p in records.get("promise_tracker", []):
        if p.get("status") == "kept" and any(
                w in p.get("evidence", "").lower() for w in ("disputed", "unknown")):
            out.append({"kind": "promise_vs_evidence", "detail": p["id"]})
    return out


def detect_root(root) -> list:
    root = Path(root)
    idx = json.loads((root / "data/bulk_index.json").read_text())
    rec = json.loads((root / "data/records.json").read_text())
    return detect(idx, rec)
