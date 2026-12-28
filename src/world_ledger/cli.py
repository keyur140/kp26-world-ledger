# KP26 World Ledger: command line interface.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# SPDX-License-Identifier: AGPL-3.0-only
# Dual-licensed: AGPL-3.0-only or commercial (see LICENSE, COMMERCIAL.md).
"""world-ledger command line.

Read-only unless a subcommand says otherwise: ingest-world-bank
writes data/indicators.json and calls the World Bank API; seal writes
snapshots/<month>/MANIFEST.json; chunk/shrink-pack/restore write only
the outputs named on the command line and refuse to overwrite.
"""
import argparse
import json
import sys
from pathlib import Path

from . import __version__
from . import chunks as chunks_mod
from . import countries as countries_mod
from . import forecast as forecast_mod
from . import ingest as ingest_mod
from . import retrieval as retrieval_mod
from . import snapshot as snapshot_mod
from . import storage as storage_mod
from . import study as study_mod
from . import validate as validate_mod


def _root(args) -> Path:
    if getattr(args, "root", None):
        return Path(args.root)
    return validate_mod.find_root()


def _print_json(obj):
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def cmd_validate(args) -> int:
    errors, summary = validate_mod.validate_root(_root(args))
    if errors:
        print("INVALID:")
        for error in errors:
            print(" -", error)
        return 1
    print("VALID " + " ".join(f"{k}={v}" for k, v in summary.items()))
    return 0


def cmd_ingest_world_bank(args) -> int:
    try:
        return ingest_mod.ingest_world_bank(
            _root(args), offline_fixture=args.offline_fixture)
    except PermissionError as exc:
        print(str(exc), file=sys.stderr)
        return 2


def cmd_snapshot(args) -> int:
    root = _root(args)
    if args.manifest:
        manifest = Path(args.manifest)
    elif args.month:
        manifest = root / "snapshots" / args.month / "MANIFEST.json"
    else:
        manifest = snapshot_mod.latest_manifest(root)
        if manifest is None:
            print("no snapshot manifest found under snapshots/",
                  file=sys.stderr)
            return 2
    errors = snapshot_mod.verify_manifest(root, manifest)
    if errors:
        print(f"SEAL BROKEN {manifest}:")
        for error in errors:
            print(" -", error)
        return 1
    data = json.loads(manifest.read_text(encoding="utf-8"))
    print(f"SEAL OK {manifest} month={data.get('month')} "
          f"files={len(data.get('files', {}))} "
          f"manifest_sha256={data.get('manifest_sha256')}")
    return 0


def cmd_seal(args) -> int:
    out = snapshot_mod.seal_month(_root(args), args.month)
    data = json.loads(out.read_text(encoding="utf-8"))
    print(f"sealed {out}")
    print(data["manifest_sha256"])
    return 0


def cmd_chunk(args) -> int:
    store = chunks_mod.ChunkStore(args.store)
    manifest = chunks_mod.chunk_file(args.file, store,
                                     chunk_size=args.chunk_size)
    if args.manifest:
        chunks_mod.write_manifest(manifest, args.manifest,
                                  force=args.force)
        print(f"manifest {args.manifest} chunks={len(manifest['chunks'])} "
              f"new={manifest['new_chunks_stored']} "
              f"merkle_root={manifest['merkle_root']}")
    else:
        _print_json(manifest)
    return 0


def cmd_shrink_pack(args) -> int:
    report = storage_mod.pack_file(args.file, args.out, codec=args.codec,
                                   force=args.force)
    _print_json(report)
    return 0


