# KP26 World Ledger: revision history, never overwrite.
# Author: KEYUR SHAILESHKUMAR PATEL. SPDX-License-Identifier: AGPL-3.0-only
"""Append-only revision ledger with a SHA-256 hash chain. Entries are
never edited or deleted; a correction is a NEW entry superseding an old
one. verify() recomputes the chain and fails on any tampering."""
import hashlib
import json
from pathlib import Path


def _hash(entry: dict) -> str:
    body = {k: v for k, v in entry.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def append(path, date: str, change: str, supersedes=None) -> dict:
    path = Path(path)
    entries = json.loads(path.read_text())["entries"] if path.is_file() else []
    entry = {"seq": len(entries) + 1, "date": date, "change": change,
             "supersedes": supersedes,
             "prev_hash": entries[-1]["hash"] if entries else "GENESIS"}
    entry["hash"] = _hash(entry)
    entries.append(entry)
    path.write_text(json.dumps({"label": "append-only, never overwrite",
                                "entries": entries}, indent=1) + "\n")
    return entry


def verify(path) -> bool:
    entries = json.loads(Path(path).read_text())["entries"]
    prev = "GENESIS"
    for i, e in enumerate(entries, 1):
        if e["seq"] != i or e["prev_hash"] != prev or e["hash"] != _hash(e):
            return False
        prev = e["hash"]
    return True
