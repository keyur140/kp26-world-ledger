# KP26 World Ledger: whole-world data snapshot, World Bank API only.
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Build the whole-world snapshot (all economies, 1960-2024, 12 series).

Registry gate: `world_bank_wdi` in data/source_registry.json must be
licence-verified (CC BY 4.0 default; third-party series keep own terms).
Per-series gate, re-checked from live API metadata on every run: a series
is ingested only if the PRIMARY source organisation (first component of
`sourceOrganization`) is Country official statistics / National Accounts
or the World Bank itself. Anything else is refused, never ingested via
WDI, until its own terms are verified. Refused third-party examples
(health, education, technology, environment, military, population) are
recorded by metadata only; their values are never fetched.

Outputs (local private, nothing public):
  data/world_snapshot.json                     compact values + metadata
  snapshots/world-2026-12-28/world_snapshot.json.kp26
      exact container: magic + JSON header line (SHA-256 hash gate,
      chunk/Merkle stats) + brotli-11 payload of the snapshot bytes
  snapshots/world-2026-12-28/MANIFEST.json     SHA-256 of every file
  snapshots/world-2026-12-28/EVIDENCE_PACK.json
  docs/WORLD_SNAPSHOT.md                       exact counts, measured sizes

Usage:
  python3 tools/ingest_world_snapshot.py            # fetch + build + verify
  python3 tools/ingest_world_snapshot.py --verify   # restore + hash gate only
