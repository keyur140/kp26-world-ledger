# KP26 World Ledger: content-addressed chunk store with Merkle root.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Content-addressed chunks: dedupe by SHA-256, verify on the way out.

Each chunk is stored once under <store>/<first-2-hex>/<full-hash>.
Identical chunks across files are stored a single time. A file
manifest lists its chunk hashes in order plus the whole-file SHA-256
and a Merkle root over the chunk hashes, so restore can refuse any
chunk or file that does not hash back to the manifest.
"""
import hashlib
import json
from pathlib import Path

DEFAULT_CHUNK_SIZE = 65536
MANIFEST_FORMAT = "kp26-world-ledger-chunks/1"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def chunk_bytes(data: bytes, chunk_size: int = DEFAULT_CHUNK_SIZE) -> list:
    """Split data into (hash, chunk) pairs. Empty data: no chunks."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    return [(sha256_bytes(data[i:i + chunk_size]), data[i:i + chunk_size])
            for i in range(0, len(data), chunk_size)]


def merkle_root(hashes) -> str:
    """Merkle root over hex chunk hashes. An odd leaf is duplicated;
    an empty list roots at the SHA-256 of the empty string."""
    if not hashes:
        return sha256_bytes(b"")
    level = [bytes.fromhex(h) for h in hashes]
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest()
                 for i in range(0, len(level), 2)]
    return level[0].hex()


class ChunkStore:
    """A directory of chunks addressed by their SHA-256."""

    def __init__(self, root):
        self.root = Path(root)

    def _path(self, digest: str) -> Path:
        return self.root / digest[:2] / digest

    def has(self, digest: str) -> bool:
        return self._path(digest).is_file()

    def put(self, data: bytes, chunk_size: int = DEFAULT_CHUNK_SIZE):
        """Store data's chunks. Returns (hashes, new_chunk_count);
        chunks already present are not rewritten (dedupe)."""
        hashes, new = [], 0
        for digest, chunk in chunk_bytes(data, chunk_size):
            hashes.append(digest)
            path = self._path(digest)
            if not path.exists():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(chunk)
                new += 1
        return hashes, new

    def get_chunk(self, digest: str) -> bytes:
        path = self._path(digest)
        if not path.is_file():
            raise FileNotFoundError(f"chunk missing from store: {digest}")
        data = path.read_bytes()
        if sha256_bytes(data) != digest:
            raise ValueError(
                f"chunk {digest} is corrupt: stored bytes hash to "
                f"{sha256_bytes(data)}")
        return data

    def get(self, hashes) -> bytes:
        return b"".join(self.get_chunk(h) for h in hashes)


def chunk_file(path, store: ChunkStore,
               chunk_size: int = DEFAULT_CHUNK_SIZE) -> dict:
    """Chunk a file into the store and return its manifest dict."""
    path = Path(path)
    data = path.read_bytes()
    hashes, new = store.put(data, chunk_size)
    return {
        "format": MANIFEST_FORMAT,
        "name": path.name,
        "size": len(data),
        "sha256": sha256_bytes(data),
        "chunk_size": chunk_size,
        "chunks": hashes,
        "merkle_root": merkle_root(hashes),
        "new_chunks_stored": new,
    }


def restore_manifest(manifest: dict, store: ChunkStore, out,
                     force: bool = False) -> Path:
    """Reassemble a chunk manifest, gated on Merkle root, size and
    whole-file SHA-256. Writes only after every gate passes."""
    if manifest.get("format") != MANIFEST_FORMAT:
        raise ValueError(
            f"not a {MANIFEST_FORMAT} manifest: "
            f"format={manifest.get('format')!r}")
    hashes = manifest.get("chunks", [])
    if merkle_root(hashes) != manifest.get("merkle_root"):
        raise ValueError("Merkle root mismatch: chunk list was changed")
    data = store.get(hashes)
    if len(data) != manifest.get("size"):
        raise ValueError(
            f"size gate failed: restored {len(data)} bytes, "
            f"manifest says {manifest.get('size')}")
    if sha256_bytes(data) != manifest.get("sha256"):
        raise ValueError("SHA-256 gate failed: restored bytes do not "
                         "match the manifest; nothing written")
    out = Path(out)
    if out.exists() and not force:
        raise FileExistsError(f"refusing to overwrite {out} "
                              "(pass force=True to replace it)")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    return out


def write_manifest(manifest: dict, out, force: bool = False) -> Path:
    out = Path(out)
    if out.exists() and not force:
        raise FileExistsError(f"refusing to overwrite {out} "
                              "(pass force=True to replace it)")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return out
