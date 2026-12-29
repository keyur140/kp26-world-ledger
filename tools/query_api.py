# KP26 World Ledger: local query API (spec in docs/COLUMNAR_AND_QUERY_API.md).
# Author: KEYUR SHAILESHKUMAR PATEL. SPDX-License-Identifier: AGPL-3.0-only
"""Local, read-only query over bulk_index + country_index + records.
No server is claimed; this is the reference implementation of the spec.
Unknown filters return empty + unknown flag, never invented rows."""
import argparse, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def query(sector=None, source=None, bucket=None, country=None, text=None):
    index = json.loads((ROOT / "data/bulk_index.json").read_text())
    rows = [e for e in index["entries"]
            if (not sector or sector in e["sectors"])
            and (not source or e["source"] == source)
            and (not bucket or e["bucket"] == bucket)
            and (not text or text.lower() in
                 f"{e['source']} {e['coverage']} {e['gap']}".lower())]
    result = {"count": len(rows), "unknown": len(rows) == 0,
              "entries": rows}
    if country:
        ci = json.loads((ROOT / "data/country_index.json").read_text())
        hit = [c for c in ci["countries"]
               if country.lower() in (c["name"].lower(), c["code_alpha2"].lower())]
        result["country"] = hit or "unknown"
    return result

def main():
    ap = argparse.ArgumentParser()
    for f in ("sector", "source", "bucket", "country", "text"):
        ap.add_argument(f"--{f}")
    a = ap.parse_args()
    print(json.dumps(query(a.sector, a.source, a.bucket, a.country, a.text),
                     indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
