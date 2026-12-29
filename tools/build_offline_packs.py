# KP26 World Ledger: offline packs / download builder.
# Author: KEYUR SHAILESHKUMAR PATEL. SPDX-License-Identifier: AGPL-3.0-only
"""Build an offline pack (zip) by country or sector: report page(s),
bulk_index slice with hashes/licences, sector matrix. Bulk value files
are listed, not copied, unless --with-data (then only licence-clear
bulk/SA files for that sector; NC quarantine NEVER included)."""
import argparse, json, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def pack(kind, key, out, with_data=False):
    index = json.loads((ROOT / "data/bulk_index.json").read_text())
    if kind == "sector":
        entries = [e for e in index["entries"] if key in e["sectors"]
                   and e["bucket"] != "quarantine_nc"]
        pages = [ROOT / "docs/SECTOR_COMPLETENESS.md", ROOT / "report/index.md"]
    else:
        entries = [e for e in index["entries"] if e["bucket"] != "quarantine_nc"]
        pages = [ROOT / f"report/countries/{key}.md", ROOT / "report/index.md"]
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in pages:
            if p.is_file(): z.write(p, p.name)
        z.writestr("bulk_index_slice.json", json.dumps(
            {"kind": kind, "key": key, "nc_excluded": True,
             "entries": entries}, indent=1))
        z.writestr("README_PACK.md",
                   f"# Offline pack {kind}={key}\nAuthor: KEYUR "
                   "SHAILESHKUMAR PATEL. NC quarantine excluded. "
                   "Verify every file against sha256 in "
                   "bulk_index_slice.json. OSF HELD.\n")
        if with_data and kind == "sector":
            for e in entries:
                if "manifest" not in e["path"]:
                    z.write(ROOT / e["path"], e["path"])
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sector"); ap.add_argument("--country")
    ap.add_argument("--out", required=True); ap.add_argument("--with-data", action="store_true")
    a = ap.parse_args()
    if bool(a.sector) == bool(a.country):
        raise SystemExit("give exactly one of --sector / --country (slug)")
    out = pack("sector" if a.sector else "country",
               a.sector or a.country, a.out, a.with_data)
    print(f"pack={out} bytes={Path(out).stat().st_size}")

if __name__ == "__main__":
    main()
