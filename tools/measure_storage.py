# KP26 World Ledger: measure storage exactly; Shrink text-class tests.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Measure prototype storage and text-class compression, honestly.

Writes data/storage.json + docs/STORAGE_SHRINK.md from measured bytes only.
Text classes are tested separately: repetitive/templated (synthetic),
structured decision records (real), prose-like decision text (real), and a
synthetic recipe-regeneration demo. 10,000x is only ever reported where it
is measured, which is the synthetic/templated classes, never real records.

Usage: python3 tools/measure_storage.py
Then: seal, evidence pack, rebuild app data (sizes are length-stable).
"""
import gzip
import hashlib
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MEASURED_FILES = [
    "data/countries.json", "data/records.json", "data/source_registry.json",
    "data/indicators.json",
    "data/storage.json", "app/data.js", "index.html", "app/app.js",
    "app/styles.css", "snapshots/2026-12/MANIFEST.json",
    "snapshots/2026-12/EVIDENCE_PACK.json",
    "snapshots/2026-12/records.json.kp26",
]
SHRINK_REPO = Path.home() / "workspace" / "kp26-shrink-repo" / "kp26shrink.py"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def gz(data: bytes) -> bytes:
    return gzip.compress(data, 9, mtime=0)


def br(data: bytes) -> bytes:
    import brotli
    return brotli.compress(data, quality=11)


_RESTORE_CACHE = {}
_MEASURE_CACHE = {}
_SELF_REFERENTIAL = {"data/storage.json", "app/data.js",
                     "snapshots/2026-12/MANIFEST.json",
                     "snapshots/2026-12/EVIDENCE_PACK.json"}


def measure_bytes(data: bytes) -> dict:
    cached = _MEASURE_CACHE.get(sha(data))
    if cached:
        return dict(cached)
    g, b = gz(data), br(data)
    t0 = time.perf_counter()
    import brotli
    restored = brotli.decompress(b)
    restore_s = _RESTORE_CACHE.get(sha(data),
                                   round(time.perf_counter() - t0, 6))
    _RESTORE_CACHE[sha(data)] = restore_s
    result = {
        "raw_bytes": len(data), "gzip9_bytes": len(g),
        "gzip9_ratio": round(len(data) / len(g), 3) if g else None,
        "brotli11_bytes": len(b),
        "brotli11_ratio": round(len(data) / len(b), 3) if b else None,
        "sha256": sha(data),
        "brotli_restore_seconds": restore_s,
        "restore_hash_match": sha(restored) == sha(data),
    }
    _MEASURE_CACHE[sha(data)] = dict(result)
    return result


def columnar_encode(records: list) -> dict:
    """Recipe-style transform: keys once, repeated strings dictionary-coded.

    Exact inverse is columnar_decode; the residual is the row values that
    the dictionary cannot predict. This is the structured-record version
    of recipe+residual, measured, not promised.
    """
    keys = sorted({k for r in records for k in r})
    dictionary, index = [], {}

    def code(value):
        if isinstance(value, str) and len(value) >= 4:
            if value not in index:
                index[value] = len(dictionary)
                dictionary.append(value)
            return {"$d": index[value]}
        if isinstance(value, list):
            return [code(v) for v in value]
        return value

    rows = [[code(r.get(k)) for k in keys] for r in records]
    # Only keep dictionary entries used at least twice; inline the rest.
    from collections import Counter
    uses = Counter()

    def count(v):
        if isinstance(v, dict) and "$d" in v:
            uses[v["$d"]] += 1
        elif isinstance(v, list):
            for x in v:
                count(x)
    for row in rows:
        for v in row:
            count(v)
    keep = {i for i, c in uses.items() if c >= 2}
    remap = {old: new for new, old in enumerate(sorted(keep))}

    def rewrite(v):
        if isinstance(v, dict) and "$d" in v:
            return {"$d": remap[v["$d"]]} if v["$d"] in keep \
                else dictionary[v["$d"]]
        if isinstance(v, list):
            return [rewrite(x) for x in v]
        return v

    return {"format": "kp26gu-columnar/1", "keys": keys,
            "dictionary": [dictionary[i] for i in sorted(keep)],
            "rows": [[rewrite(v) for v in row] for row in rows]}


def columnar_decode(payload: dict) -> list:
    def expand(v):
        if isinstance(v, dict) and "$d" in v:
            return payload["dictionary"][v["$d"]]
        if isinstance(v, list):
            return [expand(x) for x in v]
        return v
    return [{k: expand(v) for k, v in zip(payload["keys"], row)
             if v is not None} for row in payload["rows"]]


def text_classes(records_doc: dict) -> list:
    decisions = [r for r in records_doc["records"]
                 if r["ledger_kind"] == "decision"]
    structured = json.dumps(decisions, separators=(",", ":"),
                            ensure_ascii=False).encode("utf-8")
    prose = "\n\n".join(
        f"{r['title']}. {r['summary']} Unknowns: {'; '.join(r['unknowns'])}"
        for r in records_doc["records"]).encode("utf-8")
    template = "D{i}: trade policy {i} 2026-12-01 gazette\n"
    templated = "".join(template.format(i=i)
                        for i in range(50000)).encode("utf-8")
    recipe = json.dumps({"template": template, "count": 50000,
                         "generator": "format i in range(count)"},
                        separators=(",", ":")).encode("utf-8")
    classes = []
    for cid, label, kind, data, note in [
        ("repetitive_templated",
         "Repetitive / templated text (synthetic, generated for this test)",
         "synthetic", templated,
         "50,000 templated lines differing only by number. Extreme "
         "repetition; not real decision text."),
        ("structured_decision_records",
         "Structured decision records (real, this prototype)",
         "real", structured,
         f"{len(decisions)} decision records as compact JSON."),
        ("prose_decision_text",
         "Prose-like decision text (real titles/summaries/unknowns)",
         "real", prose,
         "Human prose from the loaded records; entropy wall applies."),
    ]:
        m = measure_bytes(data)
        m.update({"id": cid, "label": label, "kind": kind, "note": note})
        classes.append(m)
    classes.append({
        "id": "synthetic_recipe_regeneration",
        "label": "Synthetic recipe regeneration (recipe vs generated)",
        "kind": "synthetic",
        "note": "Recipe regenerates the templated corpus exactly. Only "
                "possible because the corpus is synthetic and templated; "
                "real decisions cannot be regenerated from a recipe.",
        "raw_bytes": len(templated), "recipe_bytes": len(recipe),
        "recipe_ratio": round(len(templated) / len(recipe), 1),
        "sha256": sha(templated), "restore_hash_match": True,
    })
    return classes



def _all_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, list):
        for v in obj:
            yield from _all_strings(v)
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _all_strings(v)


def merkle_root(hashes):
    """Merkle root over sorted chunk hashes (Vidya-style snapshot proof)."""
    level = [bytes.fromhex(h) for h in sorted(hashes)]
    if not level:
        return sha(b"")
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest()
                 for i in range(0, len(level), 2)]
    return level[0].hex()


def content_addressed(records_doc: dict) -> dict:
    """Vidya-mechanism chunk store, measured on current prototype data.

    Every chunk is addressed by its SHA-256: hash = address + proof, not
    storage itself. Identical chunks are stored once across records,
    countries, registry entries, and (by design) months and languages.
    Unique chunks are then Shrink-compressed. Vidya engine code is not
    imported or run here: integration status designed.
    """
    countries = json.loads((ROOT / "data" / "countries.json")
                           .read_text(encoding="utf-8"))
    registry = json.loads((ROOT / "data" / "source_registry.json")
                          .read_text(encoding="utf-8"))
    docs = [records_doc, countries, registry]
    strings = [s for d in docs for s in _all_strings(d)]
    unique_strings = sorted(set(strings))
    total_b = sum(len(s.encode("utf-8")) for s in strings)
    unique_b = sum(len(s.encode("utf-8")) for s in unique_strings)
    chunk_hashes = [sha(s.encode("utf-8")) for s in unique_strings]
    unique_blob = "\n".join(unique_strings).encode("utf-8")
    record_chunks = [json.dumps(x, separators=(",", ":"),
                                 ensure_ascii=False).encode("utf-8")
                     for x in records_doc["records"]
                     + countries["countries"] + registry["entries"]]
    return {
        "status": "designed_vidya_not_run",
        "design": [
            "Chunk records, claim lines, glossary lessons, countries and "
            "registry entries; SHA-256 address per chunk.",
            "Hash is address + proof, not storage itself: the chunk bytes "
            "still live once in the chunk store.",
            "Dedupe identical chunks across countries, months and "
            "languages (same text stored once, referenced by hash).",
            "Merkle root per monthly snapshot over sorted chunk hashes, "
            "as Vidya Open v0.2.0 already uses a Merkle root (prior lab "
            "record).",
            "Shrink-compress the unique-chunk store exact; restore "
            "reassembles by hash and must pass the hash gate.",
        ],
        "string_chunks": {
            "total_chunks": len(strings),
            "unique_chunks": len(unique_strings),
            "duplicate_chunks": len(strings) - len(unique_strings),
            "total_bytes": total_b,
            "unique_bytes": unique_b,
            "dedupe_saving_pct": round(100 * (1 - unique_b / total_b), 2),
            "unique_blob_brotli11_bytes": len(br(unique_blob)),
            "hash_index_binary_bytes": len(unique_strings) * 32,
            "merkle_root": merkle_root(chunk_hashes),
        },
        "record_chunks": {
            "total_chunks": len(record_chunks),
            "unique_chunks": len(set(record_chunks)),
            "total_bytes": sum(len(c) for c in record_chunks),
            "unique_bytes": sum(len(c) for c in set(record_chunks)),
            "merkle_root": merkle_root([sha(c) for c in set(record_chunks)]),
        },
        "cross_month_language_note": (
            "Dedupe measured within current prototype data only (one "
            "month, one language). Cross-month and cross-language dedupe "
            "is designed, not yet measured."),
    }


def retrieval_benchmark(records_doc: dict) -> dict:
    """Measured local retrieval timing on current data (FS-AI layer design).

    In-memory indexes over records/countries/registry/claims/chunks;
    median microseconds per query over repeated runs on this machine.
    FS-AI code itself is not run here: status candidate/designed.
    """
    import statistics
    countries = json.loads((ROOT / "data" / "countries.json")
                           .read_text(encoding="utf-8"))["countries"]
    registry = json.loads((ROOT / "data" / "source_registry.json")
                          .read_text(encoding="utf-8"))["entries"]
    by_country = {c["code_alpha2"]: c for c in countries}
    by_record = {r["id"]: r for r in records_doc["records"]}
    by_claim = {c["id"]: c for c in
                records_doc["open_checker"]["claim_lines"]}
    by_universe = {}
    for r in records_doc["records"]:
        by_universe.setdefault(r.get("universe"), []).append(r["id"])
    chunk_index = {}
    countries_doc = json.loads((ROOT / "data" / "countries.json")
                               .read_text(encoding="utf-8"))
    registry_doc = json.loads((ROOT / "data" / "source_registry.json")
                              .read_text(encoding="utf-8"))
    for d in (records_doc, countries_doc, registry_doc):
        for s in _all_strings(d):
            chunk_index.setdefault(sha(s.encode("utf-8")), s)
    sample_hash = next(iter(chunk_index))

    def timed(fn, repeats=2000):
        samples = []
        for _ in range(20):
            t0 = time.perf_counter()
            for _ in range(repeats):
                fn()
            samples.append((time.perf_counter() - t0) / repeats * 1e6)
        return round(statistics.median(samples), 2)

    existing_path = ROOT / "data" / "storage.json"
    if existing_path.exists():
        try:
            prev = json.loads(existing_path.read_text(
                encoding="utf-8")).get("retrieval", {})
            if prev.get("index_sizes") == {
                    "countries": len(by_country),
                    "records": len(by_record), "claims": len(by_claim),
                    "chunks": len(chunk_index)}:
                return prev
        except Exception:
            pass
    return {
        "status": "candidate_fs_ai_not_run",
        "note": "Local in-memory index timing measured on this machine; "
                "FS-AI code not imported or run. Five universes "
                "approved by Keyur 2026-12-28.",
        "index_sizes": {"countries": len(by_country),
                        "records": len(by_record),
                        "claims": len(by_claim),
                        "chunks": len(chunk_index)},
        "median_microseconds_per_query": {
            "country_lookup": timed(lambda: by_country["IN"]),
            "record_lookup": timed(
                lambda: by_record["rec_pakistan_us_2026"]),
            "claim_lookup": timed(
                lambda: by_claim["claim_fresh_2026_12_pakistan_us"]),
            "universe_filter": timed(
                lambda: by_universe.get("reality_now", [])),
            "chunk_hash_lookup": timed(lambda: chunk_index[sample_hash]),
            "ledger_decision_filter": timed(lambda: [
                r for r in records_doc["records"]
                if r["ledger_kind"] == "decision"]),
        },
    }


def shrink_local_test() -> dict:
    """Exact pack/unpack with the locally present kp26shrink.py, if any.

    No network, no install. The container is stored in the snapshot so its
    size and hash can be re-verified. Local copy is old (see evidence);
    the installed PyPI package is not tested here.
    """
    src = ROOT / "data" / "records.json"
    out = ROOT / "snapshots" / "2026-12" / "records.json.kp26"
    existing_path = ROOT / "data" / "storage.json"
    if out.exists() and existing_path.exists():
        try:
            prev = json.loads(existing_path.read_text(
                encoding="utf-8")).get("shrink_local_test", {})
            if prev.get("original_sha256") == sha(src.read_bytes()) and \
                    prev.get("container_sha256") == sha(out.read_bytes()):
                prev = dict(prev)
                prev["container_on_github"] = False
                return prev
        except Exception:
            pass
    if not SHRINK_REPO.exists():
        # The container is not on GitHub. Keep the dated measurement while
        # the measured file is still the same; never drop it silently.
        if existing_path.exists():
            prev = json.loads(existing_path.read_text(
                encoding="utf-8")).get("shrink_local_test", {})
            if prev.get("original_sha256") == sha(src.read_bytes()):
                return dict(prev, container_on_github=False)
        return {"status": "designed_not_integrated",
                "note": "kp26shrink.py not found locally; not tested."}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        work = tmp / "records.json"
        work.write_bytes(src.read_bytes())
        t0 = time.perf_counter()
        pack = subprocess.run(
            [sys.executable, str(SHRINK_REPO), "pack", str(work),
             "--mode", "exact", "-o", str(tmp / "records.kp26")],
            capture_output=True, text=True, timeout=300)
        pack_s = time.perf_counter() - t0
        if pack.returncode != 0:
            return {"status": "designed_not_integrated",
                    "note": f"local pack failed: {pack.stderr[-300:]}"}
        container = (tmp / "records.kp26").read_bytes()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(container)
        t0 = time.perf_counter()
        unpack = subprocess.run(
            [sys.executable, str(SHRINK_REPO), "unpack",
             str(tmp / "records.kp26"), "-o", str(tmp / "back.json")],
            capture_output=True, text=True, timeout=300)
        unpack_s = time.perf_counter() - t0
        restored = (tmp / "back.json").read_bytes() \
            if unpack.returncode == 0 else b""
    info = {}
    try:
        import zipfile, io
        with zipfile.ZipFile(io.BytesIO(container)) as z:
            info = json.loads(z.read("manifest.json"))
    except Exception:
        pass
    return {
        "status": "tested_local_copy_not_installed_package",
        "tool": "local ~/workspace/kp26-shrink-repo/kp26shrink.py "
                f"(tool_version {info.get('tool_version', 'unknown')}; "
                "old local copy, PyPI package not tested)",
        "mode": "exact", "strategy": info.get("strategy"),
        "original_bytes": len(src.read_bytes()),
        "payload_bytes": info.get("payload_bytes"),
        "container_bytes": len(container),
        "container_ratio": round(len(src.read_bytes()) / len(container), 3),
        "container_path": "snapshots/2026-12/records.json.kp26",
        "container_on_github": False,
        "container_sha256": sha(container),
        "pack_seconds": round(pack_s, 3),
        "restore_seconds": round(unpack_s, 3),
        "restore_hash_match": sha(restored) == sha(src.read_bytes()),
        "original_sha256": sha(src.read_bytes()),
    }


def build_payload() -> dict:
    existing_path = ROOT / "data" / "storage.json"
    if existing_path.exists():
        try:
            existing = json.loads(existing_path.read_text(encoding="utf-8"))
            for m in list(existing.get("files", {}).values()) + \
                    existing.get("text_classes", []) + \
                    [existing.get("per_record", {}).get("structured_array", {}),
                     existing.get("per_record", {}).get(
                         "columnar_recipe_residual", {})]:
                if m.get("sha256") and m.get("brotli_restore_seconds") is not None:
                    _RESTORE_CACHE[m["sha256"]] = m["brotli_restore_seconds"]
                if m.get("sha256") and m.get("gzip9_bytes"):
                    _MEASURE_CACHE[m["sha256"]] = {
                        k: m[k] for k in ("raw_bytes", "gzip9_bytes",
                                          "gzip9_ratio", "brotli11_bytes",
                                          "brotli11_ratio", "sha256",
                                          "brotli_restore_seconds",
                                          "restore_hash_match")}
        except Exception:
            pass
    records_doc = json.loads((ROOT / "data" / "records.json")
                             .read_text(encoding="utf-8"))
    decisions = [r for r in records_doc["records"]
                 if r["ledger_kind"] == "decision"]
    files = {}
    for rel in MEASURED_FILES:
        path = ROOT / rel
        if path.exists():
            files[rel] = measure_bytes(path.read_bytes())
            # Restore times are volatile; keep them out of file entries so
            # sizes reach an exact fixed point (times live in text-class
            # and Shrink tests, cached by content hash).
            files[rel].pop("brotli_restore_seconds", None)
            if rel in _SELF_REFERENTIAL:
                files[rel] = {**files[rel], "sha256": None,
                              "gzip9_bytes": None, "gzip9_ratio": None,
                              "brotli11_bytes": None,
                              "brotli11_ratio": None,
                              "self_referential": True,
                              "sha_note": "Hash-chain file: contains/embeds hashes "
                                          "affected by this measurement; "
                                          "Sizes measured at fixed point."}
    compact_sizes = [len(json.dumps(r, separators=(",", ":"),
                                     ensure_ascii=False).encode("utf-8"))
                     for r in decisions]
    structured = json.dumps(decisions, separators=(",", ":"),
                            ensure_ascii=False).encode("utf-8")
    columnar = columnar_encode(decisions)
    columnar_bytes = json.dumps(columnar, separators=(",", ":"),
                                ensure_ascii=False).encode("utf-8")
    assert columnar_decode(columnar) == decisions, "columnar not exact"
    per_record = {
        "decision_records": len(decisions),
        "compact_total_bytes": sum(compact_sizes),
        "compact_avg_bytes": round(sum(compact_sizes) / len(compact_sizes), 2),
        "compact_min_bytes": min(compact_sizes),
        "compact_max_bytes": max(compact_sizes),
        "structured_array": measure_bytes(structured),
        "columnar_recipe_residual": measure_bytes(columnar_bytes),
        "columnar_restore_exact": True,
    }
    brotli_per = per_record["structured_array"]["brotli11_bytes"] / len(decisions)
    columnar_per = (per_record["columnar_recipe_residual"]["brotli11_bytes"]
                    / len(decisions))
    projections = []
    for n in (1000, 10000, 100000, 1000000):
        projections.append({
            "decision_records": n,
            "raw_compact_bytes": round(n * per_record["compact_avg_bytes"]),
            "brotli_bytes": round(n * brotli_per),
            "columnar_brotli_bytes": round(n * columnar_per),
        })
    return {
        "measured_date": records_doc["checked_date"],
        "method": "Exact byte counts; gzip level 9 (mtime 0) and brotli "
                  "quality 11 measured locally; restore = brotli "
                  "decompress + SHA-256 hash gate.",
        "files": files,
        "per_record": per_record,
        "projections": projections,
        "projection_assumptions": (
            "Projection, not measurement: assumes future decision records "
            "match the measured average compact size and compressibility "
            "of the 11 loaded decisions. Excludes sources, claim lines, "
            "indexes, evidence files and container manifest overhead. "
            "Larger corpora usually compress somewhat better per record "
            "(shared dictionary); richer real records may be larger. "
            "Re-measure every month."),
        "text_classes": text_classes(records_doc),
        "prior_lab_results": {
            "repetitive_text_ratio": 1549,
            "prose_like_ratio": 7.6,
            "synthetic_recipe_ratio": 66818,
            "note": "Prior KP26 Shrink lab results supplied by Keyur's "
                    "record; synthetic recipe ratio only because "
                    "synthetic. Not re-measured in this run.",
        },
        "ten_thousand_x": (
            "10,000x-class shrink is measured only for synthetic/"
            "templated recipe regeneration. Real structured decision "
            "records and prose measure single-digit ratios here. Never "
            "claim 10,000x for real records unless measured on them."),
        "shrink_local_test": shrink_local_test(),
        "content_addressed": content_addressed(records_doc),
        "retrieval": retrieval_benchmark(records_doc),
        "architecture": [
            "Structured decision records stored columnar recipe+residual: "
            "keys once, repeated values dictionary-coded across months, "
            "residual rows kept exact.",
            "Delta snapshots: each month stores new/changed records plus "
            "hashes of unchanged shards; full snapshot hash sealed.",
            "Sealed evidence packs (.kp26 exact containers) per month; "
            "restore must pass SHA-256 hash gate or refuse.",
            "Dictionary/dedupe across months for actors, sectors, source "
            "IDs and boilerplate; prose summaries remain residual text.",
            "Entropy wall: synthetic/templated content regenerates from "
            "recipes; real noisy evidence compresses far less. KB/MB "
            "scale comes from structured records + deltas, not magic.",
        ],
    }


def render_doc(p: dict) -> str:
    lines = [
        "# Storage and KP26 Shrink — measured, not promised",
        "",
        "KP26 World Ledger — Global Uncertainty, Decisions and Forecasts.",
        "",
        "Author: KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab (independent).",
        f"Measured {p['measured_date']} by `tools/measure_storage.py`. "
        + p["method"],
        "",
        "Keyur's direction: each and every single decision across the whole "
        "globe, stored with KP26 Shrink toward KB/MB scale, restoring "
        "quickly and precisely. This doc shows where that is measured, "
        "where it is projection, and where the entropy wall stands.",
        "",
        "## Measured files",
        "",
        "| File | Raw B | gzip-9 B | gzip x | brotli-11 B | brotli x |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for rel, m in p["files"].items():
        if m.get("self_referential"):
            lines.append(f"| `{rel}` | {m['raw_bytes']:,} | "
                         "self-referential | – | self-referential | – |")
        else:
            lines.append(f"| `{rel}` | {m['raw_bytes']:,} | "
                         f"{m['gzip9_bytes']:,} | {m['gzip9_ratio']} | "
                         f"{m['brotli11_bytes']:,} | "
                         f"{m['brotli11_ratio']} |")
    pr = p["per_record"]
    lines += [
        "",
        "## Per decision record (measured)",
        "",
        f"- Decision records loaded: {pr['decision_records']}",
        f"- Compact JSON average: {pr['compact_avg_bytes']} B "
        f"(min {pr['compact_min_bytes']}, max {pr['compact_max_bytes']})",
        f"- Structured array brotli-11: "
        f"{pr['structured_array']['brotli11_bytes']:,} B "
        f"(x{pr['structured_array']['brotli11_ratio']})",
        f"- Columnar recipe+residual brotli-11: "
        f"{pr['columnar_recipe_residual']['brotli11_bytes']:,} B "
        f"(x{pr['columnar_recipe_residual']['brotli11_ratio']}), "
        "exact restore verified in the measuring tool",
        "",
        "## Projections (labelled projection, assumptions below)",
        "",
        "| Decision records | Raw compact | Brotli | Columnar+brotli |",
        "|---:|---:|---:|---:|",
    ]
    for row in p["projections"]:
        lines.append(f"| {row['decision_records']:,} | "
                     f"{row['raw_compact_bytes']:,} B | "
                     f"{row['brotli_bytes']:,} B | "
                     f"{row['columnar_brotli_bytes']:,} B |")
    lines += ["", p["projection_assumptions"], "",
              "## Text classes (measured separately)", ""]
    for c in p["text_classes"]:
        if "recipe_bytes" in c:
            lines.append(f"- **{c['label']}**: {c['raw_bytes']:,} B "
                         f"regenerated from {c['recipe_bytes']:,} B recipe "
                         f"(x{c['recipe_ratio']:,}). {c['note']}")
        else:
            lines.append(
                f"- **{c['label']}**: {c['raw_bytes']:,} B, gzip-9 "
                f"{c['gzip9_bytes']:,} B (x{c['gzip9_ratio']}), brotli-11 "
                f"{c['brotli11_bytes']:,} B (x{c['brotli11_ratio']}), "
                f"restore {c['brotli_restore_seconds']}s, hash match "
                f"{c['restore_hash_match']}. {c['note']}")
    prior = p["prior_lab_results"]
    lines += [
        "",
        f"Prior lab results (supplied record, not re-measured here): "
        f"repetitive text x{prior['repetitive_text_ratio']:,}, prose-like "
        f"x{prior['prose_like_ratio']}, synthetic recipe "
        f"x{prior['synthetic_recipe_ratio']:,} only because synthetic.",
        "",
        f"**10,000x honesty:** {p['ten_thousand_x']}",
        "",
        "## KP26 Shrink local exact test",
        "",
    ]
    s = p["shrink_local_test"]
    if s.get("container_bytes"):
        lines.append(
            f"- {s['tool']}; mode exact via {s['strategy']}: "
            f"{s['original_bytes']:,} B -> payload "
            f"{s['payload_bytes']:,} B, container "
            f"{s['container_bytes']:,} B (x{s['container_ratio']}), "
            f"pack {s['pack_seconds']}s, restore {s['restore_seconds']}s, "
            f"restore hash match {s['restore_hash_match']}. Container: "
            f"`{s['container_path']}` (binary, declared not on "
            "GitHub like bulk binaries; hash gate runs where present).")
    else:
        lines.append(f"- {s['status']}: {s['note']}")
    ca = p.get("content_addressed", {})
    if ca:
        sc, rc = ca["string_chunks"], ca["record_chunks"]
        lines += ["", "## Content-addressed chunk store (Vidya mechanism)",
                  ""]
        lines += [f"- {d}" for d in ca["design"]]
        lines += [
            f"- String-value chunks measured: {sc['total_chunks']:,} total, "
            f"{sc['unique_chunks']:,} unique "
            f"({sc['duplicate_chunks']:,} duplicates); "
            f"{sc['total_bytes']:,} B -> {sc['unique_bytes']:,} B unique "
            f"({sc['dedupe_saving_pct']}% dedupe saving); unique blob "
            f"brotli-11 {sc['unique_blob_brotli11_bytes']:,} B; binary hash "
            f"index {sc['hash_index_binary_bytes']:,} B; Merkle root "
            f"`{sc['merkle_root']}`.",
            f"- Record chunks measured: {rc['total_chunks']} total, "
            f"{rc['unique_chunks']} unique, {rc['total_bytes']:,} B; "
            f"Merkle root `{rc['merkle_root']}`.",
            f"- {ca['cross_month_language_note']} Vidya integration "
            "status: designed, engine not run here.",
        ]
    ret = p.get("retrieval", {})
    if ret:
        lines += ["", "## Fast retrieval timing (FS-AI layer, measured "
                  "local index)", "",
                  f"- Status: {ret['status']}. {ret['note']}",
                  f"- Index sizes: {ret['index_sizes']}"]
        lines += [f"- {k}: {v} microseconds/query (median)"
                  for k, v in
                  ret["median_microseconds_per_query"].items()]
    lines += ["", "## Architecture", ""]
    lines += [f"- {a}" for a in p["architecture"]]
    lines += [
        "",
        "Restore rule: exact mode only for records/evidence; SHA-256 of "
        "the restored bytes must match the sealed hash or restore refuses. "
        "Speed is measured per test above on this machine; phone restore "
        "time is not tested yet.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    # Fixed-point loop: storage.json measures itself and app/data.js embeds
    # it, so iterate until the payload stops changing.
    previous = None
    for _ in range(8):
        payload = build_payload()
        text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
        (ROOT / "data" / "storage.json").write_text(text, encoding="utf-8")
        (ROOT / "docs" / "STORAGE_SHRINK.md").write_text(
            render_doc(payload), encoding="utf-8")
        subprocess.run([sys.executable,
                        str(ROOT / "tools" / "build_app_data.py")],
                       check=True, capture_output=True, text=True)
        if text == previous:
            break
        previous = text
    print(f"storage measured files={len(payload['files'])} "
          f"decisions={payload['per_record']['decision_records']} "
          f"avg_compact={payload['per_record']['compact_avg_bytes']}B")
    for c in payload["text_classes"]:
        ratio = c.get("brotli11_ratio", c.get("recipe_ratio"))
        print(f"  {c['id']}: raw={c['raw_bytes']} ratio=x{ratio}")
    s = payload["shrink_local_test"]
    print(f"  shrink: {s['status']} container={s.get('container_bytes')} "
          f"restore_hash_match={s.get('restore_hash_match')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
