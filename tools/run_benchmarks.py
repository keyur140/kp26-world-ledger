# KP26 World Ledger: honest measured benchmarks.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""Measure this build on this machine; claim nothing beyond it.

Every timing is a median of repeated runs with the repeat count
recorded. No comparison against other systems is made or implied:
there is no matched-input competitor run here, so none is claimed.
Forecast numbers are read from the sealed-protocol Run A results,
not recomputed into a stronger claim.
"""
import gzip
import hashlib
import json
import os
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from world_ledger.chunks import ChunkStore, chunk_file, restore_manifest  # noqa: E402
from world_ledger.countries import find, search  # noqa: E402
from world_ledger.storage import brotli_available, pack_bytes, unpack_bytes  # noqa: E402


def timed(fn, repeats):
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        result = fn()
        samples.append(time.perf_counter() - start)
    return result, {
        "repeats": repeats,
        "median_seconds": round(statistics.median(samples), 6),
        "min_seconds": round(min(samples), 6),
        "max_seconds": round(max(samples), 6),
    }


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def storage_row(rel):
    data = (ROOT / rel).read_bytes()
    row = {"file": rel, "bytes": len(data),
           "sha256": hashlib.sha256(data).hexdigest()}
    for codec in ("gzip", "brotli"):
        if codec == "brotli" and not brotli_available():
            row[codec] = None
            continue
        packed, timing = timed(lambda c=codec: pack_bytes(data, rel, c), 3)
        restored, rt = timed(lambda p=packed: unpack_bytes(p), 3)
        row[codec] = {
            "packed_envelope_bytes": len(packed),
            "ratio_original_over_packed": round(len(data) / len(packed), 3),
            "pack_median_seconds": timing["median_seconds"],
            "restore_median_seconds": rt["median_seconds"],
            "restore_sha256_match": hashlib.sha256(restored).hexdigest()
            == row["sha256"],
        }
    return row


def main():
    results = {
        "author": "KEYUR SHAILESHKUMAR PATEL",
        "label": "measured_benchmarks_exploratory_build",
        "measured_at_utc": datetime.now(timezone.utc).isoformat(),
        "machine": {
            "platform": platform.platform(),
            "python": platform.python_version(),
            "cpu_count_logical": os.cpu_count(),
            "processor": platform.processor() or "not reported by platform",
        },
        "method": (
            "Median of repeated runs on this machine only; repeat counts "
            "recorded per row. Warm filesystem cache (files already read "
            "in this session). No competitor system was run on matched "
            "inputs, so no comparative claim is made."),
        "limits": [
            "Single machine, single run day; timings will differ elsewhere.",
            "Phone/browser rendering and PWA install not measured here.",
            "Forecast rows are Run A exploratory baseline checks, not live skill.",
            "Compression ratios are for these exact files; real records "
            "compress only as far as their entropy allows.",
        ],
    }

    # Validator wall time (subprocess, as a user runs it).
    def run_validator():
        proc = subprocess.run(
            [sys.executable, "tools/monthly_update.py", "--validate"],
            cwd=ROOT, capture_output=True, text=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        return proc.stdout.strip()
    out, timing = timed(run_validator, 5)
    results["validator"] = {"command": "python3 tools/monthly_update.py --validate",
                            "output": out, **timing}

    # Test count (discovery only; suite duration measured separately
    # by whoever runs it, to avoid recursive benchmarking).
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests",
         "--list"], cwd=ROOT, capture_output=True, text=True)
    # --list unsupported on some versions: fall back to loader count.
    if proc.returncode != 0:
        code = ("import unittest; s=unittest.TestLoader().discover('tests');"
                "print(s.countTestCases())")
        proc = subprocess.run([sys.executable, "-c", code], cwd=ROOT,
                              capture_output=True, text=True)
        count = int(proc.stdout.strip())
    else:
        count = len([l for l in proc.stdout.splitlines() if l.strip()])
    results["tests"] = {"discovered_test_cases": count,
                        "note": "Count only here; pass/fail from the suite run."}

    # Country search / query latency over the 249-entry index.
    index = load("data/country_index.json")
    queries = ["India", "Pakistan", "United", "IN", "germany", "zz-no-match"]
    per_query = {}
    for q in queries:
        hits, timing = timed(lambda q=q: search(index, q), 200)
        per_query[q] = {"hits": len(hits),
                        "median_microseconds":
                            round(timing["median_seconds"] * 1e6, 2)}
    found, timing = timed(lambda: find(index, "India"), 200)
    results["country_search"] = {
        "index_entries": index["frame_entries"],
        "search_per_query": per_query,
        "find_india": {"hits": len(found),
                       "median_microseconds":
                           round(timing["median_seconds"] * 1e6, 2)},
        "repeats_per_query": 200,
    }

    # Snapshot load (read + JSON parse).
    snap_path = ROOT / "data/world_snapshot.json"
    snap, timing = timed(
        lambda: json.loads(snap_path.read_text(encoding="utf-8")), 5)
    results["snapshot_load"] = {
        "file": "data/world_snapshot.json",
        "bytes": snap_path.stat().st_size,
        "entities": len(snap["entities"]), "series": len(snap["series"]),
        **timing}

    # Chunk dedupe + restore hash on the snapshot file.
    with tempfile.TemporaryDirectory() as tmp:
        store = ChunkStore(Path(tmp) / "store")
        manifest, timing = timed(
            lambda: chunk_file(snap_path, store), 1)
        # Second put of identical bytes must store zero new chunks.
        _, new_second = store.put(snap_path.read_bytes())
        out_path = Path(tmp) / "restored.json"
        restore_manifest(manifest, store, out_path)
        restored_hash = hashlib.sha256(out_path.read_bytes()).hexdigest()
    total_chunks = len(manifest["chunks"])
    unique_chunks = len(set(manifest["chunks"]))
    results["chunk_store"] = {
        "file": "data/world_snapshot.json",
        "chunk_size_bytes": manifest["chunk_size"],
        "chunks_total": total_chunks, "chunks_unique": unique_chunks,
        "duplicate_chunks_within_file": total_chunks - unique_chunks,
        "new_chunks_on_identical_reput": new_second,
        "merkle_root": manifest["merkle_root"],
        "restore_sha256_match": restored_hash == manifest["sha256"],
        "chunk_median_seconds": timing["median_seconds"],
        "note": "Dedupe saving depends on repeated content; this file "
                "is measured as-is, not extrapolated.",
    }

    # Storage ratios + restore hash per key file.
    results["storage"] = [storage_row(rel) for rel in (
        "data/world_snapshot.json", "data/records.json",
        "data/country_index.json", "app/data.js")]

    # UI data size.
    ui = ROOT / "app/data.js"
    ui_bytes = ui.read_bytes()
    results["ui_data"] = {
        "file": "app/data.js", "bytes": len(ui_bytes),
        "gzip_bytes": len(gzip.compress(ui_bytes, mtime=0)),
        "note": "Offline UI payload as shipped in this build; browser "
                "parse/render time not measured here."}

    # Coverage / missingness (read from sealed summary, not recomputed
    # into a new claim).
    summary = load("data/world_summary.json")
    results["coverage"] = {
        **summary["coverage"],
        "country_frame_entries": index["frame_entries"],
        "entries_with_latest_values": index["entries_with_latest_values"],
        "entries_unknown_latest": index["entries_unknown_latest"],
        "special_focus": index["special_focus_names"],
    }

    # Forecast scoring vs baselines: Run A sealed-protocol results.
    run_a = load("study/run_a_till_2022/results.json")
    cells = run_a["forecast_style_checks"]["cells"]
    methods = {}
    for method in ("no_change", "drift", "log_drift"):
        present = [c for c in cells if method in c["methods"]]
        smapes = [c["methods"][method]["smape_pct"] for c in present
                  if c["methods"][method]["smape_pct"] is not None]
        dirs = [c["methods"][method]["direction_accuracy"] for c in present
                if c["methods"][method]["direction_accuracy"] is not None]
        methods[method] = {
            "cells_present": len(present),
            "cells_best_by_mae": sum(1 for c in cells
                                     if c["best_by_mae"] == method),
            "mean_smape_pct_unweighted_cells":
                round(statistics.mean(smapes), 3),
            "mean_direction_accuracy_unweighted_cells":
                round(statistics.mean(dirs), 4) if dirs else None,
        }
    results["forecast_run_a"] = {
        "label": "exploratory_baseline_checks_not_live_skill",
        "cells_reported": len(cells),
        "origins": run_a["forecast_style_checks"]["origins"],
        "horizons_years": run_a["forecast_style_checks"]["horizons_years"],
        "probabilities_issued": run_a["probabilities_issued"],
        "methods": methods,
        "honest_read": "No-change baseline best in most cells; naive "
                       "drift does not beat it here. Live sealed "
                       "forecasts must beat this bar to claim skill. "
                       "Method means cover different cell sets "
                       "(log_drift only where defined), so means are "
                       "not directly comparable across methods.",
    }

    out_dir = ROOT / "benchmarks"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8")
    (ROOT / "docs/BENCHMARKS.md").write_text(render_md(results),
                                             encoding="utf-8")
    print("benchmarks written: benchmarks/results.json docs/BENCHMARKS.md")
    return 0


def render_md(r):
    v, cs, sl, ck = (r["validator"], r["country_search"],
                     r["snapshot_load"], r["chunk_store"])
    cov, fa, ui = r["coverage"], r["forecast_run_a"], r["ui_data"]
    lines = [
        "# KP26 World Ledger — benchmarks (measured, honest)",
        "",
        "Author: KEYUR SHAILESHKUMAR PATEL · ORCID "
        "https://orcid.org/0009-0008-5261-043X",
        "Documents: CC BY 4.0. Code: AGPL-3.0-only or commercial.",
        "",
        f"Measured {r['measured_at_utc']} on {r['machine']['platform']}, "
        f"Python {r['machine']['python']}, "
        f"{r['machine']['cpu_count_logical']} logical CPUs. "
        "Recompute: `python3 tools/run_benchmarks.py` "
        "(writes `benchmarks/results.json` and this file).",
        "",
        f"**Method.** {r['method']}",
        "",
        "## Headline table",
        "",
        "| Benchmark | Measured result | Repeats |",
        "|---|---|---|",
        f"| Validator wall time | median {v['median_seconds']} s "
        f"(min {v['min_seconds']}, max {v['max_seconds']}) | {v['repeats']} |",
        f"| Test cases discovered | {r['tests']['discovered_test_cases']} | — |",
        f"| Country search (249 entries) | "
        + ", ".join(f"{q}: {d['median_microseconds']} µs/{d['hits']} hits"
                    for q, d in cs["search_per_query"].items())
        + f" | {cs['repeats_per_query']} each |",
        f"| Find India | {cs['find_india']['median_microseconds']} µs | "
        f"{cs['repeats_per_query']} |",
        f"| Snapshot load ({sl['bytes']:,} B, {sl['entities']} entities, "
        f"{sl['series']} series) | median {sl['median_seconds']} s | "
        f"{sl['repeats']} |",
        f"| Chunk store | {ck['chunks_total']} chunks, "
        f"{ck['chunks_unique']} unique, "
        f"{ck['duplicate_chunks_within_file']} duplicates in file, "
        f"{ck['new_chunks_on_identical_reput']} new on identical re-put, "
        f"restore hash match: {ck['restore_sha256_match']} | 1 |",
        f"| UI data payload | {ui['bytes']:,} B "
        f"(gzip {ui['gzip_bytes']:,} B) | — |",
        f"| Coverage | {cov['values_present']:,} values of "
        f"{cov['possible_cells']:,} cells, {cov['missing_pct']}% missing; "
        f"{cov['entries_with_latest_values']}/249 entries with latest "
        f"values, {cov['entries_unknown_latest']} unknown | — |",
        "",
        "## Storage ratios (exact files, restore hash gated)",
        "",
        "| File | Bytes | gzip ratio | brotli ratio | Restore hash |",
        "|---|---:|---:|---:|---|",
    ]
    for row in r["storage"]:
        def ratio(codec):
            return (f"×{row[codec]['ratio_original_over_packed']}"
                    if row[codec] else "not installed")
        match = all(row[c]["restore_sha256_match"]
                    for c in ("gzip", "brotli") if row[c])
        lines.append(f"| {row['file']} | {row['bytes']:,} | "
                     f"{ratio('gzip')} | {ratio('brotli')} | {match} |")
    lines += [
        "",
        "Ratios are original ÷ packed-envelope bytes for these exact "
        "files. Real records compress only as far as their entropy "
        "allows; no extreme ratio is claimed for real data.",
        "",
        "## Forecast scoring vs baselines (Run A, exploratory)",
        "",
        f"{fa['cells_reported']} series-horizon cells, origins "
        f"{fa['origins']}, horizons {fa['horizons_years']} years, "
        f"probabilities issued {fa['probabilities_issued']}. "
        "Means below are unweighted across cells (each cell counts once, "
        "regardless of its n).",
        "",
        "| Method | Cells present | Cells best by MAE | Mean sMAPE % | "
        "Mean direction accuracy |",
        "|---|---:|---:|---:|---:|",
    ]
    for method, d in fa["methods"].items():
        lines.append(
            f"| {method} | {d['cells_present']} | "
            f"{d['cells_best_by_mae']} | "
            f"{d['mean_smape_pct_unweighted_cells']} | "
            f"{d['mean_direction_accuracy_unweighted_cells']} |")
    lines += [
        "",
        f"**Honest read.** {fa['honest_read']}",
        "",
        "## Limits",
        "",
    ]
    lines += [f"- {limit}" for limit in r["limits"]]
    lines += [
        "- Validator output at measurement: `" + v["output"] + "`.",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())
