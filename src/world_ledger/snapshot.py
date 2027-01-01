# KP26 World Ledger: snapshot manifests and SHA-256 seals.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Manifest + SHA-256 seal/verify.

The manifest format matches tools/monthly_update.py: a JSON object
with a "files" map of relative path to SHA-256 hex, plus
"manifest_sha256" over the canonical JSON of everything else. A seal
proves files did not change after sealing; it does not prove the
contents are true. Sealing a month delegates to monthly_update.seal,
which validates first and refuses invalid or unlabelled data.
"""
import hashlib
import json
from pathlib import Path

from .validate import load_tool

AUTHOR = "KEYUR SHAILESHKUMAR PATEL"
PROJECT = "KP26 World Ledger"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def manifest_digest(manifest: dict) -> str:
    """SHA-256 of the canonical JSON of the manifest minus its digest,
    exactly as tools/monthly_update.py computes it."""
    body = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
    return sha256_bytes(json.dumps(body, sort_keys=True).encode("utf-8"))


def build_manifest(root, files, month=None) -> dict:
    """Hash each file (relative to root) into a manifest dict."""
    root = Path(root)
    manifest = {"project": PROJECT, "author": AUTHOR, "files": {}}
    if month is not None:
        manifest = {"month": month, **manifest}
    for rel in files:
        path = root / rel
        if not path.is_file():
            raise FileNotFoundError(f"cannot seal missing file: {path}")
        manifest["files"][str(rel)] = sha256_bytes(path.read_bytes())
    manifest["manifest_sha256"] = manifest_digest(manifest)
    return manifest


def seal_files(root, files, out, month=None, force: bool = False) -> Path:
    """Write a manifest for an explicit file list. Refuses to
    overwrite an existing manifest unless force=True, so a sealed
    record is never silently replaced."""
    out = Path(out)
    if out.exists() and not force:
        raise FileExistsError(
            f"refusing to overwrite existing manifest {out} "
            "(pass force=True only for a new, unsealed manifest)")
    manifest = build_manifest(root, files, month=month)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return out


def seal_month(root, month: str) -> Path:
    """Seal a monthly snapshot via tools/monthly_update.py.

    Validates first and refuses on any error. Writes
    snapshots/<month>/MANIFEST.json under root.
    """
    tool = load_tool(Path(root), "monthly_update")
    return tool.seal(month)


def verify_manifest(root, manifest_path) -> list:
    """Return a list of errors; empty means the seal still holds.

    Checks the manifest's own digest and every listed file's hash.
    Read-only: nothing is written or repaired.
    """
    root = Path(root)
    manifest_path = Path(manifest_path)
    if not manifest_path.is_file():
        return [f"manifest not found: {manifest_path}"]
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"manifest is not valid JSON: {exc}"]
    errors = []
    stored = manifest.get("manifest_sha256")
    if not stored:
        errors.append("manifest has no manifest_sha256")
    elif stored != manifest_digest(manifest):
        errors.append("manifest_sha256 does not match manifest contents "
                      "(manifest itself was changed after sealing)")
    files = manifest.get("files")
    if not isinstance(files, dict) or not files:
        errors.append("manifest has no files map")
        return errors
    for rel, expected in sorted(files.items()):
        path = root / rel
        if not path.is_file():
            errors.append(f"sealed file missing: {rel}")
        elif sha256_bytes(path.read_bytes()) != expected:
            errors.append(f"sealed file changed: {rel}")
    return errors


def latest_manifest(root):
    """The newest seal, or None.

    snapshots/LATEST names it. Seals are not named so that the newest sorts
    last, so the name order is used only where that pointer is missing.
    """
    snapshots = Path(root) / "snapshots"
    if not snapshots.is_dir():
        return None
    pointer = snapshots / "LATEST"
    if pointer.is_file():
        named = (snapshots / pointer.read_text(encoding="utf-8").strip()
                 / "MANIFEST.json")
        if named.is_file():
            return named
    found = sorted(snapshots.glob("*/MANIFEST.json"))
    return found[-1] if found else None
