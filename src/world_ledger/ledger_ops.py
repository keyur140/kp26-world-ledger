# KP26 World Ledger: wave-2 blueprint fixes + improvements.
# Author: KEYUR SHAILESHKUMAR PATEL. SPDX-License-Identifier: AGPL-3.0-only
"""Implemented (tested) operations; designed-only items are labelled
as such in docs/WAVE2_BLUEPRINT.md, never claimed here.

Implemented: anomaly detection vs history (median/MAD), entity alias
resolution (normalised, ambiguous -> unknown), temporal
known_at/happened_at validation, uncertainty labels, source-health,
completeness per sector/country (from bulk_index + country_index),
revision impact, world-change diff between snapshot manifests,
forecast-seal recompute verification, snapshot immutability guard,
manifest hash-chain to previous release with optional HMAC-SHA256
signature (a key must be supplied by the author; no key is stored),
reproducibility package export and disaster-restore drill verify.
"""
import hashlib
import hmac
import json
import math
import re
import statistics
import unicodedata
import zipfile
from datetime import date
from pathlib import Path

UNCERTAINTY_LABELS = {"observed", "reported", "modelled", "projected",
                      "sampled", "aggregate", "preliminary", "unknown"}
TEMPORAL_FIELDS = ("happened_at", "known_at")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()


# --- anomaly detector vs history -------------------------------------
def detect_anomalies(series, z_threshold=3.5, min_history=5):
    """series: [(label, value), ...] chronological. Each point is
    scored against PRIOR points only (no look-ahead) using median /
    MAD robust z. Returns list of dicts; points with too little
    history are labelled insufficient_history, never 'normal'."""
    out, hist = [], []
    for label, value in series:
        if value is None:
            out.append({"label": label, "value": None,
                        "status": "unknown_missing"})
            continue
        if len(hist) < min_history:
            out.append({"label": label, "value": value,
                        "status": "insufficient_history",
                        "history_n": len(hist)})
        else:
            med = statistics.median(hist)
            mad = statistics.median([abs(x - med) for x in hist])
            if mad == 0:
                z = 0.0 if value == med else math.inf
            else:
                z = 0.6745 * (value - med) / mad
            out.append({"label": label, "value": value,
                        "status": "anomaly" if abs(z) >= z_threshold
                        else "within_history",
                        "robust_z": z, "history_median": med,
                        "history_n": len(hist)})
        hist.append(value)
    return out


# --- entity alias resolution -----------------------------------------
def _norm(s):
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def resolve_alias(aliases, query):
    """Normalised exact alias match. Ambiguous or absent -> None
    (unknown, never guessed). Returns (entity, matched_name)."""
    q = _norm(query)
    if not q:
        return None
    hits = []
    for e in aliases.get("entities", []):
        names = list(e.get("names_en", [])) + \
            [e.get("code_alpha2"), e.get("iso3")]
        for n in names:
            if n and _norm(n) == q:
                hits.append((e, n))
                break
    return hits[0] if len(hits) == 1 else None


# --- temporal known-at vs happened-at --------------------------------
def validate_temporal(record):
    """happened_at = when it occurred; known_at = when the ledger
    could first know it. known_at < happened_at is an error unless
    labelled forecast/projected. Missing fields are labelled, not
    silently filled."""
    errors, labels = [], []
    h, k = record.get("happened_at"), record.get("known_at")
    for f in TEMPORAL_FIELDS:
        if not record.get(f):
            labels.append(f"{f}:unknown")
    try:
        hd = date.fromisoformat(str(h)[:10]) if h else None
        kd = date.fromisoformat(str(k)[:10]) if k else None
    except ValueError:
        return ["temporal: unparseable date"], labels
    if hd and kd and kd < hd and record.get("claim_type") not in (
            "forecast",) and record.get("uncertainty") not in (
            "projected", "forecast"):
        errors.append("temporal: known_at before happened_at "
                      "(look-ahead / mislabelled)")
    if hd and kd and kd > hd:
        labels.append(f"reporting_lag_days:{(kd - hd).days}")
    return errors, labels


def validate_uncertainty(record):
    u = record.get("uncertainty")
    if u is None:
        return ["uncertainty:unknown (unlabelled)"]
    if u not in UNCERTAINTY_LABELS:
        return [f"uncertainty: bad label {u!r}"]
    return []


