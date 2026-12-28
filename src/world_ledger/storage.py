# KP26 World Ledger: exact pack/restore with a SHA-256 gate.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Exact pack/restore: brotli when available, gzip otherwise.

This is a plain, self-describing JSON envelope (codec, original size,
SHA-256, base64 payload). It is not the KP26 Shrink .kp26 container
and makes no compression-ratio claim: real records compress only as
far as their entropy allows. Restore decompresses, then refuses to
write anything unless size and SHA-256 match the envelope exactly.
"""
import base64
import gzip
import hashlib
import json
from pathlib import Path

PACK_FORMAT = "kp26-world-ledger-pack/1"

try:
    import brotli as _brotli
except ImportError:  # optional dependency; gzip is the fallback
    _brotli = None


def brotli_available() -> bool:
    return _brotli is not None


def _compress(data: bytes, codec: str) -> bytes:
    if codec == "brotli":
        if _brotli is None:
            raise RuntimeError(
                "brotli requested but not installed; install the "
                "optional extra (pip install 'kp26-world-ledger[brotli]') "
                "or use --codec gzip")
        return _brotli.compress(data)
    if codec == "gzip":
        return gzip.compress(data, mtime=0)
    raise ValueError(f"unknown codec: {codec!r} (use auto, brotli, gzip)")


def _decompress(payload: bytes, codec: str) -> bytes:
    if codec == "brotli":
        if _brotli is None:
            raise RuntimeError(
                "pack uses brotli but brotli is not installed; "
                "install the optional extra to restore it")
        return _brotli.decompress(payload)
    if codec == "gzip":
        return gzip.decompress(payload)
    raise ValueError(f"unknown codec in pack: {codec!r}")


def pack_bytes(data: bytes, name: str = "", codec: str = "auto") -> bytes:
    """Pack bytes into an envelope. codec=auto picks brotli when
    importable, else gzip; the chosen codec is recorded."""
    if codec == "auto":
        codec = "brotli" if _brotli is not None else "gzip"
    envelope = {
        "format": PACK_FORMAT,
        "name": name,
        "codec": codec,
        "original_size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "payload_b64": base64.b64encode(
            _compress(data, codec)).decode("ascii"),
    }
    return (json.dumps(envelope, indent=2) + "\n").encode("utf-8")


def unpack_bytes(packed: bytes) -> bytes:
    """Restore packed bytes, gated on size and SHA-256."""
    try:
        envelope = json.loads(packed.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"not a {PACK_FORMAT} pack: {exc}") from exc
    if envelope.get("format") != PACK_FORMAT:
        raise ValueError(
            f"not a {PACK_FORMAT} pack: format={envelope.get('format')!r}")
    payload = base64.b64decode(envelope["payload_b64"], validate=True)
    data = _decompress(payload, envelope.get("codec", ""))
    if len(data) != envelope.get("original_size"):
        raise ValueError(
            f"size gate failed: restored {len(data)} bytes, pack says "
            f"{envelope.get('original_size')}")
    if hashlib.sha256(data).hexdigest() != envelope.get("sha256"):
        raise ValueError("SHA-256 gate failed: restored bytes do not "
                         "match the pack; nothing written")
    return data


def pack_file(src, dst, codec: str = "auto", force: bool = False) -> dict:
    """Pack a file. Returns a small report dict with measured sizes."""
    src, dst = Path(src), Path(dst)
    if dst.exists() and not force:
        raise FileExistsError(f"refusing to overwrite {dst} "
                              "(pass force=True to replace it)")
    data = src.read_bytes()
    packed = pack_bytes(data, name=src.name, codec=codec)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(packed)
    envelope = json.loads(packed)
    return {"src": str(src), "dst": str(dst), "codec": envelope["codec"],
            "original_size": len(data), "packed_size": len(packed),
            "sha256": envelope["sha256"]}


def unpack_file(src, dst, force: bool = False) -> dict:
    """Restore a pack file. Writes only after the hash gate passes."""
    src, dst = Path(src), Path(dst)
    if dst.exists() and not force:
        raise FileExistsError(f"refusing to overwrite {dst} "
                              "(pass force=True to replace it)")
    data = unpack_bytes(src.read_bytes())
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    return {"src": str(src), "dst": str(dst), "restored_size": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}
