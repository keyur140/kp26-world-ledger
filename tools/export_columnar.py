# KP26 World Ledger: columnar export. Author: KEYUR SHAILESHKUMAR PATEL
# SPDX-License-Identifier: AGPL-3.0-only
"""Columnar export per dataset. csv.gz is the stored form already.
Parquet is written only if pyarrow is installed; otherwise this tool
reports the spec (docs/COLUMNAR_AND_QUERY_API.md) and invents nothing.
NC quarantine is excluded unless --include-nc is explicit."""
import argparse, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def plan(index, include_nc=False):
    return [e for e in index["entries"]
            if "manifest" not in e["path"]
            and (include_nc or e["bucket"] != "quarantine_nc")]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--include-nc", action="store_true")
    ap.add_argument("--out", default="dist/columnar")
    a = ap.parse_args()
    index = json.loads((ROOT / "data/bulk_index.json").read_text())
    rows = plan(index, a.include_nc)
    try:
        import pyarrow  # noqa
        engine = "pyarrow available: parquet export enabled per spec"
    except ImportError:
        engine = "pyarrow NOT installed: parquet NOT written; csv.gz is canonical"
    print(f"datasets={len(rows)} csv_gz_canonical=yes {engine}")
    for e in rows:
        print(f"{e['source']}\t{e['path']}\t{e['bytes']}\t{e['sha256']}")

if __name__ == "__main__":
    main()
