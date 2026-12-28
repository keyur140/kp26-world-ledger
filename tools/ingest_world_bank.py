# KP26 World Ledger: first ingestion batch, World Bank WDI API only.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Ingest a small licence-verified indicator batch from the World Bank API.

Registry gate: `world_bank_wdi` is licence-verified (CC BY 4.0 default;
third-party series keep own terms). Per-series check therefore only allows
series whose metadata source organisation is the World Bank itself or
national-accounts official statistics. Third-party series (UN, IMF, ITU,
UNESCO, FAO, SIPRI, ILO, EDGAR, WTO...) are refused here until their own
terms are verified. Official API only, identified agent, no scraping.

Usage: python3 tools/ingest_world_bank.py [--offline-fixture]
Writes data/indicators.json with definitions, attribution, retrieval date,
API last-updated, values, missingness and labelled correlations.
"""
import argparse
import json
import math
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.worldbank.org/v2"
AGENT = ("KP26-World-Ledger-prototype/0.1 "
         "(private research; contact kp26.research.lab@gmail.com)")
ENTITIES = {"IND": "India", "PAK": "Pakistan", "WLD": "World"}
YEARS = (2000, 2024)
# code -> sector label used in the prototype
SERIES = {
    "NY.GDP.PCAP.CD": "economy",
    "NY.GDP.MKTP.KD.ZG": "economy",
    "NE.TRD.GNFS.ZS": "trade_economy",
    "EG.ELC.ACCS.ZS": "energy",
}
ALLOWED_SOURCE_MARKERS = ("World Bank", "Country official statistics")


def fetch_json(url: str, attempts: int = 4):
    import time
    last = None
    for attempt in range(attempts):
        req = urllib.request.Request(url, headers={"User-Agent": AGENT})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                if resp.status != 200:
                    raise RuntimeError(f"HTTP {resp.status} for {url}")
                return json.load(resp)
        except Exception as exc:  # polite retry, official API can be slow
            last = exc
            if attempt < attempts - 1:
                time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"fetch failed after {attempts} attempts: {url}: {last}")


def pearson(pairs):
    n = len(pairs)
    if n < 3:
        return None
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in pairs)
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx == 0 or syy == 0:
        return None
    return sxy / math.sqrt(sxx * syy)


def build(offline_fixture: bool = False) -> dict:
    registry = json.loads((ROOT / "data/source_registry.json").read_text())
    entry = next(e for e in registry["entries"] if e["id"] == "world_bank_wdi")
    if entry["licence_status"] != "verified":
        raise SystemExit("REFUSED: world_bank_wdi not licence-verified")
    indicators = []
    for code, sector in SERIES.items():
        meta_url = f"{API}/indicator/{code}?format=json"
        data_url = (f"{API}/country/{';'.join(ENTITIES)}/indicator/{code}"
                    f"?format=json&date={YEARS[0]}:{YEARS[1]}&per_page=200")
        meta = fetch_json(meta_url)[1][0]
        source_org = meta.get("sourceOrganization", "")
        if not any(m in source_org for m in ALLOWED_SOURCE_MARKERS):
            raise SystemExit(
                f"REFUSED {code}: third-party source not licence-verified: "
                f"{source_org[:120]}")
        payload = fetch_json(data_url)
        header, rows = payload[0], payload[1] or []
        values = {iso: {} for iso in ENTITIES}
        for row in rows:
            iso = row["countryiso3code"]
            if iso in values and row["value"] is not None:
                values[iso][int(row["date"])] = row["value"]
        missing = {iso: [y for y in range(YEARS[0], YEARS[1] + 1)
                         if y not in values[iso]] for iso in ENTITIES}
        indicators.append({
            "code": code,
            "name": meta["name"],
            "sector": sector,
            "definition_source_note": meta.get("sourceNote", ""),
            "source_organisation": source_org,
            "source_database": meta["source"]["value"],
            "licence": ("CC BY 4.0 (World Bank Data Catalog default; "
                        "per-series source checked, see source_organisation)"),
            "attribution": "World Bank, World Development Indicators",
            "api_url": data_url,
            "api_last_updated": header.get("lastupdated"),
            "values": {iso: {str(y): v for y, v in sorted(vals.items())}
                       for iso, vals in values.items()},
            "missing_years": missing,
            "latest": {iso: ({"year": max(vals), "value": vals[max(vals)]}
                             if vals else None)
                       for iso, vals in values.items()},
        })
    by_code = {i["code"]: i for i in indicators}
    correlations = []
    for iso in ENTITIES:
        for a, b in [("NY.GDP.PCAP.CD", "EG.ELC.ACCS.ZS"),
                     ("NE.TRD.GNFS.ZS", "NY.GDP.MKTP.KD.ZG"),
                     ("NY.GDP.PCAP.CD", "NE.TRD.GNFS.ZS")]:
            va = {int(y): v for y, v in by_code[a]["values"][iso].items()}
            vb = {int(y): v for y, v in by_code[b]["values"][iso].items()}
            years = sorted(set(va) & set(vb))
            r = pearson([(va[y], vb[y]) for y in years])
            correlations.append({
                "entity": iso, "series_a": a, "series_b": b,
                "pearson_r": None if r is None else round(r, 4),
                "n_years": len(years),
                "period": [years[0], years[-1]] if years else None,
                "label": "correlation_not_causation",
                "note": ("Annual time-series correlation; shared trends can "
                         "inflate r. No causal claim. Era split and "
                         "confounders not modelled in this exploratory batch."),
            })
    return {
        "author": "KEYUR SHAILESHKUMAR PATEL",
        "batch": "first_ingestion_world_bank_wdi",
        "status": "exploratory_ingested",
        "registry_source_id": "world_bank_wdi",
        "retrieved_date": date.today().isoformat(),
        "entities": ENTITIES,
        "year_range": list(YEARS),
        "indicators": indicators,
        "correlations": correlations,
        "honesty": ("Small first batch only: 4 series x India/Pakistan/World. "
                    "Third-party WDI series refused until own terms verified. "
                    "Values are as returned by the API on retrieved_date; "
                    "World Bank revises series, so re-fetch before quoting."),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline-fixture", action="store_true",
                        help="reserved; fails honestly, no fabricated data")
    args = parser.parse_args(argv)
    if args.offline_fixture:
        print("No fixture data fabricated. Run online against the official "
              "API or leave indicators unloaded and labelled unknown.")
        return 2
    out = build()
    path = ROOT / "data" / "indicators.json"
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")
    total = sum(len(v) for i in out["indicators"]
                for v in i["values"].values())
    print(f"indicators={len(out['indicators'])} values={total} "
          f"correlations={len(out['correlations'])} "
          f"retrieved={out['retrieved_date']}")
    for i in out["indicators"]:
        print(i["code"], i["latest"], "api_last_updated",
              i["api_last_updated"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