def cmd_restore(args) -> int:
    src = Path(args.input)
    try:
        head = json.loads(src.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        head = {}
    if head.get("format") == chunks_mod.MANIFEST_FORMAT:
        if not args.store:
            print("chunk manifest restore needs --store DIR",
                  file=sys.stderr)
            return 2
        out = chunks_mod.restore_manifest(
            head, chunks_mod.ChunkStore(args.store), args.out,
            force=args.force)
        print(f"restored {out} sha256={head.get('sha256')}")
        return 0
    report = storage_mod.unpack_file(src, args.out, force=args.force)
    _print_json(report)
    return 0


def cmd_query(args) -> int:
    index = retrieval_mod.LedgerIndex.from_root(_root(args))
    _print_json(index.query(text=args.text, country=args.country,
                            sector=args.sector,
                            claim_type=args.claim_type, limit=args.limit))
    return 0


def cmd_countries(args) -> int:
    index = countries_mod.build_country_index(_root(args))
    rows = countries_mod.search(index, args.search or "",
                                args.continent or "")
    if args.json:
        _print_json(rows)
    else:
        for e in rows:
            star = " ★ special focus" if e["special_focus"] else ""
            print(f"{e['name']} ({e['code_alpha2']}) · "
                  f"{e['continent_primary']} · Tier "
                  f"{e['coverage_tier']}{star} · latest: "
                  f"{e['latest_status']}")
        print(f"{len(rows)} of {index['frame_entries']} entries")
    return 0


def cmd_country(args) -> int:
    index = countries_mod.build_country_index(_root(args))
    rows = countries_mod.find(index, args.name)
    if not rows:
        print(f"unknown country: {args.name}", file=sys.stderr)
        return 2
    _print_json(rows[0] if len(rows) == 1 else rows)
    return 0


def cmd_forecast_score(args) -> int:
    try:
        if args.file:
            entries = json.loads(Path(args.file).read_text(
                encoding="utf-8"))
            if isinstance(entries, dict):
                entries = entries.get("forecasts", [entries])
            _print_json(forecast_mod.score_entries(entries))
        else:
            if args.probability is None or args.outcome is None:
                print("give --file, or both --probability and --outcome",
                      file=sys.stderr)
                return 2
            _print_json(forecast_mod.score_forecast(
                args.probability, args.outcome, args.baseline))
    except ValueError as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 2
    return 0


def cmd_study_check(args) -> int:
    report = study_mod.verify_protocol(_root(args))
    _print_json(report)
    return 0 if report["ok"] else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="world-ledger",
        description="KP26 World Ledger: validate, ingest, seal, chunk, "
                    "pack, query and score a checkable world-decision "
                    "ledger. Author: KEYUR SHAILESHKUMAR PATEL.")
    parser.add_argument("--version", action="version",
                        version=f"world-ledger {__version__}")
    sub = parser.add_subparsers(dest="command", metavar="command")

    def add_root(p):
        p.add_argument("--root", metavar="DIR",
                       help="project root (default: search upward "
                            "from the current directory)")

    p = sub.add_parser("validate", help="validate records, registry, "
                       "storage and indicators via tools/monthly_update.py")
    add_root(p)
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("ingest-world-bank",
                       help="licence-gated World Bank ingest; WRITES "
                            "data/indicators.json and calls the API")
    add_root(p)
    p.add_argument("--offline-fixture", action="store_true",
                   help="passed to the tool, which refuses rather than "
                        "fabricating fixture data")
    p.set_defaults(func=cmd_ingest_world_bank)

    p = sub.add_parser("snapshot", help="verify a sealed snapshot "
                       "manifest (read-only)")
    add_root(p)
    p.add_argument("--month", metavar="YYYY-MM",
                   help="snapshot month (default: latest sealed)")
    p.add_argument("--manifest", metavar="PATH",
                   help="manifest path (overrides --month)")
    p.set_defaults(func=cmd_snapshot)

    p = sub.add_parser("seal", help="validate, then seal a month into "
                       "snapshots/<month>/MANIFEST.json (writes)")
    add_root(p)
    p.add_argument("month", metavar="YYYY-MM")
    p.set_defaults(func=cmd_seal)

    p = sub.add_parser("chunk", help="store a file as content-addressed "
                       "chunks with dedupe and a Merkle root")
    p.add_argument("file")
    p.add_argument("--store", required=True, metavar="DIR",
                   help="chunk store directory")
    p.add_argument("--chunk-size", type=int,
                   default=chunks_mod.DEFAULT_CHUNK_SIZE)
    p.add_argument("--manifest", metavar="PATH",
                   help="write the chunk manifest here (default: print)")
    p.add_argument("--force", action="store_true",
                   help="overwrite an existing manifest")
    p.set_defaults(func=cmd_chunk)

    p = sub.add_parser("shrink-pack", help="exact pack (brotli if "
                       "available, else gzip) with a SHA-256 gate")
    p.add_argument("file")
    p.add_argument("--out", required=True, metavar="PATH")
    p.add_argument("--codec", choices=["auto", "brotli", "gzip"],
                   default="auto")
    p.add_argument("--force", action="store_true",
                   help="overwrite an existing output")
    p.set_defaults(func=cmd_shrink_pack)

    p = sub.add_parser("restore", help="restore a shrink-pack or a "
                       "chunk manifest, gated on SHA-256")
    p.add_argument("input", help="pack file or chunk manifest JSON")
    p.add_argument("--out", required=True, metavar="PATH")
    p.add_argument("--store", metavar="DIR",
                   help="chunk store (needed for chunk manifests)")
    p.add_argument("--force", action="store_true",
                   help="overwrite an existing output")
    p.set_defaults(func=cmd_restore)

    p = sub.add_parser("query", aliases=["index"],
                       help="query the in-memory index of countries, "
                            "records and indicators")
    add_root(p)
    p.add_argument("text", nargs="?", help="substring to search for")
    p.add_argument("--country", metavar="CODE_OR_NAME")
    p.add_argument("--sector")
    p.add_argument("--claim-type")
    p.add_argument("--limit", type=int, default=20)
    p.set_defaults(func=cmd_query)

    p = sub.add_parser("countries",
                       help="list every country by name (249), "
                            "grouped/searchable; India special focus")
    add_root(p)
    p.add_argument("--search", metavar="TEXT")
    p.add_argument("--continent", metavar="NAME")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_countries)

    p = sub.add_parser("country",
                       help="one country by name or code, with "
                            "latest snapshot values or unknown")
    add_root(p)
    p.add_argument("name", metavar="NAME_OR_CODE")
    p.set_defaults(func=cmd_country)

    p = sub.add_parser("forecast-score",
                       help="Brier/log score vs baseline; demo "
                            "(null probability) forecasts are refused")
    p.add_argument("--probability", type=float)
    p.add_argument("--outcome", type=int, choices=[0, 1])
    p.add_argument("--baseline", type=float,
                   help="baseline probability to score against")
    p.add_argument("--file", metavar="PATH",
                   help="JSON list of resolved forecast entries")
    p.set_defaults(func=cmd_forecast_score)

    p = sub.add_parser("study-check",
                       help="verify exploratory/PROTOCOL.md against "
                            "its SHA-256 seal (read-only)")
    add_root(p)
    p.set_defaults(func=cmd_study_check)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 2
    try:
        return args.func(args)
    except (FileNotFoundError, FileExistsError, ValueError,
            RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
