# KP26 World Ledger: independent one-command verifier.
# Author: KEYUR SHAILESHKUMAR PATEL. SPDX-License-Identifier: AGPL-3.0-only
"""Usage: python3 tools/verify_ledger.py [--root PATH]

Independent check (no trust in stored claims): recomputes every
bulk_index file hash/bytes, licence segregation (NC only in
quarantine_nc and never commercial; SA only in bulk_sa), sector
completeness (24 sectors), revision-history chain, forecast demo
seal recompute, and SHA256SUMS if present. Exit 0 = all pass.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))
from world_ledger import ledger_ops, revisions  # noqa: E402

SECTORS = ["economy", "trade", "energy", "health", "education",
           "military", "conflict", "migration", "climate", "food",
           "water", "technology", "law", "treaties", "elections",
           "budgets", "infrastructure", "demographics", "culture",
           "religion", "sport", "disasters", "space", "cyber"]


def verify(root):
    root = Path(root)
    errors, checks = [], {}
    index = json.loads((root / "data/bulk_index.json").read_text())
    # The bulk files are not on GitHub. A copy without any of them is a
    # clone: the rest is verified and the result says what was not. A copy
    # with some of them is damaged: each missing one is an error.
    absent = [e["path"] for e in index["entries"]
              if not (root / e["path"]).is_file()]
    clone = len(absent) == len(index["entries"])
    checks["bulk_files_not_here"] = len(absent)
    for e in index["entries"]:
        p = root / e["path"]
        if p.is_file():
            data = p.read_bytes()
            if len(data) != e["bytes"]:
                errors.append(f"bytes mismatch {e['path']}")
            if hashlib.sha256(data).hexdigest() != e["sha256"]:
                errors.append(f"sha256 mismatch {e['path']}")
        elif not clone:
            errors.append(f"missing {e['path']}")
        if e["bytes"] >= 50_000_000:
            errors.append(f"file >=50MB {e['path']}")
        lic = e["licence"].upper()
        if e["bucket"] == "quarantine_nc" and \
                e["commercial_redistribution"]:
            errors.append(f"NC marked commercial {e['path']}")
        if e["bucket"] == "bulk" and ("NON-COMMERCIAL" in lic
                                      or "CC BY-NC" in lic
                                      or "BY-SA" in lic):
            errors.append(f"NC/SA licence in clear bulk {e['path']}")
        if e["bucket"] == "bulk_sa" and "BY-SA" not in lic:
            errors.append(f"non-SA licence in bulk_sa {e['path']}")
        if not e["path"].startswith(f"data/{e['bucket']}/"):
            errors.append(f"bucket/path mismatch {e['path']}")
    checks["bulk_files"] = index["total_files"]
    checks["bulk_bytes"] = index["total_bytes"]
    if index["total_files"] != len(index["entries"]):
        errors.append("total_files does not match entries")
    if index["total_bytes"] != sum(e["bytes"] for e in index["entries"]):
        errors.append("total_bytes does not recompute")
    ci = json.loads((root / "data/country_index.json").read_text())
    comp = ledger_ops.completeness(index, ci, SECTORS)
    checks["sectors_non_empty"] = comp["sectors_non_empty"]
    checks["sectors_total"] = comp["sectors_total"]
    empty = [s for s, v in comp["per_sector"].items() if not v["non_empty"]]
    if empty:
        errors.append(f"empty sectors: {empty}")
    checks["source_health"] = ledger_ops.source_health(index)
    if not revisions.verify(root / "data/revision_history.json"):
        errors.append("revision history chain does not verify")
    records = json.loads((root / "data/records.json").read_text())
    checks["forecast_demo_seal"] = ledger_ops.forecast_seal(records)
    sums = root / "SHA256SUMS"
    if sums.is_file():
        n = 0
        for line in sums.read_text().splitlines():
            if not line.strip():
                continue
            digest, rel = line.split(None, 1)
            rel = rel.strip().lstrip("*")
            p = root / rel
            if not p.is_file():
                errors.append(f"SHA256SUMS missing file {rel}")
            elif hashlib.sha256(p.read_bytes()).hexdigest() != digest:
                errors.append(f"SHA256SUMS mismatch {rel}")
            n += 1
        checks["sha256sums_entries"] = n
    return errors, checks


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(ROOT))
    args = ap.parse_args(argv)
    errors, checks = verify(args.root)
    print(json.dumps({"checks": {k: v for k, v in checks.items()
                                 if k != "source_health"},
                      "source_health_statuses":
                      {s["source"]: s["status"]
                       for s in checks["source_health"]},
                      "errors": errors}, indent=1))
    here = checks["bulk_files"] - checks["bulk_files_not_here"]
    print(f"FAILED {len(errors)} errors" if errors else "VERIFIED" if here else
          f"VERIFIED without the {checks['bulk_files']} bulk files, which "
          "are not in this copy: their bytes were not checked")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