# --- source health + completeness ------------------------------------
def source_health(index, today="2026-12-29", stale_days=400):
    """Per source: files, bytes, newest retrieved, stale flag.
    Health is about retrieval recency/provenance completeness only;
    it never claims the source values are true."""
    td = date.fromisoformat(today)
    by = {}
    for e in index.get("entries", []):
        s = by.setdefault(e["source"], {"source": e["source"],
                                        "bucket": e["bucket"], "files": 0,
                                        "bytes": 0, "retrieved": None,
                                        "licence_present": True})
        s["files"] += 1
        s["bytes"] += e["bytes"]
        s["licence_present"] &= bool(e.get("licence"))
        if e.get("retrieved") and (s["retrieved"] is None or
                                   e["retrieved"] > s["retrieved"]):
            s["retrieved"] = e["retrieved"]
    for s in by.values():
        age = (td - date.fromisoformat(s["retrieved"])).days \
            if s["retrieved"] else None
        s["age_days"] = age
        s["status"] = ("unknown" if age is None else
                       "stale" if age > stale_days else "fresh")
        if not s["licence_present"]:
            s["status"] = "licence_missing"
    return sorted(by.values(), key=lambda x: x["source"])


def completeness(index, country_index, sectors):
    """Per-sector source/file/byte counts (manifests excluded) and
    per-country snapshot-join presence. Country x sector cell truth
    requires a join check per bulk file, so cells are labelled
    'not_joined' rather than invented."""
    per_sector = {}
    for sector in sectors:
        files = [e for e in index.get("entries", [])
                 if sector in e.get("sectors", [])
                 and "manifest" not in e["path"]]
        per_sector[sector] = {
            "sources": sorted({e["source"] for e in files}),
            "files": len(files), "bytes": sum(e["bytes"] for e in files),
            "non_empty": bool(files)}
    per_country = {}
    for c in country_index.get("countries", []):
        known = sum(1 for v in (c.get("latest_values") or {}).values() if v)
        per_country[c["name"]] = {
            "snapshot_series_present": known, "snapshot_series_total": 12,
            "sector_cells": "not_joined - bulk join check owed per file"}
    return {"per_sector": per_sector, "per_country": per_country,
            "sectors_non_empty": sum(1 for v in per_sector.values()
                                     if v["non_empty"]),
            "sectors_total": len(sectors)}


# --- diffs / revision impact -----------------------------------------
def world_change_diff(old_manifest, new_manifest):
    """Diff two snapshot manifests' files maps."""
    old, new = old_manifest.get("files", {}), new_manifest.get("files", {})
    return {"added": sorted(set(new) - set(old)),
            "removed": sorted(set(old) - set(new)),
            "changed": sorted(k for k in set(old) & set(new)
                              if old[k] != new[k]),
            "unchanged": sorted(k for k in set(old) & set(new)
                                if old[k] == new[k])}


def revision_impact(old_index, new_index):
    """Impact of a bulk-index revision: files/sources/bytes delta
    and per-source changes. Never overwrites: callers keep both."""
    def by_src(idx):
        out = {}
        for e in idx.get("entries", []):
            s = out.setdefault(e["source"], {"files": 0, "bytes": 0})
            s["files"] += 1
            s["bytes"] += e["bytes"]
        return out
    o, n = by_src(old_index), by_src(new_index)
    return {"files_delta": new_index.get("total_files", 0)
            - old_index.get("total_files", 0),
            "bytes_delta": new_index.get("total_bytes", 0)
            - old_index.get("total_bytes", 0),
            "sources_added": sorted(set(n) - set(o)),
            "sources_removed": sorted(set(o) - set(n)),
            "sources_changed": sorted(
                s for s in set(o) & set(n) if o[s] != n[s])}


# --- forecast seal + immutability + hash chain -----------------------
def forecast_seal(records):
    return sha256_bytes(canonical(records["forecast_format_demo"]))


def verify_forecast_seal(records, expected):
    """Recompute, never trust the stored string."""
    return hmac.compare_digest(forecast_seal(records), expected or "")


def manifest_digest(manifest):
    body = {k: v for k, v in manifest.items()
            if k not in ("manifest_sha256", "signature_hmac_sha256")}
    return sha256_bytes(canonical(body))


