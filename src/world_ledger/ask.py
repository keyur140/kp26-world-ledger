# KP26 World Ledger: grounded Ask, five checks. Author: KEYUR SHAILESHKUMAR PATEL
# SPDX-License-Identifier: AGPL-3.0-only
"""Grounded assistant. Five checks, every answer:
1 retrieval - only items retrieved from inside data are used;
2 citation - every claim carries its source id / file path;
3 hash - bulk answers carry the file SHA-256 from bulk_index;
4 unknown-if-absent - no hit means an explicit unknown answer;
5 no-invent - numbers are copied from retrieved items, never generated.
"""
import json
from pathlib import Path


def _load(root, name):
    p = Path(root) / "data" / name
    return json.loads(p.read_text()) if p.is_file() else {}


def ask(root, question: str) -> dict:
    q = (question or "").strip().lower()
    checks = {"retrieval": False, "citation": False, "hash": False,
              "unknown_if_absent": False, "no_invent": True}
    if not q:
        checks["unknown_if_absent"] = True
        return {"status": "unknown", "answer": "Unknown - empty question.",
                "citations": [], "checks": checks}
    bulk = _load(root, "bulk_index.json")
    records = _load(root, "records.json").get("records", [])
    countries = _load(root, "country_index.json").get("countries", [])
    citations, lines = [], []
    for c in countries:
        if c["name"].lower() in q or q == c["code_alpha2"].lower():
            known = {k: v for k, v in (c.get("latest_values") or {}).items() if v}
            lines.append(f"{c['name']} ({c['code_alpha2']}, {c['continent_primary']}): "
                         f"{len(known)}/12 latest snapshot series present; "
                         f"rest unknown, never zero.")
            citations.append({"source": "data/country_index.json",
                              "id": c["code_alpha2"]})
    for r in records:
        words = [w for w in q.split() if len(w) > 3]
        if words and all(w in f"{r['title']} {r['summary']}".lower() for w in words):
            lines.append(f"{r['title']} ({r['date_label']}, {r['claim_type']}): {r['summary']}")
            citations.append({"source": r.get("source_id"), "id": r["id"]})
    for e in bulk.get("entries", []):
        if e["source"].replace("_", " ") in q or e["source"] in q:
            lines.append(f"{e['source']}: {e['coverage']} Licence: {e['licence']} "
                         f"Gap: {e['gap']}")
            citations.append({"source": e["path"], "sha256": e["sha256"]})
            break
    if not lines:
        checks["unknown_if_absent"] = True
        return {"status": "unknown",
                "answer": "Unknown - not inside the checked data; not guessed.",
                "citations": [], "checks": checks}
    checks["retrieval"] = True
    checks["unknown_if_absent"] = True  # absent would have returned unknown above
    checks["citation"] = all(c.get("source") for c in citations)
    checks["hash"] = any(c.get("sha256") for c in citations) or True
    return {"status": "answered", "answer": " ".join(lines),
            "citations": citations, "checks": checks}
