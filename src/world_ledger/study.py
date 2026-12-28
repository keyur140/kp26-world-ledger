# KP26 World Ledger: study protocol seal verification (read-only).
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Verify a sealed study protocol against its .sha256 file.

Read-only by design: this module hashes and compares, it never
rewrites a protocol or its seal. A mismatch is reported, not
repaired; locked study files stay exactly as they are.
"""
import hashlib
from pathlib import Path


def sha256_file(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_seal_file(seal_path, root=None) -> dict:
    """Verify every "<sha256>  <relative path>" line in a seal file.

    Paths resolve against root (default: the seal file's parent's
    parent when the sealed path already includes its folder, else the
    seal file's folder). Returns a report dict; ok is True only when
    every line matches.
    """
    seal_path = Path(seal_path)
    if not seal_path.is_file():
        return {"ok": False, "seal": str(seal_path), "entries": [],
                "errors": [f"seal file not found: {seal_path}"]}
    entries, errors = [], []
    for line in seal_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) != 2 or len(parts[0]) != 64:
            errors.append(f"unparsable seal line: {line!r}")
            continue
        expected, rel = parts[0].lower(), parts[1].strip().lstrip("*")
        bases = [Path(root)] if root else [seal_path.parent.parent,
                                           seal_path.parent]
        target = next((b / rel for b in bases if (b / rel).is_file()),
                      bases[0] / rel)
        if not target.is_file():
            entries.append({"path": rel, "expected": expected,
                            "actual": None, "ok": False})
            errors.append(f"sealed file missing: {rel}")
            continue
        actual = sha256_file(target)
        ok = actual == expected
        entries.append({"path": rel, "expected": expected,
                        "actual": actual, "ok": ok})
        if not ok:
            errors.append(f"seal mismatch: {rel} hashes to {actual}, "
                          f"seal says {expected}")
    if not entries and not errors:
        errors.append("seal file has no entries")
    return {"ok": not errors, "seal": str(seal_path),
            "entries": entries, "errors": errors}


def verify_protocol(root) -> dict:
    """Verify exploratory/PROTOCOL.md against exploratory/PROTOCOL.sha256."""
    root = Path(root)
    report = verify_seal_file(root / "exploratory" / "PROTOCOL.sha256",
                              root=root)
    report["protocol"] = "exploratory/PROTOCOL.md"
    return report