def chain_manifest(manifest, previous_manifest=None, signing_key=None):
    """Hash-chain to previous release; optional HMAC-SHA256 signature
    if the author supplies a key (never stored in repo). Without a
    key the result is hash-chained but UNSIGNED - labelled so."""
    out = dict(manifest)
    out["previous_manifest_sha256"] = (
        previous_manifest.get("manifest_sha256")
        if previous_manifest else None)
    out["signature_status"] = ("hmac_sha256_signed" if signing_key
                               else "unsigned_hash_chained_only")
    out.pop("signature_hmac_sha256", None)
    out["manifest_sha256"] = manifest_digest(out)
    if signing_key:
        out["signature_hmac_sha256"] = hmac.new(
            signing_key.encode(), out["manifest_sha256"].encode(),
            hashlib.sha256).hexdigest()
    return out


def verify_chain(manifest, previous_manifest=None, signing_key=None):
    errors = []
    if manifest.get("manifest_sha256") != manifest_digest(manifest):
        errors.append("manifest digest does not recompute")
    prev = (previous_manifest or {}).get("manifest_sha256")
    if manifest.get("previous_manifest_sha256") != prev:
        errors.append("previous_manifest_sha256 chain link mismatch")
    if signing_key:
        expect = hmac.new(signing_key.encode(),
                          manifest["manifest_sha256"].encode(),
                          hashlib.sha256).hexdigest()
        if not hmac.compare_digest(
                manifest.get("signature_hmac_sha256", ""), expect):
            errors.append("HMAC signature does not verify")
    return errors


def write_manifest_immutable(path, manifest):
    """Snapshot immutability: identical rewrite is a no-op; a
    different manifest at a sealed path is refused."""
    path = Path(path)
    text = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    if path.exists():
        if path.read_text() == text:
            return path
        raise FileExistsError(
            f"sealed snapshot is immutable, refusing to change {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


# --- reproducibility export + restore drill --------------------------
def export_repro_package(root, out_zip, include_bulk=False):
    """Deterministic zip: code/docs/data-index/report + a manifest
    with SHA-256 per file. NC quarantine is NEVER included; SA is
    excluded unless include_bulk and then kept under its own path
    with its notice. Bulk values excluded by default (index only),
    labelled in the package manifest."""
    root, out_zip = Path(root), Path(out_zip)
    skip_dirs = {".git", "__pycache__", "dist"}
    files = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or skip_dirs & set(p.relative_to(root).parts):
            continue
        rel = str(p.relative_to(root))
        if rel.startswith("data/quarantine_nc/"):
            continue
        if not include_bulk and (rel.startswith("data/bulk/")
                                 or rel.startswith("data/bulk_sa/")):
            continue
        if p.suffix in (".pyc",):
            continue
        files.append(rel)
    manifest = {"author": "KEYUR SHAILESHKUMAR PATEL",
                "label": "reproducibility package (NC quarantine excluded; "
                         "bulk values " +
                         ("included" if include_bulk else
                          "excluded, bulk_index.json only") + ")",
                "files": {rel: sha256_bytes((root / rel).read_bytes())
                          for rel in files}}
    manifest["manifest_sha256"] = manifest_digest(manifest)
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in files:
            info = zipfile.ZipInfo(rel, date_time=(2026, 12, 29, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, (root / rel).read_bytes())
        info = zipfile.ZipInfo("REPRO_MANIFEST.json",
                               date_time=(2026, 12, 29, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, json.dumps(manifest, indent=1, sort_keys=True))
    return manifest


def restore_drill(zip_path, dest):
    """Disaster-restore drill: extract to dest and verify every
    manifest hash. Returns (ok, errors, files_checked)."""
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    errors = []
    with zipfile.ZipFile(zip_path) as z:
        bad = [n for n in z.namelist()
               if n.startswith("/") or ".." in Path(n).parts]
        if bad:
            return False, [f"unsafe paths: {bad}"], 0
        z.extractall(dest)
    manifest = json.loads((dest / "REPRO_MANIFEST.json").read_text())
    if manifest.get("manifest_sha256") != manifest_digest(manifest):
        errors.append("repro manifest digest mismatch")
    for rel, expect in manifest["files"].items():
        p = dest / rel
        if not p.is_file():
            errors.append(f"missing after restore: {rel}")
        elif sha256_bytes(p.read_bytes()) != expect:
            errors.append(f"hash mismatch after restore: {rel}")
    return not errors, errors, len(manifest["files"])
