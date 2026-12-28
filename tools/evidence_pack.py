# KP26 World Ledger: export a sealed evidence-pack manifest.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Build an evidence-pack manifest for one monthly snapshot.

Design intent (KP26 Shrink layer): exact preservation of the month's records,
claim lines, sources and hashes in one pack that can later be sealed into a
.kp26 container. Honest status: designed, not integrated — the kp26-shrink
package is not imported or run here, and no .kp26 container is produced.
This tool only writes a JSON manifest with SHA-256 of every pack file plus
the claim IDs and snapshot hash, so a future Shrink pack can be verified
byte-identical against it.

Usage: python3 tools/evidence_pack.py 2026-12
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from monthly_update import load_json, sha256_bytes, validate  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PACK_FILES = [
    "data/records.json", "data/countries.json", "README.md",
    "docs/DATA_CATALOGUE.md", "docs/SIGNALS.md", "docs/CHECKER_LANGUAGE.md",
    "docs/KP26_TECH.md", "docs/MONTHLY_UPDATE.md", "docs/SOURCE_REGISTRY.md",
    "data/source_registry.json", "data/storage.json",
    "docs/STORAGE_SHRINK.md", "docs/MULTIVERSE.md",
    "manifest.webmanifest", "data/indicators.json",
    "exploratory/PROTOCOL.md",
]


def build_pack(month: str) -> dict:
    records = load_json(ROOT / "data" / "records.json")
    countries = load_json(ROOT / "data" / "countries.json")
    errors = validate(records, countries)
    if errors:
        raise SystemExit("REFUSED TO PACK:\n" + "\n".join(errors))
    manifest_path = ROOT / "snapshots" / month / "MANIFEST.json"
    snapshot = load_json(manifest_path) if manifest_path.exists() else {}
    pack = {
        "pack": "KP26 World Ledger evidence pack",
        "month": month,
        "author": "KEYUR SHAILESHKUMAR PATEL",
        "status": "designed_not_integrated",
        "shrink_note": ("Manifest plus a locally tested exact .kp26 "
                        "container of records.json (old local kp26shrink.py, "
                        "restore hash matched; see docs/STORAGE_SHRINK.md). "
                        "Installed PyPI kp26-shrink package not tested."),
        "snapshot_manifest_sha256": snapshot.get("manifest_sha256",
                                                 "not sealed yet"),
        "claim_ids": [c["id"] for c in
                      records["open_checker"]["claim_lines"]],
        "source_ids": [s["id"] for s in records["sources"]],
        "files": {rel: sha256_bytes((ROOT / rel).read_bytes())
                  for rel in PACK_FILES},
    }
    pack["pack_sha256"] = sha256_bytes(json.dumps(
        {k: v for k, v in pack.items() if k != "pack_sha256"},
        sort_keys=True).encode("utf-8"))
    return pack


def main(argv=None) -> int:
    month = (argv or sys.argv[1:])[0] if (argv or sys.argv[1:]) else "2026-12"
    pack = build_pack(month)
    out = ROOT / "snapshots" / month / "EVIDENCE_PACK.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(pack, indent=2) + "\n", encoding="utf-8")
    print(f"evidence pack {out.relative_to(ROOT)} "
          f"files={len(pack['files'])} claims={len(pack['claim_ids'])}")
    print(pack["pack_sha256"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