Official API only, identified agent, polite retries, no scraping.
If the API fails this tool fails honestly; no data is fabricated.
"""
import argparse
import gzip
import hashlib
import json
import re
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.worldbank.org/v2"
AGENT = ("KP26-World-Ledger-prototype/0.1 "
         "(private research; contact kp26.research.lab@gmail.com)")
YEARS = (1960, 2024)
SNAPSHOT_DIR = ROOT / "snapshots" / "world-2026-12-28"
CHUNK_BYTES = 8192

# code -> sector label. ONLY these series may be ingested, and only if the
# live metadata passes the primary-source gate below.
SERIES = {
    "NY.GDP.PCAP.CD": "economy",
    "NY.GDP.MKTP.KD.ZG": "economy",
    "NY.GNP.PCAP.CD": "economy",
    "NE.TRD.GNFS.ZS": "trade",
    "NE.EXP.GNFS.ZS": "trade",
    "NE.IMP.GNFS.ZS": "trade",
    "NV.AGR.TOTL.ZS": "sector_structure",
    "NV.IND.MANF.ZS": "sector_structure",
    "NV.SRV.TOTL.ZS": "sector_structure",
    "EG.ELC.ACCS.ZS": "energy_access",
    "SI.POV.DDAY": "poverty_inequality",
    "SI.POV.GINI": "poverty_inequality",
}
# Third-party examples recorded as REFUSED (metadata only, values never
# fetched): their own terms are not verified in the registry, so the
# WDI CC BY 4.0 default does not cover ingesting them through WDI.
REFUSED_EXAMPLES = {
    "SP.DYN.LE00.IN": "health (UN/WHO family)",
    "SE.PRM.ENRR": "education (UNESCO)",
    "IT.NET.USER.ZS": "technology (ITU)",
    "EN.ATM.CO2E.PC": "environment (Climate Watch / WRI)",
    "MS.MIL.XPND.GD.ZS": "military (SIPRI)",
    "SP.POP.TOTL": "population (UN)",
}
ALLOWED_PRIMARY_MARKERS = ("Country official statistics", "World Bank")
# BUG FIX 2026-12-29 (wave A): the old substring gate passed 28 joint /
# third-party series whose primary source merely MENTIONS the World Bank
# (UNICEF/WHO JME 15, WHO/UNICEF JMP 6, UN WUP 5, UN IGME 1) plus 1
# explicit CC BY-NC Tracking SDG7 series. Those values were never
# fetched in wave A and must never be ingested through WDI. Joint or
# NC primaries are refused even if they mention the World Bank.
JOINT_OR_NC_MARKERS = ("UNICEF", "WHO", "JME", "JMP", "IGME", "WUP",
                       "United Nations", "Tracking SDG7", "CC BY-NC",
                       "NonCommercial", "non-commercial")

NC_MARKERS = ("CC BY-NC", "NonCommercial", "non-commercial")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fetch_json(url: str, attempts: int = 5):
    last = None
    for attempt in range(attempts):
        req = urllib.request.Request(url, headers={"User-Agent": AGENT})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                if resp.status != 200:
                    raise RuntimeError(f"HTTP {resp.status} for {url}")
                payload = json.load(resp)
            time.sleep(0.3)  # polite pacing against the official API
            return payload
        except Exception as exc:  # official API can be slow; retry politely
            last = exc
            if attempt < attempts - 1:
                time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"fetch failed after {attempts} attempts: {url}: {last}")


def fetch_all_pages(base_url: str):
    """Fetch every page of a World Bank API list endpoint."""
    sep = "&" if "?" in base_url else "?"
    header, rows = None, []
    page = 1
    while True:
        payload = fetch_json(f"{base_url}{sep}page={page}")
        if not isinstance(payload, list) or len(payload) != 2:
            raise RuntimeError(f"unexpected API payload shape: {base_url}")
        header = payload[0]
        rows.extend(payload[1] or [])
        if page >= int(header.get("pages", 1)):
            return header, rows
        page += 1


def primary_source(source_org: str) -> str:
    return (source_org or "").split(";")[0].strip()


def gate_passes(source_org: str) -> bool:
    primary = primary_source(source_org)
    # BUG FIX 2026-12-31: the note after the organisation is about the data,
    # not about its owner. "SDG 7.1.1 Electrification Dataset, World Bank
    # (WB), ... note: ... when a new Tracking SDG7 report is released" was
    # refused, so a new fetch of the 12 series would have stopped. Terms
    # that forbid commercial use still count wherever they stand.
    if any(marker in primary for marker in NC_MARKERS):
        return False
    primary = re.split(r",\s*(?:uri|note|publisher|type|date \w+):",
                       primary)[0]
    if any(marker in primary for marker in JOINT_OR_NC_MARKERS):
        return False  # joint/third-party/NC: refused, see note above
    return any(marker in primary for marker in ALLOWED_PRIMARY_MARKERS)


def check_registry_gate() -> dict:
    registry = json.loads((ROOT / "data/source_registry.json").read_text())
    entry = next((e for e in registry["entries"]
                  if e["id"] == "world_bank_wdi"), None)
    if entry is None or entry.get("licence_status") != "verified":
        raise SystemExit("REFUSED: world_bank_wdi not licence-verified "
                         "in data/source_registry.json")
    return entry


def fetch_entities():
    url = f"{API}/country/all?format=json&per_page=20000"
    header, rows = fetch_all_pages(url)
    entities = []
    for row in rows:
        region = row.get("region") or {}
        income = row.get("incomeLevel") or {}
        entities.append({
            "iso3": row["id"],
            "iso2": row.get("iso2Code", ""),
            "name": row["name"],
            "region_id": region.get("id", ""),
            "region": (region.get("value") or "").strip(),
            "income_id": income.get("id", ""),
            "income": (income.get("value") or "").strip(),
            # World Bank marks aggregates with region id "NA" / "Aggregates".
            "aggregate": region.get("id") == "NA",
        })
    entities.sort(key=lambda e: e["iso3"])
    return url, header, entities


def fetch_series_meta(code: str) -> dict:
    url = f"{API}/indicator/{code}?format=json"
    payload = fetch_json(url)
    if not payload or not payload[1]:
        raise RuntimeError(f"no metadata returned for {code}")
    return url, payload[1][0]


def build_snapshot(retrieved: str) -> dict:
    entry = check_registry_gate()
    country_url, country_header, entities = fetch_entities()
    iso3s = [e["iso3"] for e in entities]
    n_years = YEARS[1] - YEARS[0] + 1

    series_meta, values, per_series = {}, {}, {}
    for code, sector in SERIES.items():
        meta_url, meta = fetch_series_meta(code)
        source_org = meta.get("sourceOrganization", "")
        if not gate_passes(source_org):
            raise SystemExit(
                f"REFUSED {code}: primary source is not Country official "
                f"statistics/National Accounts or World Bank: "
                f"{primary_source(source_org)[:160]}")
        data_url = (f"{API}/country/all/indicator/{code}?format=json"
                    f"&date={YEARS[0]}:{YEARS[1]}&per_page=20000")
        header, rows = fetch_all_pages(data_url)
        # Five income-group aggregates (HIC/LIC/LMC/UMC/INX) come back
        # with empty countryiso3code; map them via country.id (= iso2 in
        # the country list) instead of dropping real values.
        iso2_to_iso3 = {e["iso2"]: e["iso3"] for e in entities if e["iso2"]}
        vals, skipped_no_iso3, null_rows, mapped_iso2 = {}, 0, 0, 0
        for row in rows:
            iso = row.get("countryiso3code") or ""
            if not iso:
                iso = iso2_to_iso3.get((row.get("country") or {}).get("id", ""), "")
                if iso:
                    mapped_iso2 += 1
                else:
                    skipped_no_iso3 += 1
                    continue
            if row.get("value") is None:
                null_rows += 1
                continue
            vals.setdefault(iso, {})[str(int(row["date"]))] = row["value"]
        present = sum(len(v) for v in vals.values())
        possible = len(entities) * n_years
        years_present = sorted({int(y) for v in vals.values() for y in v})
        latest_year = years_present[-1] if years_present else None
        per_series[code] = {
            "possible_cells": possible,
            "present": present,
            "missing": possible - present,
            "missing_pct": round(100.0 * (possible - present) / possible, 2),
            "entities_with_any": len(vals),
            "entities_with_none": len(entities) - len(vals),
            "earliest_year_present": years_present[0] if years_present else None,
            "latest_year_present": latest_year,
            "entities_in_latest_year": (
                sum(1 for v in vals.values() if str(latest_year) in v)
                if latest_year else 0),
            "api_rows_returned": len(rows),
            "api_null_value_rows": null_rows,
            "api_rows_mapped_via_iso2": mapped_iso2,
            "api_rows_skipped_no_iso3": skipped_no_iso3,
        }
        series_meta[code] = {
            "name": meta["name"],
            "sector": sector,
            "definition_source_note": meta.get("sourceNote", ""),
            "source_organisation": source_org,
            "primary_source": primary_source(source_org),
            "source_database": (meta.get("source") or {}).get("value", ""),
            "licence": ("CC BY 4.0 (World Bank Data Catalog default; "
                        "per-series primary source checked, see "
                        "source_organisation)"),
            "attribution": "World Bank, World Development Indicators",
            "metadata_api_url": meta_url,
            "api_url": data_url,
            "api_last_updated": header.get("lastupdated"),
        }
        values[code] = {iso: dict(sorted(vals[iso].items()))
                        for iso in sorted(vals)}
        print(f"{code}: present={present} entities={len(vals)} "
              f"latest={latest_year} lastupdated={header.get('lastupdated')}")

    refused = []
    for code, category in REFUSED_EXAMPLES.items():
        meta_url, meta = fetch_series_meta(code)
        source_org = meta.get("sourceOrganization", "")
        refused.append({
            "code": code,
            "name": meta["name"],
            "category": category,
            "source_organisation": source_org,
            "primary_source": primary_source(source_org),
            "passes_primary_source_gate": gate_passes(source_org),
            "metadata_api_url": meta_url,
            "reason": ("Refused: third-party series. The registry gate "
                       "world_bank_wdi verifies CC BY 4.0 for World Bank "
                       "data only; this series' own terms are not verified, "
                       "so it is not ingested via WDI. Metadata recorded "
                       "only; values were not fetched."),
        })
        print(f"REFUSED {code} ({category}): "
              f"{primary_source(source_org)[:100]}")

    per_entity = {}
    for iso in iso3s:
        present = sum(len(values[c].get(iso, {})) for c in SERIES)
        possible = len(SERIES) * n_years
        per_entity[iso] = {
            "present": present,
            "missing": possible - present,
            "missing_pct": round(100.0 * (possible - present) / possible, 2),
        }
    total_present = sum(s["present"] for s in per_series.values())
    total_possible = len(SERIES) * len(entities) * n_years
    aggregates = sum(1 for e in entities if e["aggregate"])

    return {
        "author": "KEYUR SHAILESHKUMAR PATEL",
        "snapshot": "KP26 World Ledger whole-world data snapshot",
        "status": "local_private_not_published",
        "registry_source_id": "world_bank_wdi",
        "registry_gate": {
            "licence": entry.get("licence"),
            "licence_status": entry.get("licence_status"),
            "ingestion_gate": entry.get("ingestion_gate"),
            "checked_date": entry.get("checked_date"),
        },
        "retrieved_date": retrieved,
        "year_range": list(YEARS),
        "country_list_api_url": country_url,
        "country_list_api_total": country_header.get("total"),
        "coverage_summary": {
            "entities": len(entities),
            "economies_non_aggregate": len(entities) - aggregates,
            "aggregates": aggregates,
            "series": len(SERIES),
            "years_per_series": n_years,
            "possible_cells": total_possible,
            "values_present": total_present,
            "values_missing": total_possible - total_present,
            "missing_pct": round(
                100.0 * (total_possible - total_present) / total_possible, 2),
        },
        "entities": entities,
        "series": series_meta,
        "values": values,
        "missingness": {"per_series": per_series, "per_entity": per_entity},
        "refused_third_party_examples": refused,
        "honesty_notes": [
            "Values are exactly as returned by the World Bank API on "
            "retrieved_date; the World Bank revises series, so re-fetch "
            "before quoting any number as current.",
            "Missing means the API returned no value for that "
            "entity-series-year (null row or no row). Missing is not zero "
            "and is never filled, interpolated or estimated here.",
            "Aggregates (region id NA) are World Bank groupings, not "
            "countries; they are flagged per entity and counted separately "
            "from economies. Inclusion of any entity is not a sovereignty "
            "judgement.",
            "The nine national-accounts series name Country official "
            "statistics as primary source; their full sourceOrganization "
            "strings (recorded verbatim per series) also name National "
            "Accounts data files (OECD for some) and World Bank staff "
            "estimates as components. The gate checks the primary source; "
            "read the verbatim string before reuse.",
            "Access to electricity and the two poverty/inequality series "
            "name the World Bank itself as primary source; poverty and "
            "Gini are survey-based and sparse by construction, so high "
            "missingness there is expected, not a fetch failure.",
            "Third-party series (health, education, technology, "
            "environment, military, population) were refused and their "
            "values were not fetched; see refused_third_party_examples. "
            "This snapshot therefore does not cover those sectors.",
            "Five income-group aggregates (HIC, LIC, LMC, UMC, INX) are "
            "returned by the data endpoint with an empty countryiso3code; "
            "they are mapped to their country-list iso3 via country.id "
            "(iso2) and counted per series as api_rows_mapped_via_iso2, "
            "not dropped.",
            "No forecast, correlation or causal claim is made in this "
            "snapshot; it is a sealed data layer only.",
        ],
    }


def chunk_stats(data: bytes) -> dict:
    chunks = [data[i:i + CHUNK_BYTES]
              for i in range(0, len(data), CHUNK_BYTES)] or [b""]
    hashes = [hashlib.sha256(c).digest() for c in chunks]
    unique = set(hashes)
    unique_bytes = sum(len(c) for c, h in zip(chunks, hashes)
                       if h in unique and not unique.discard(h))
    # Merkle root: pairwise SHA-256 of concatenated child digests;
    # an odd last node is duplicated (stated rule, verified on restore).
    level = list(hashes)
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest()
                 for i in range(0, len(level), 2)]
    return {
        "chunk_bytes": CHUNK_BYTES,
        "chunks_total": len(chunks),
        "chunks_unique": len(set(hashes)),
        "chunks_duplicate": len(chunks) - len(set(hashes)),
        "unique_chunk_bytes": unique_bytes,
        "dedupe_saved_bytes": len(data) - unique_bytes,
        "dedupe_saved_pct": round(100.0 * (len(data) - unique_bytes)
                                  / len(data), 2) if data else 0.0,
        "merkle_root_sha256": level[0].hex(),
        "merkle_rule": ("pairwise SHA-256(left_digest||right_digest) over "
                        f"{CHUNK_BYTES}-byte chunk digests; odd last node "
                        "duplicated"),
    }


def pack_container(raw: bytes, retrieved: str,
                   name: str = "data/world_snapshot.json"
                   ) -> tuple[bytes, dict]:
    import brotli
    payload = brotli.compress(raw, quality=11)
    stats = chunk_stats(raw)
    header = {
        "container": "KP26SNAP1 exact container (brotli-11 payload)",
        "author": "KEYUR SHAILESHKUMAR PATEL",
        "file": name,
        "retrieved_date": retrieved,
        "codec": "brotli quality 11",
        "raw_bytes": len(raw),
        "payload_bytes": len(payload),
        "sha256": sha256_bytes(raw),
        "hash_gate": ("restore must reproduce sha256 exactly or refuse"),
        **stats,
    }
    blob = (b"KP26SNAP1\n"
            + json.dumps(header, sort_keys=True).encode("utf-8")
            + b"\n" + payload)
    return blob, header


def restore_container(blob: bytes) -> tuple[bytes, dict]:
    import brotli
    magic, header_line, payload = blob.split(b"\n", 2)
    if magic != b"KP26SNAP1":
        raise SystemExit("REFUSED: not a KP26SNAP1 container")
    header = json.loads(header_line)
    raw = brotli.decompress(payload)
    if len(raw) != header["raw_bytes"]:
        raise SystemExit("REFUSED: restored size does not match header")
    if sha256_bytes(raw) != header["sha256"]:
        raise SystemExit("REFUSED: SHA-256 hash gate failed on restore")
    stats = chunk_stats(raw)
    if stats["merkle_root_sha256"] != header["merkle_root_sha256"]:
        raise SystemExit("REFUSED: Merkle root mismatch on restore")
    return raw, header


def write_doc(snapshot: dict, sizes: dict, stats: dict,
              restore_ok: bool, raw_sha: str) -> str:
    cov = snapshot["coverage_summary"]
    lines = [
        "# Whole-world data snapshot (World Bank only)",
        "",
        "Author: KEYUR SHAILESHKUMAR PATEL · Retrieved: "
        f"{snapshot['retrieved_date']} · Status: local private, not published",
        "",
        "One sealed data layer: every World Bank economy and aggregate, "
        f"{snapshot['year_range'][0]}–{snapshot['year_range'][1]}, "
        f"{cov['series']} licence-gated series. Built by "
        "`tools/ingest_world_snapshot.py` from the official World Bank API "
        "only. Registry gate `world_bank_wdi` (verified, CC BY 4.0 "
        "default); per-series primary-source gate re-checked from live "
        "metadata on every run.",
        "",
        "## Exact counts (measured from the API response)",
        "",
        f"- Entities: {cov['entities']:,} "
        f"({cov['economies_non_aggregate']:,} economies + "
        f"{cov['aggregates']:,} World Bank aggregates, flagged per entity)",
        f"- Series: {cov['series']} · Years per series: "
        f"{cov['years_per_series']} "
        f"({snapshot['year_range'][0]}–{snapshot['year_range'][1]})",
        f"- Possible cells: {cov['possible_cells']:,} · "
        f"Values present: {cov['values_present']:,} · "
        f"Missing: {cov['values_missing']:,} ({cov['missing_pct']}%)",
        "- Missing means the API returned no value. Missing is not zero "
        "and is never filled or interpolated.",
        "",
        "| Series | Sector | Present | Missing % | Entities with any | "
        "Earliest | Latest year (entities) | API last updated |",
        "|---|---|---:|---:|---:|---:|---|---:|",
    ]
    for code, meta in snapshot["series"].items():
        s = snapshot["missingness"]["per_series"][code]
        lines.append(
            f"| {code} — {meta['name']} | {meta['sector']} | "
            f"{s['present']:,} | {s['missing_pct']}% | "
            f"{s['entities_with_any']} | {s['earliest_year_present']} | "
            f"{s['latest_year_present']} ({s['entities_in_latest_year']}) | "
            f"{meta['api_last_updated']} |")
    lines += [
        "",
        "Per-entity missingness for every entity is in "
        "`data/world_snapshot.json` under `missingness.per_entity`; "
        "per-series detail (API rows, null rows) under "
        "`missingness.per_series`. Values are compact "
        "`{series: {iso3: {year: value}}}` exactly as returned.",
        "",
        "## Refused third-party series (not ingested)",
        "",
        "These were checked by metadata only; their values were not "
        "fetched. The WDI CC BY 4.0 default does not cover third-party "
        "series whose own terms are not verified in the registry, so "
        "health, education, technology, environment, military and "
        "population sectors are honestly absent from this snapshot.",
        "",
        "| Series | Category | Primary source (verbatim start) |",
        "|---|---|---|",
    ]
    for r in snapshot["refused_third_party_examples"]:
        primary = r["primary_source"].replace("|", "/")[:140]
        lines.append(f"| {r['code']} — {r['name']} | {r['category']} | "
                     f"{primary} |")
    lines += [
        "",
        "## Sealing, shrink and restore (measured)",
        "",
        f"- `data/world_snapshot.json`: {sizes['raw_bytes']:,} bytes, "
        f"SHA-256 `{raw_sha}`",
        f"- gzip-9: {sizes['gzip9_bytes']:,} bytes "
        f"(×{sizes['gzip9_ratio']}) · brotli-11 payload: "
        f"{sizes['brotli11_bytes']:,} bytes (×{sizes['brotli11_ratio']})",
        f"- Sealed container "
        f"`snapshots/world-2026-12-28/world_snapshot.json.kp26`: "
        f"{sizes['container_bytes']:,} bytes (×{sizes['container_ratio']} "
        "vs raw; header + brotli-11 payload, exact restore only)",
        f"- Chunks: {stats['chunks_total']:,} × {stats['chunk_bytes']:,} B, "
        f"{stats['chunks_unique']:,} unique, "
        f"{stats['chunks_duplicate']:,} duplicate, dedupe saves "
        f"{stats['dedupe_saved_bytes']:,} bytes "
        f"({stats['dedupe_saved_pct']}%)",
        f"- Merkle root (chunk digests): `{stats['merkle_root_sha256']}`",
        f"- Restore verification: "
        f"{'PASS — restored bytes SHA-256 identical to sealed hash, Merkle root identical' if restore_ok else 'FAIL'}",
        "- Verify any time: `python3 tools/ingest_world_snapshot.py "
        "--verify` (hash gate refuses on any mismatch).",
        "",
        "## Honesty notes",
        "",
    ]
    lines += [f"- {note}" for note in snapshot["honesty_notes"]]
    lines += [
        "",
        "Attribution: World Bank, World Development Indicators, CC BY 4.0 "
        "(per-series primary source recorded verbatim in the snapshot). "
        "No forecast or causal claim is made here; this is a data layer.",
        "",
    ]
    return "\n".join(lines)


def canonical_sha(obj: dict, exclude: str) -> str:
    return sha256_bytes(json.dumps(
        {k: v for k, v in obj.items() if k != exclude},
        sort_keys=True).encode("utf-8"))


def build(retrieved: str) -> dict:
    snapshot = build_snapshot(retrieved)
    raw = (json.dumps(snapshot, separators=(",", ":"), ensure_ascii=False,
                      sort_keys=False) + "\n").encode("utf-8")
    raw_sha = sha256_bytes(raw)
    data_path = ROOT / "data" / "world_snapshot.json"
    data_path.write_bytes(raw)

    blob, header = pack_container(raw, retrieved)
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    container_path = SNAPSHOT_DIR / "world_snapshot.json.kp26"
    container_path.write_bytes(blob)

    restored, _ = restore_container(container_path.read_bytes())
    restore_ok = restored == raw and sha256_bytes(restored) == raw_sha
    if not restore_ok:
        raise SystemExit("REFUSED: restore verification failed")

    gzip_bytes = gzip.compress(raw, compresslevel=9, mtime=0)
    sizes = {
        "raw_bytes": len(raw),
        "gzip9_bytes": len(gzip_bytes),
        "gzip9_ratio": round(len(raw) / len(gzip_bytes), 3),
        "brotli11_bytes": header["payload_bytes"],
        "brotli11_ratio": round(len(raw) / header["payload_bytes"], 3),
        "container_bytes": len(blob),
        "container_ratio": round(len(raw) / len(blob), 3),
    }
    stats = {k: header[k] for k in (
        "chunk_bytes", "chunks_total", "chunks_unique", "chunks_duplicate",
        "unique_chunk_bytes", "dedupe_saved_bytes", "dedupe_saved_pct",
        "merkle_root_sha256", "merkle_rule")}

    doc_path = ROOT / "docs" / "WORLD_SNAPSHOT.md"
    doc_path.write_text(write_doc(snapshot, sizes, stats, restore_ok,
                                  raw_sha), encoding="utf-8")

    files = {
        "data/world_snapshot.json": raw_sha,
        "snapshots/world-2026-12-28/world_snapshot.json.kp26":
            sha256_bytes(blob),
        "docs/WORLD_SNAPSHOT.md": sha256_bytes(doc_path.read_bytes()),
        "tools/ingest_world_snapshot.py": sha256_bytes(
            Path(__file__).read_bytes()),
    }
    manifest = {
        "snapshot": "world-2026-12-28",
        "project": "KP26 World Ledger",
        "author": "KEYUR SHAILESHKUMAR PATEL",
        "status": "local_private_not_published",
        "retrieved_date": retrieved,
        "registry_source_id": "world_bank_wdi",
        "coverage_summary": snapshot["coverage_summary"],
        "series_codes": list(SERIES),
        "refused_series_codes": list(REFUSED_EXAMPLES),
        "files": files,
        "sizes": sizes,
        "chunk_dedupe": stats,
        "merkle_root_sha256": stats["merkle_root_sha256"],
        "restore_verification": {
            "result": "pass" if restore_ok else "fail",
            "restored_sha256": sha256_bytes(restored),
            "sealed_sha256": raw_sha,
            "hash_identical": restore_ok,
            "method": ("brotli decompress of .kp26 payload + SHA-256 "
                       "hash gate + Merkle root recompute"),
        },
    }
    manifest["manifest_sha256"] = canonical_sha(manifest, "manifest_sha256")
    (SNAPSHOT_DIR / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    pack = {
        "pack": "KP26 World Ledger whole-world snapshot evidence pack",
        "snapshot": "world-2026-12-28",
        "author": "KEYUR SHAILESHKUMAR PATEL",
        "status": "local_private_not_published",
        "retrieved_date": retrieved,
        "source_ids": ["world_bank_wdi"],
        "series_codes": list(SERIES),
        "refused_series_codes": list(REFUSED_EXAMPLES),
        "coverage_summary": snapshot["coverage_summary"],
        "snapshot_manifest_sha256": manifest["manifest_sha256"],
        "merkle_root_sha256": stats["merkle_root_sha256"],
        "restore_hash_identical": restore_ok,
        "files": files,
    }
    pack["pack_sha256"] = canonical_sha(pack, "pack_sha256")
    (SNAPSHOT_DIR / "EVIDENCE_PACK.json").write_text(
        json.dumps(pack, indent=2) + "\n", encoding="utf-8")
    return {"snapshot": snapshot, "sizes": sizes, "stats": stats,
            "raw_sha": raw_sha, "manifest": manifest, "pack": pack,
            "restore_ok": restore_ok}


def verify() -> int:
    container_path = SNAPSHOT_DIR / "world_snapshot.json.kp26"
    restored, header = restore_container(container_path.read_bytes())
    data_path = ROOT / "data" / "world_snapshot.json"
    on_disk = data_path.read_bytes()
    manifest = json.loads((SNAPSHOT_DIR / "MANIFEST.json").read_text())
    checks = {
        "restore_hash_gate": sha256_bytes(restored) == header["sha256"],
        "restored_equals_data_file": restored == on_disk,
        "manifest_file_hash_matches":
            manifest["files"]["data/world_snapshot.json"]
            == sha256_bytes(on_disk),
        "merkle_root_matches_manifest":
            chunk_stats(restored)["merkle_root_sha256"]
            == manifest["merkle_root_sha256"],
        "manifest_self_hash":
            canonical_sha(manifest, "manifest_sha256")
            == manifest["manifest_sha256"],
    }
    for name, ok in checks.items():
        print(f"{name}: {'PASS' if ok else 'FAIL'}")
    print(f"sha256={sha256_bytes(restored)} bytes={len(restored)}")
    return 0 if all(checks.values()) else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true",
                        help="restore container and check hash gate only")
    parser.add_argument("--retrieved-date", default=date.today().isoformat())
    args = parser.parse_args(argv)
    if args.verify:
        return verify()
    result = build(args.retrieved_date)
    cov = result["snapshot"]["coverage_summary"]
    print(f"entities={cov['entities']} economies="
          f"{cov['economies_non_aggregate']} aggregates={cov['aggregates']} "
          f"series={cov['series']} values={cov['values_present']} "
          f"missing_pct={cov['missing_pct']}")
    print(f"sizes={result['sizes']}")
    print(f"chunks={result['stats']}")
    print(f"sha256={result['raw_sha']} restore_ok={result['restore_ok']}")
    print(f"manifest_sha256={result['manifest']['manifest_sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
